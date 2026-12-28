"""Webhooks (under /api/v1/webhooks/) and one-click unsubscribe (RFC 8058). No module flag guards them: a stop,
a bounce or an unsubscribe is honoured whatever is switched off."""

import hashlib
import hmac
import json
import logging
from datetime import UTC, datetime
from html import escape

from fastapi import APIRouter, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import HTMLResponse, PlainTextResponse

from backend.app import db as database
from backend.app.config import get_settings
from backend.app.db import User
from backend.updates import contract, delivery, email_providers

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["updates"])


# -- unsubscribe -----------------------------------------------------------------------------------------------------


def _page(lang: str, body: str) -> HTMLResponse:
    title = escape(contract.text("delivery", "unsubscribeTitle", lang))
    html = (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" '
            f'content="width=device-width, initial-scale=1"><title>{title}</title></head><body><h1>{title}</h1>'
            f"{body}</body></html>")  # fmt: skip
    return HTMLResponse(html, headers={"Content-Security-Policy": "default-src 'none'; form-action 'self'"})


def _claim(t: str) -> tuple[str, str, str]:
    found = email_providers.read_token(t)
    if found is None:
        raise HTTPException(404, "linkExpired")
    with database.session() as s:
        user = s.get(User, found[0])
        return (*found, (user.lang if user else None) or "en")


@router.get("/unsubscribe")
def unsubscribe_page(t: str = ""):
    """Only asks: mail scanners open links."""
    _, _, lang = _claim(t)
    ask = escape(contract.text("delivery", "unsubscribeAsk", lang))
    button = escape(contract.text("delivery", "unsubscribeButton", lang))
    return _page(lang, f'<p>{ask}</p><form method="post" action="?t={escape(t)}"><button>{button}</button></form>')


@router.post("/unsubscribe")
def unsubscribe(t: str = ""):
    user_id, scope, lang = _claim(t)
    with database.session() as s:
        delivery.unsubscribe(s, user_id, scope)
    return _page(lang, f"<p>{escape(contract.text('delivery', 'unsubscribeDone', lang))}</p>")


# -- Amazon SES through SNS ------------------------------------------------------------------------------------------


def _ses(raw: bytes) -> None:
    body = email_providers.verify_sns(raw)
    if body is None:
        raise HTTPException(400, "badSignature")
    if body["Type"] == "SubscriptionConfirmation":
        if email_providers.sns_url(body.get("SubscribeURL", "")):
            email_providers.fetch(body["SubscribeURL"])
        return
    if body["Type"] != "Notification":
        return
    try:
        note = json.loads(body["Message"])
        kind = note.get("notificationType") or note.get("eventType")
        ref = note.get("mail", {}).get("messageId", "")
    except (ValueError, AttributeError):
        return
    with database.session() as s:
        if delivery.seen(s, "ses", body["MessageId"], delivery.owner_of(s, ref)):
            return
        if kind == "Bounce" and note["bounce"].get("bounceType") == "Permanent":
            for one in note["bounce"].get("bouncedRecipients", []):
                email_providers.suppress(s, one["emailAddress"], "bounce")
            delivery.delivery_status(s, ref, "failed", "bounce")
        elif kind == "Complaint":
            for one in note["complaint"].get("complainedRecipients", []):
                email_providers.suppress(s, one["emailAddress"], "complaint")
        elif kind == "Delivery":
            delivery.delivery_status(s, ref, "delivered")
        s.commit()


@router.post("/webhooks/ses")
async def ses(request: Request):
    if not get_settings().ses_sns_topic_arn:
        raise HTTPException(503, "somethingWrong")
    await run_in_threadpool(_ses, await request.body())
    return {"ok": True}


# -- Meta WhatsApp ---------------------------------------------------------------------------------------------------


@router.get("/webhooks/whatsapp")
def whatsapp_verify(request: Request):
    expected = get_settings().whatsapp_verify_token
    query = request.query_params
    given = query.get("hub.verify_token", "")
    asked = bool(expected) and query.get("hub.mode") == "subscribe"
    if not asked or not hmac.compare_digest(given.encode(), expected.encode()):
        raise HTTPException(403, "forbidden")
    return PlainTextResponse(query.get("hub.challenge", ""))


def _text_of(message: dict) -> str:
    kind = message.get("type")
    if kind == "text":
        return message.get("text", {}).get("body", "")
    if kind == "button":
        return message.get("button", {}).get("text", "")
    return ""


def _quality(value: dict) -> str:
    score = str(value.get("new_quality_score") or value.get("quality_rating") or "").lower()
    if score in ("green", "yellow", "red"):
        return score
    return {"FLAGGED": "red", "UNFLAGGED": "green"}.get(value.get("event", ""), "")


def _change(s, field: str, value: dict) -> None:
    for status in value.get("statuses", []):
        owner = delivery.owner_of(s, status["id"])
        if delivery.seen(s, "meta", f"{status['id']}:{status['status']}", owner):
            continue
        errors = status.get("errors") or [{}]
        delivery.delivery_status(s, status["id"], status["status"], str(errors[0].get("code", "")))
        s.commit()
    for message in value.get("messages", []):
        if delivery.seen(s, "meta", message["id"], delivery.user_of(s, message["from"])):
            continue
        sent = message.get("timestamp")
        if sent and (datetime.now(UTC).timestamp() - int(sent)) > contract.config()["whatsapp"]["window_hours"] * 3600:
            text = _text_of(message)
            if not delivery._is_stop(text):  # too old to answer; a STOP counts however late
                s.commit()
                continue
        delivery.inbound(s, message["from"], message["id"], _text_of(message))
    if field == "phone_number_quality_update":
        delivery.number_update(s, _quality(value), value.get("current_limit", ""))
    elif field == "message_template_status_update":
        delivery.template_status(s, value.get("message_template_name", ""),
                                 value.get("message_template_language", ""), value.get("event", ""))  # fmt: skip
    elif field == "message_template_quality_update" and _quality(value) == "red":
        delivery.template_status(s, value.get("message_template_name", ""),
                                 value.get("message_template_language", ""), "low")  # fmt: skip
    s.commit()


def _whatsapp(payload: dict) -> None:
    with database.session() as s:
        for entry in payload.get("entry", []):
            for change in entry.get("changes", []):
                _change(s, change.get("field", ""), change.get("value", {}))


@router.post("/webhooks/whatsapp")
async def whatsapp_webhook(request: Request):
    secret = get_settings().whatsapp_app_secret
    if not secret:
        raise HTTPException(503, "somethingWrong")
    raw = await request.body()
    signature = "sha256=" + hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(signature.encode(), request.headers.get("x-hub-signature-256", "").encode()):
        raise HTTPException(400, "badSignature")
    try:
        payload = json.loads(raw)
    except ValueError:
        raise HTTPException(400, "badContent") from None
    await run_in_threadpool(_whatsapp, payload)
    return {"ok": True}
