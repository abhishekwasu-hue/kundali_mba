"""Send the templates of config/whatsapp_templates.yaml to Meta for approval (docs/OPS_WHATSAPP.md).

Prints what it would send; `--send` makes the calls. Needs WHATSAPP_ACCESS_TOKEN and WHATSAPP_BUSINESS_ACCOUNT_ID.
Usage: python -m backend.tools.submit_whatsapp_templates [--send] [--only NAME] [--lang mr]
"""

import argparse
import json

from backend.app.config import get_settings
from backend.updates import whatsapp
from backend.updates.contract import LANGS, ProviderError


def definition(name: str, lang: str) -> dict:
    one = whatsapp.templates()[name]
    if one["category"] == "authentication":  # Meta writes the body itself
        components = [
            {"type": "BODY", "add_security_recommendation": True},
            {"type": "FOOTER", "code_expiration_minutes": one["code_expiry_minutes"]},
            {"type": "BUTTONS", "buttons": [{"type": "OTP", "otp_type": "COPY_CODE"}]},
        ]
    else:
        components = [{"type": "BODY", "text": one["body"][lang], "example": {"body_text": [one["examples"]]}}]
    return {"name": name, "language": lang, "category": one["category"].upper(), "components": components}


def main(argv: list[str] | None = None, call=whatsapp.http) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--send", action="store_true")
    parser.add_argument("--only", choices=sorted(whatsapp.templates()))
    parser.add_argument("--lang", choices=LANGS)
    args = parser.parse_args(argv)
    s = get_settings()
    if args.send and not (s.whatsapp_access_token and s.whatsapp_business_account_id):
        print("WHATSAPP_ACCESS_TOKEN and WHATSAPP_BUSINESS_ACCOUNT_ID are needed")
        return 2
    url = f"{whatsapp.GRAPH}/{s.whatsapp_api_version}/{s.whatsapp_business_account_id}/message_templates"
    failed = 0
    for name in [args.only] if args.only else whatsapp.templates():
        for lang in [args.lang] if args.lang else LANGS:
            body = definition(name, lang)
            if not args.send:
                print(json.dumps(body, ensure_ascii=False))
                continue
            headers = {"Authorization": f"Bearer {s.whatsapp_access_token}", "Content-Type": "application/json"}
            try:
                reply = call("POST", url, headers, json.dumps(body, ensure_ascii=False).encode())
                print(name, lang, reply.get("status", "submitted"))
            except ProviderError as error:  # e.g. the name exists already
                failed += 1
                print(name, lang, "refused:", error.code)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
