import json
from types import SimpleNamespace

import pytest

from backend.narrator.composer import RulesNarrator
from backend.narrator.llm import LLMNarrator, NarrationError, Usage, output_schema, payload, static_prompt
from backend.narrator.schema import Person, Question

PERSON = Person(
    first_name="Asha", responsibilities="mail me at a.b@example.com or +91 98765 43210",
    questions=[Question(category="career", text="Will I grow?")],
)  # fmt: skip


class FakeClient:
    """Stands in for anthropic.Anthropic: answers with template text for the requested ids."""

    def __init__(self, chart, report, corrupt=0, stop="end_turn", bad_json=0):
        self.calls, self.chart, self.report = [], chart, report
        self.corrupt, self.stop, self.bad_json = corrupt, stop, bad_json
        self.beta = SimpleNamespace(messages=SimpleNamespace(stream=self.stream))

    def stream(self, **kw):
        self.calls.append(kw)
        user = kw["messages"][0]["content"]
        ids = user.split("using exactly these ids: ")[1].split(".\n")[0].split(", ")
        analysis = RulesNarrator().narrate(self.chart, self.report, PERSON, "en", only=ids)
        if self.corrupt and "career" in ids:
            self.corrupt -= 1
            next(s for s in analysis.sections if s.id == "career").paragraphs[0].text = "This is a bad period."
        text = analysis.model_dump_json()
        if self.bad_json:
            self.bad_json -= 1
            text = "not json"
        message = SimpleNamespace(
            model=kw["model"], stop_reason=self.stop, content=[SimpleNamespace(type="text", text=text)],
            usage=SimpleNamespace(input_tokens=100, output_tokens=50, cache_read_input_tokens=1000,
                                  cache_creation_input_tokens=None),
        )  # fmt: skip

        class Stream:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def get_final_message(self):
                return message

        return Stream()


def narrate(cases, **kw):
    chart, transits, report = cases[0]
    client = FakeClient(chart, report, **kw)
    narrator = LLMNarrator("claude-opus-5-6", "claude-sonnet-5-6", client=client)
    return client, narrator.narrate(chart, transits, report, PERSON, "en", fallback=RulesNarrator())


def test_routing_caching_and_costs(cases):
    client, result = narrate(cases)
    assert [c["model"] for c in client.calls] == ["claude-opus-5-6", "claude-sonnet-5-6"]
    assert client.calls[0]["system"][0]["cache_control"] == {"type": "ephemeral"}
    assert "career, money, question_1, plan_12m" in client.calls[0]["messages"][0]["content"]
    assert [s.id for s in result.analysis.sections][0] == "personality" and not result.replaced_sections
    assert result.usage[0].cost_inr(85) == round((400 + 1000 + 200) / 1e6 * 85, 4)
    assert Usage(model="unknown", output_tokens=1_000_000).cost_inr(1) == 20


def test_failed_section_is_regenerated_then_replaced(cases):
    client, result = narrate(cases, corrupt=1)
    assert len(client.calls) == 3 and "Rewrite only these sections" in client.calls[2]["messages"][0]["content"]
    assert not result.replaced_sections
    _, result = narrate(cases, corrupt=2)
    assert result.replaced_sections == ["career"]
    assert "bad period" not in result.analysis.model_dump_json()


def test_invalid_json_and_stop_reasons(cases):
    client, _ = narrate(cases, bad_json=1)
    assert len(client.calls) == 3
    with pytest.raises(NarrationError):
        narrate(cases, bad_json=2)
    with pytest.raises(NarrationError, match="refusal"):
        narrate(cases, stop="refusal")


def test_no_personal_identifiers_are_sent(cases):
    chart, transits, report = cases[0]
    sent = json.dumps(payload(chart, transits, report, PERSON))
    for secret in ("example.com", "98765", "1989-03-23", "07:45", "18.52", "73.85"):
        assert secret not in sent
    assert "Asha" not in sent and "[[name]]" in sent  # no name at all: a placeholder, filled in on our side


def test_static_prompt_is_stable_and_schema_is_strict():
    assert static_prompt("mr") == static_prompt("mr") and "KUNDLI_RULES" in static_prompt("mr")
    schema = output_schema()
    assert "$ref" not in json.dumps(schema) and schema["additionalProperties"] is False
    assert schema["properties"]["sections"]["items"]["required"] == ["id", "title", "paragraphs"]


def test_the_first_name_is_put_back_into_the_answer(cases):
    chart, transits, report = cases[0]

    class Named(FakeClient):
        def stream(self, **kw):
            assert "Asha" not in kw["messages"][0]["content"]
            stream = super().stream(**kw)
            message = stream.get_final_message()
            message.content[0].text = message.content[0].text.replace("Asha", "[[name]]")
            return stream

    narrator = LLMNarrator("claude-opus-5-6", "claude-sonnet-5-6", client=Named(chart, report))
    result = narrator.narrate(chart, transits, report, PERSON, "en", fallback=RulesNarrator())
    text = result.analysis.model_dump_json()
    assert "Asha" in text and "[[name]]" not in text and not result.replaced_sections
