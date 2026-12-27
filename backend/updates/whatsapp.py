"""Meta WhatsApp Cloud API, without a BSP (S3.3). Another provider can be added to PROVIDERS and chosen by
WHATSAPP_PROVIDER. Template definitions: config/whatsapp_templates.yaml. docs/OPS_WHATSAPP.md."""

import json
import re
import urllib.error
import urllib.request
from functools import lru_cache

import yaml

from backend.app.config import get_settings
from backend.updates.contract import LANGS, ROOT, ProviderError, text_hash

GRAPH = "https://graph.facebook.com"
AUTH_TEMPLATE, ACCOUNT_TEMPLATE = "sign_in_code", "account_notice"
VARIABLE_CHARS = 600


@lru_cache(maxsize=1)
def templates() -> dict:
    return yaml.safe_load((ROOT / "config" / "whatsapp_templates.yaml").read_text(encoding="utf-8"))["templates"]


def review_id(name: str) -> str:
    """The id of a template in `update_templates`, for the owner's review and Meta's status."""
    return f"wa:{name}"


def review_rows() -> list[dict]:
    """The same shape as compose.templates(), for the owner's review screen. Meta fixes the sign-in code's text."""
    return [
        {"id": review_id(name), "lang": lang, "body": one["body"][lang], "hash": text_hash(one["body"][lang])}
        for name, one in templates().items()
        if one["category"] != "authentication"
        for lang in LANGS
    ]


def clean(value: str) -> str:
    """Meta refuses a variable with a line break, a tab or a run of spaces."""
    return re.sub(r"\s+", " ", value).strip()[:VARIABLE_CHARS]


def http(method: str, url: str, headers: dict, data: bytes | None) -> dict:
    request = urllib.request.Request(url, data, headers, method=method)  # noqa: S310 - fixed https URLs
    try:
        with urllib.request.urlopen(request, timeout=20) as reply:  # noqa: S310
            return json.loads(reply.read() or b"{}")
    except urllib.error.HTTPError as error:
        try:
            code = str(json.loads(error.read())["error"]["code"])
        except (ValueError, KeyError, TypeError):
            code = f"http{error.code}"
        # 4 and 80007: rate limits; 130429: throughput; 131000: Meta's own fault
        permanent = 400 <= error.code < 500 and error.code != 429 and code not in ("4", "80007", "130429", "131000")
        raise ProviderError(code[:32], permanent=permanent) from None
    except (OSError, ValueError) as error:
        raise ProviderError(type(error).__name__[:32]) from None


class MetaCloud:
    def __init__(self, token: str, phone_number_id: str, version: str, call=http) -> None:
        self.token, self.number, self.version, self.call = token, phone_number_id, version, call

    def _post(self, message: dict) -> str:
        headers = {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"}
        data = json.dumps({"messaging_product": "whatsapp", **message}, ensure_ascii=False).encode()
        reply = self.call("POST", f"{GRAPH}/{self.version}/{self.number}/messages", headers, data)
        try:
            return reply["messages"][0]["id"]
        except (KeyError, IndexError, TypeError):
            raise ProviderError("badReply") from None

    def send_template(self, phone: str, name: str, lang: str, variables: list[str]) -> str:
        parameters = [{"type": "text", "text": clean(v)} for v in variables]
        components = [{"type": "body", "parameters": parameters}]
        if name == AUTH_TEMPLATE:  # the copy-code button takes the code again
            components.append({"type": "button", "sub_type": "url", "index": "0", "parameters": parameters})
        template = {"name": name, "language": {"code": lang}, "components": components}
        return self._post({"to": phone.lstrip("+"), "type": "template", "template": template})

    def send_text(self, phone: str, text: str) -> str:
        return self._post({"to": phone.lstrip("+"), "type": "text", "text": {"body": text[:4096]}})

    def send(self, phone: str, lang: str, text: str) -> None:
        """backend.app.notify's account notices: a utility template around the one-line text."""
        self.send_template(phone, ACCOUNT_TEMPLATE, lang, [text.split("\n\n")[0]])


class FakeCloud(MetaCloud):
    """Tests only: keeps what would have been posted; `fail` makes the next sends raise it."""

    def __init__(self) -> None:
        super().__init__("", "1000", "v0", call=self._keep)
        self.posted: list[dict] = []
        self.fail: ProviderError | None = None

    def _keep(self, method: str, url: str, headers: dict, data: bytes | None) -> dict:
        if self.fail:
            raise self.fail
        self.posted.append(json.loads(data))
        return {"messages": [{"id": f"wamid.fake{len(self.posted)}"}]}


FAKE = FakeCloud()


def _meta():
    s = get_settings()
    if not (s.whatsapp_access_token and s.whatsapp_phone_number_id):
        return None
    return MetaCloud(s.whatsapp_access_token, s.whatsapp_phone_number_id, s.whatsapp_api_version)


PROVIDERS = {"meta": _meta}


def provider():
    """None: nothing can be sent (the "log" default, or keys missing)."""
    s = get_settings()
    if s.whatsapp_provider == "fake":
        return None if s.production else FAKE
    make = PROVIDERS.get(s.whatsapp_provider)
    return make() if make else None
