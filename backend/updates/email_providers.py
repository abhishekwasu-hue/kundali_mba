"""Email of the subscription service: the provider chosen by EMAIL_PROVIDER, one-click unsubscribe (RFC 8058),
suppressed addresses, and the check of an Amazon SNS notice (SES bounces and complaints). docs/OPS_EMAIL.md."""

import base64
import json
import re
import smtplib
import urllib.parse
import urllib.request
from functools import lru_cache

from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from sqlalchemy.orm import Session

from backend.app import mail
from backend.app.config import get_settings
from backend.app.security import keyed_hash
from backend.updates.contract import Attachment, ProviderError
from backend.updates.models import EmailSuppression


def _refusal(error: Exception) -> ProviderError:
    """A code for the send log; never the address the relay echoes back."""
    if isinstance(error, smtplib.SMTPRecipientsRefused):
        return ProviderError("recipientRefused", permanent=True)
    if isinstance(error, smtplib.SMTPResponseException):
        return ProviderError(f"smtp{error.smtp_code}", permanent=error.smtp_code >= 500)
    return ProviderError(type(error).__name__[:32])


class SmtpEmail:
    def send(self, address: str, subject: str, text: str, html: str | None = None,
             headers: dict[str, str] | None = None, attachments: list[Attachment] | None = None) -> str:  # fmt: skip
        try:
            mail.send_notice(address, subject, text, headers, attachments, html)
        except (OSError, smtplib.SMTPException) as error:
            raise _refusal(error) from None
        return ""


class SesEmail:
    """Amazon SES over its SMTP interface. The reply to DATA carries the message id that SNS notices name."""

    def send(self, address: str, subject: str, text: str, html: str | None = None,
             headers: dict[str, str] | None = None, attachments: list[Attachment] | None = None) -> str:  # fmt: skip
        s = get_settings()
        if not (s.ses_region and s.ses_smtp_user and s.ses_smtp_password and s.ses_from):
            raise ProviderError("notConfigured", permanent=True)
        headers = dict(headers or {})
        if s.ses_configuration_set:
            headers["X-SES-CONFIGURATION-SET"] = s.ses_configuration_set
        message = mail.build(s.ses_from, address, subject, text, headers, attachments, html)
        try:
            reply = mail.deliver(message, f"email-smtp.{s.ses_region}.amazonaws.com", 587, s.ses_smtp_user,
                                 s.ses_smtp_password, want_reply=True)  # fmt: skip
        except (OSError, smtplib.SMTPException) as error:
            raise _refusal(error) from None
        found = re.match(r"Ok\s+(\S+)", reply)
        return found[1][:128] if found else ""


class FakeEmail:
    """Tests only: keeps what would have been sent; `fail` makes the next sends raise it."""

    def __init__(self) -> None:
        self.sent: list[dict] = []
        self.fail: ProviderError | None = None

    def send(self, address: str, subject: str, text: str, html: str | None = None,
             headers: dict[str, str] | None = None, attachments: list[Attachment] | None = None) -> str:  # fmt: skip
        if self.fail:
            raise self.fail
        self.sent.append({"to": address, "subject": subject, "text": text, "html": html,
                          "headers": headers or {}, "attachments": attachments or []})  # fmt: skip
        return f"fake-mail-{len(self.sent)}"


FAKE = FakeEmail()
PROVIDERS = {"smtp": SmtpEmail, "ses": SesEmail}


def provider():
    s = get_settings()
    if s.email_provider == "fake" and not s.production:
        return FAKE
    if s.email_provider not in PROVIDERS:
        raise ProviderError("notConfigured", permanent=True)
    return PROVIDERS[s.email_provider]()


def configured() -> bool:
    s = get_settings()
    if s.email_provider == "ses":
        return bool(s.ses_region and s.ses_smtp_user and s.ses_from)
    if s.email_provider == "fake":
        return not s.production
    return bool(s.smtp_host)


# -- suppression ---------------------------------------------------------------------------------------------------


def address_hash(address: str) -> str:
    return keyed_hash("email:" + address.strip().lower())


def suppressed(db: Session, address: str) -> bool:
    return db.get(EmailSuppression, address_hash(address)) is not None


def suppress(db: Session, address: str, reason: str) -> None:
    """The caller commits."""
    if not suppressed(db, address):
        db.add(EmailSuppression(email_hash=address_hash(address), reason=reason))
        db.flush()


# -- unsubscribe -----------------------------------------------------------------------------------------------------

SCOPES = ("updates", "reports", "horoscope", "alerts", "consultations", "offers")


def token(user_id: str, scope: str) -> str:
    """Never expires: an old mail's link must still work."""
    return f"{user_id}.{scope}.{keyed_hash(f'unsubscribe:{user_id}:{scope}')[:32]}"


def read_token(value: str) -> tuple[str, str] | None:
    parts = value.split(".")
    if len(parts) != 3 or parts[1] not in SCOPES:
        return None
    good = token(parts[0], parts[1])
    return (parts[0], parts[1]) if keyed_hash(value) == keyed_hash(good) else None


def unsubscribe_url(user_id: str, scope: str) -> str:
    """Empty when the public address is not set."""
    base = get_settings().public_base_url.rstrip("/")
    return f"{base}/api/v1/unsubscribe?t={token(user_id, scope)}" if base else ""


def unsubscribe_headers(user_id: str, scope: str) -> dict[str, str] | None:
    url = unsubscribe_url(user_id, scope)
    return {"List-Unsubscribe": f"<{url}>", "List-Unsubscribe-Post": "List-Unsubscribe=One-Click"} if url else None


# -- Amazon SNS ------------------------------------------------------------------------------------------------------

def sns_url(value: str) -> bool:
    """Amazon SNS in the region of our own topic, and nothing else under amazonaws.com."""
    parts, arn = urllib.parse.urlsplit(value), get_settings().ses_sns_topic_arn.split(":")
    region = arn[3] if len(arn) == 6 else ""
    return bool(region) and parts.scheme == "https" and parts.netloc == f"sns.{region}.amazonaws.com"


def fetch(url: str) -> bytes:
    """Only ever called with a URL `sns_url` accepted."""
    with urllib.request.urlopen(url, timeout=10) as reply:  # noqa: S310
        return reply.read(64_000)


@lru_cache(maxsize=4)
def _certificate(url: str):
    return x509.load_pem_x509_certificate(fetch(url))


def sns_signed(body: dict) -> str:
    keys = ["Message", "MessageId", "Subject", "Timestamp", "TopicArn", "Type"]
    if body.get("Type") != "Notification":
        keys = ["Message", "MessageId", "SubscribeURL", "Timestamp", "Token", "TopicArn", "Type"]
    return "".join(f"{k}\n{body[k]}\n" for k in keys if k in body)


def verify_sns(raw: bytes) -> dict | None:
    """The notice, when it is signed by Amazon SNS and from our own topic."""
    try:
        body = json.loads(raw)
        url = body["SigningCertURL"]
        if body["TopicArn"] != get_settings().ses_sns_topic_arn or not sns_url(url) or not url.endswith(".pem"):
            return None
        digest = hashes.SHA256() if body.get("SignatureVersion") == "2" else hashes.SHA1()  # noqa: S303 - SNS v1
        _certificate(url).public_key().verify(
            base64.b64decode(body["Signature"]), sns_signed(body).encode(), padding.PKCS1v15(), digest
        )
        return body
    except (ValueError, KeyError, TypeError, AttributeError, InvalidSignature, OSError):
        return None
