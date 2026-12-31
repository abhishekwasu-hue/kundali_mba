"""The ways to reach Claude, each with the same question and the same answer.

api    the Messages API, answered within minutes
batch  the Message Batches API: half the price, answered within hours
cli    Claude Code installed on this server (`claude -p`): the same key and the same price as `api`. It is not run with
       a personal Claude subscription: Anthropic does not allow that for a service to customers.
"""

import json
import logging
import os
import subprocess
import tempfile
from dataclasses import dataclass, field

import anthropic
from pydantic import ValidationError

from backend.app.ai_review.apply import Answer, answer_schema
from backend.app.config import get_settings
from backend.narrator.llm import PRICES

log = logging.getLogger(__name__)
MODELS = ("claude-haiku-5-5", "claude-sonnet-5-6", "claude-opus-5-6")
EFFORTS = ("low", "medium", "high")
MAX_TOKENS = 16_000
LONG_PROMPT = 100_000  # tokens after which Haiku costs five times as much; requests are kept below it


class ReviewError(RuntimeError):
    """The review did not happen; the code's report goes out. `cost_usd` is what it may have cost all the same."""

    def __init__(self, reason: str, cost_usd: float | None = None):
        super().__init__(reason)
        self.cost_usd = cost_usd


@dataclass
class Reply:
    answers: list[Answer] = field(default_factory=list)
    cost_usd: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0


def _client() -> anthropic.Anthropic:
    """Tests replace this function."""
    return anthropic.Anthropic(api_key=get_settings().anthropic_api_key, timeout=600, max_retries=2)


def params(model: str, effort: str, system: str, user: str) -> dict:
    return {
        "model": model,
        "max_tokens": MAX_TOKENS,
        "system": [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
        "messages": [{"role": "user", "content": user}],
        "output_config": {"effort": effort, "format": {"type": "json_schema", "schema": answer_schema()}},
    }


def worst_cost_usd(mode: str, model: str, system: str, users: list[str]) -> float:
    """The most the calls can cost: a Devanagari character is at most about one token."""
    inp, out = PRICES[model][:2]
    total = sum((len(system) + len(u)) * inp * 1.25 + MAX_TOKENS * out for u in users) / 1e6
    return total / 2 if mode == "batch" else total


def _cost(message, half: bool) -> float:
    inp, out, read, write = PRICES[message.model if message.model in PRICES else MODELS[-1]]
    u = message.usage
    usd = (u.input_tokens * inp + u.output_tokens * out + (u.cache_read_input_tokens or 0) * read
           + (u.cache_creation_input_tokens or 0) * write) / 1e6  # fmt: skip
    return usd / 2 if half else usd


def _take(reply: Reply, message, half: bool = False) -> None:
    u = message.usage
    reply.cost_usd += _cost(message, half)
    reply.input_tokens += u.input_tokens + (u.cache_read_input_tokens or 0) + (u.cache_creation_input_tokens or 0)
    reply.output_tokens += u.output_tokens
    if message.stop_reason != "end_turn":
        raise ReviewError(f"stopped: {message.stop_reason}", reply.cost_usd)
    text = "".join(b.text for b in message.content if b.type == "text")
    _parse(reply, text)


def _parse(reply: Reply, text: str) -> None:
    try:
        reply.answers.append(Answer.model_validate_json(text))
    except ValidationError as error:
        raise ReviewError("the answer does not fit the schema", reply.cost_usd) from error


def ask_api(model: str, effort: str, system: str, users: list[str]) -> Reply:
    reply = Reply()
    for user in users:
        try:
            with _client().messages.stream(**params(model, effort, system, user)) as stream:
                message = stream.get_final_message()
        except anthropic.APIStatusError as error:  # not billed
            raise ReviewError(f"API error: {type(error).__name__}", reply.cost_usd) from error
        except anthropic.APIError as error:  # it may have been billed
            raise ReviewError(f"API error: {type(error).__name__}") from error
        _take(reply, message)
    return reply


def send_batch(ref: str, model: str, effort: str, system: str, users: list[str]) -> str:
    requests = [{"custom_id": f"{ref}-{n}", "params": params(model, effort, system, user)}
                for n, user in enumerate(users)]  # fmt: skip
    try:
        return _client().messages.batches.create(requests=requests).id
    except anthropic.APIStatusError as error:
        raise ReviewError(f"API error: {type(error).__name__}", 0.0) from error
    except anthropic.APIError as error:
        raise ReviewError(f"API error: {type(error).__name__}") from error


def read_batch(batch_id: str) -> Reply | None:
    """None while the batch is being worked on."""
    try:
        if _client().messages.batches.retrieve(batch_id).processing_status != "ended":
            return None
        results = sorted(_client().messages.batches.results(batch_id),
                         key=lambda r: int(r.custom_id.rsplit("-", 1)[1]))  # fmt: skip
    except anthropic.APIError as error:
        log.warning("a review batch could not be read: %s", type(error).__name__)
        return None  # asked again until the time limit
    reply, failed = Reply(), ""
    for entry in results:
        if entry.result.type != "succeeded":  # not billed
            failed = f"batch: {entry.result.type}"
            continue
        try:
            _take(reply, entry.result.message, half=True)
        except ReviewError as error:
            failed = str(error)
    if failed or not reply.answers:
        raise ReviewError(failed or "batch: empty", reply.cost_usd)
    return reply


def ask_cli(model: str, effort: str, system: str, users: list[str]) -> Reply:
    """Claude Code without tools, project files, plugins or a stored sign-in; it sees only this text."""
    s, reply = get_settings(), Reply()
    with tempfile.TemporaryDirectory() as empty:
        env = {"PATH": os.environ.get("PATH", ""), "HOME": empty, "ANTHROPIC_API_KEY": s.anthropic_api_key,
               "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"}  # fmt: skip
        for proxy in ("HTTPS_PROXY", "NO_PROXY", "SSL_CERT_FILE", "NODE_EXTRA_CA_CERTS"):
            if proxy in os.environ:
                env[proxy] = os.environ[proxy]
        prompt = os.path.join(empty, "system.md")
        with open(prompt, "w", encoding="utf-8") as file:
            file.write(system)
        command = [s.claude_cli_path, "-p", "Check the report given on standard input.", "--bare", "--model", model,
                   "--effort", effort, "--tools", "", "--max-turns", "3", "--output-format", "json",
                   "--json-schema", json.dumps(answer_schema()), "--system-prompt-file", prompt,
                   "--max-budget-usd", f"{max(0.01, worst_cost_usd('cli', model, system, users[:1])):.2f}"]  # fmt: skip
        for user in users:
            try:
                done = subprocess.run(command, input=user, capture_output=True, text=True,  # noqa: S603 - no shell
                                      timeout=900, cwd=empty, env=env, check=False)  # fmt: skip
                result = json.loads(done.stdout)
            except FileNotFoundError as error:
                raise ReviewError("Claude Code is not installed", reply.cost_usd) from error
            except (subprocess.TimeoutExpired, ValueError) as error:
                raise ReviewError(f"Claude Code: {type(error).__name__}") from error
            reply.cost_usd += float(result.get("total_cost_usd") or 0)
            usage = result.get("usage") or {}
            reply.input_tokens += sum(int(usage.get(k) or 0) for k in (
                "input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))  # fmt: skip
            reply.output_tokens += int(usage.get("output_tokens") or 0)
            if result.get("is_error") or done.returncode or not result.get("structured_output"):
                raise ReviewError("Claude Code gave no answer", reply.cost_usd)
            _parse(reply, json.dumps(result["structured_output"]))
    return reply
