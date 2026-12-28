"""Change order 16, S3: queue, providers, fallback, limits, webhooks, STOP, unsubscribe and the sign-in code.
No network: the providers are fakes or are given recorded replies (backend/tests/fixtures/updates)."""

import base64
import hashlib
import hmac
import io
import json
import urllib.error
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.x509.oid import NameOID
from fastapi.testclient import TestClient
from sqlalchemy import select

from backend import i18n
from backend.app import config, db, mail, notify, privacy, sms
from backend.app.main import create_app
from backend.app.money.models import Entitlement
from backend.app.security import decrypt, encrypt, keyed_hash, limiter
from backend.tools import submit_whatsapp_templates
from backend.updates import compose, contract, delivery, email_providers, push, subscription, whatsapp
from backend.updates.models import (
    ChannelState,
    EmailSuppression,
    ProviderEvent,
    UpdateMessage,
    UpdateSend,
    UpdateSettings,
    UpdateTemplate,
    WhatsAppContact,
    WhatsAppUsage,
)

FIXTURES = Path(__file__).parent / "fixtures" / "updates"
PHONE, ADDRESS = "+910000000000", "fiction@example.com"  # fictional
AT = datetime(2027, 1, 10, 6, 0)


def fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


@pytest.fixture
def client(tmp_path, monkeypatch):
    for key, value in {
        "RUN_WORKER_IN_API": "false", "EMAIL_PROVIDER": "fake", "WHATSAPP_PROVIDER": "fake",
        "PUBLIC_BASE_URL": "https://example.com", "WHATSAPP_APP_SECRET": "app-secret",
        "WHATSAPP_VERIFY_TOKEN": "verify-me", "SES_SNS_TOPIC_ARN": "arn:aws:sns:ap-south-1:1:ses",
    }.items():  # fmt: skip
        monkeypatch.setenv(key, value)
    config.get_settings.cache_clear()
    monkeypatch.setattr(delivery, "now", lambda: AT)
    monkeypatch.setattr(notify, "now", lambda: AT)
    factory = db.init_engine(f"sqlite:///{tmp_path}/test.db")
    db.Base.metadata.create_all(factory.kw["bind"])
    email_providers.FAKE.sent.clear()
    whatsapp.FAKE.posted.clear()
    email_providers.FAKE.fail = whatsapp.FAKE.fail = None
    owner_texts = [{"id": "t1", "lang": "en", "body": "body", "hash": contract.text_hash("body")}]
    monkeypatch.setattr(compose, "templates", lambda: owner_texts)
    with db.session() as s:
        for name in ("email_notices", "whatsapp", "push", "subscriptions"):
            s.add(db.FeatureFlag(name=name, enabled=True))
        s.add(UpdateTemplate(template_id="t1", lang="en", body_hash=contract.text_hash("body"), status="approved"))
        for row in whatsapp.review_rows():
            s.add(UpdateTemplate(template_id=row["id"], lang=row["lang"], body_hash=row["hash"], status="approved"))
        s.commit()
    with TestClient(create_app()) as test_client:
        yield test_client
    config.get_settings.cache_clear()


def person(uid="u1", *, channels=("app", "email", "whatsapp"), phone=PHONE, address=ADDRESS) -> str:
    with db.session() as s:
        s.add(db.User(id=uid, lang="en", email_enc=encrypt(address), email_hash=keyed_hash("email:" + address),
                      phone_enc=encrypt(phone), phone_hash=keyed_hash("phone:" + phone)))  # fmt: skip
        s.add(db.Profile(id=f"p{uid}", user_id=uid, relation="self", data_enc=encrypt({})))
        for purpose in ("storage", "email_updates", "whatsapp_updates"):
            s.add(db.Consent(user_id=uid, purpose=purpose, version="1", given_at=AT - timedelta(days=30)))
        for key in ("updates", "updates_whatsapp"):
            s.add(Entitlement(id=f"{uid}-{key}", user_id=uid, key=key, subscription_id=f"sub-{uid}",
                              expires_at=AT + timedelta(days=300)))  # fmt: skip
        s.add(UpdateSettings(user_id=uid, channels=json.dumps(list(channels)), topics="[]"))
        s.commit()
    return uid


def message(uid="u1", mid="m1", *, private=False, pdf=False, template="update_ad_change") -> str:
    blocks = [{"part": "meaning", "text": "A steady period for study.", "source": "BPHS 1"}]
    if private:
        blocks.append({"part": "note", "text": "SECRET-HEALTH", "private": True})
    data = contract.Message(
        kind="ad_change", lang="en", send_on=AT.date(), events=[], templates=["t1"], title="A new sub-period",
        short="A new sub-period begins.", blocks=blocks, whatsapp_template=template, pdf=pdf,
        whatsapp_vars={"name": "Asha", "dates": "2027", "lord": "Jupiter", "meaning": "Study\nwell.",
                       "action": "Plan.", "note": "Lagna."},
        link_path=f"/updates/{mid}",
    )  # fmt: skip
    with db.session() as s:
        s.add(UpdateMessage(id=mid, user_id=uid, profile_id=f"p{uid}", kind="ad_change", dedup_key=mid,
                            send_on=AT.date(), lang="en", data_enc=encrypt(data.model_dump(mode="json"))))  # fmt: skip
        s.commit()
    return mid


def queue(mid="m1") -> list[str]:
    with db.session() as s:
        out = contract.enqueue(s, mid, AT)
        s.commit()
        return out


def drain(at=AT) -> None:
    with db.session() as s:
        for _ in range(100):
            if not contract.run_send_one(s, at):
                return
    raise AssertionError("the queue does not empty")


def sends(**where) -> list[UpdateSend]:
    with db.session() as s:
        return list(s.scalars(select(UpdateSend).filter_by(**where).order_by(UpdateSend.id)))


def status(**where) -> dict[str, str]:
    return {r.channel: r.status for r in sends(**where)}


def one(model, key):
    with db.session() as s:
        return s.get(model, key)


def add(row) -> None:
    with db.session() as s:
        s.merge(row)
        s.commit()


def rows(model) -> list:
    with db.session() as s:
        return list(s.scalars(select(model)))


def meta(client, payload: dict, secret="app-secret"):
    raw = json.dumps(payload).encode()
    signature = "sha256=" + hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
    return client.post("/api/v1/webhooks/whatsapp", content=raw, headers={"x-hub-signature-256": signature})


def inbound(client, body: str, mid="wamid.in1", sender: str = ""):
    payload = fixture("meta_webhooks.json")["text"]
    sent = payload["entry"][0]["changes"][0]["value"]["messages"][0]
    sent["id"], sent["text"]["body"], sent["from"] = mid, body, sender or PHONE.lstrip("+")
    assert meta(client, payload).status_code == 200


def report(client, ref: str, state: str, code=0):
    payload = fixture("meta_webhooks.json")["status"]
    entry = payload["entry"][0]["changes"][0]["value"]["statuses"][0]
    entry["id"], entry["status"], entry["errors"] = ref, state, [{"code": code}] if code else []
    assert meta(client, payload).status_code == 200


# -- the pipeline ---------------------------------------------------------------------------------------------------


def test_a_message_goes_once_on_each_chosen_channel(client):
    person()
    message(private=True)
    assert queue() == ["app", "email", "whatsapp"] and queue() == ["app", "email", "whatsapp"]
    drain()
    drain()
    assert status() == {"app": "sent", "email": "sent", "whatsapp": "sent"} and len(sends()) == 3
    assert one(UpdateMessage, "m1").status == "sent"
    assert len(rows(db.Notification)) == 1 and rows(db.Outbox) == []  # no second copy by the notice outbox
    [sent] = email_providers.FAKE.sent
    assert sent["headers"]["List-Unsubscribe-Post"] == "List-Unsubscribe=One-Click"
    assert "SECRET" not in sent["subject"] + sent["text"] + sent["html"] and "BPHS 1" in sent["text"]
    [posted] = whatsapp.FAKE.posted
    values = [p["text"] for p in posted["template"]["components"][0]["parameters"]]
    assert values == ["Asha", "2027", "Jupiter", "Study well.", "Plan.", "Lagna.", "https://example.com/#/updates/m1"]
    assert "SECRET" not in json.dumps(posted)


def test_gates_at_send_time(client):
    person()
    message()
    queue()
    with db.session() as s:
        for row in s.scalars(select(db.Consent).where(db.Consent.purpose == "email_updates")):
            row.withdrawn_at = AT
        s.get(UpdateTemplate, ("wa:update_ad_change", "en")).status = "review_pending"
        s.commit()
    drain()
    assert status() == {"app": "sent", "email": "skipped", "whatsapp": "queued"}  # waits for the owner
    add(ChannelState(channel="whatsapp", killed=True))
    drain(AT + timedelta(hours=7))
    assert status()["whatsapp"] == "queued" and whatsapp.FAKE.posted == []
    drain(AT + timedelta(days=8))
    assert status()["whatsapp"] == "skipped"


def test_an_unapproved_message_and_a_lapsed_plan_are_not_sent(client, monkeypatch):
    person()
    message()
    queue()
    monkeypatch.setattr(compose, "templates", lambda: [])
    drain()
    assert set(status().values()) == {"queued"}
    with db.session() as s:
        for row in s.scalars(select(Entitlement)):
            row.revoked_at = AT
        s.commit()
    drain(AT + timedelta(hours=7))
    assert set(status().values()) == {"skipped"}
    message(mid="m2")
    assert queue("m2") == [] and queue("none") == []


def test_quiet_hours_hold_the_message(client):
    person()
    message()
    queue()
    add(db.NotificationSettings(user_id="u1", categories="{}", quiet_from="11:00", quiet_to="13:00",
                                utc_offset_minutes=330))  # fmt: skip
    drain()  # 11:30 in India
    assert set(status().values()) == {"queued"} and {r.send_after for r in sends()} == {datetime(2027, 1, 10, 7, 30)}
    drain(datetime(2027, 1, 10, 7, 30))
    assert set(status().values()) == {"sent"}


def test_error_131049_falls_back_and_is_not_retried_for_a_day(client):
    person(channels=("whatsapp",))
    message()
    queue()
    whatsapp.FAKE.fail = contract.ProviderError("131049", permanent=True)
    drain()
    assert status() == {"whatsapp": "fallback", "app": "sent", "email": "sent"}
    whatsapp.FAKE.fail = None
    message(mid="m2")
    queue("m2")
    drain(AT + timedelta(hours=23))
    assert status(message_id="m2")["whatsapp"] == "fallback" and not whatsapp.FAKE.posted
    message(mid="m3")
    queue("m3")
    drain(AT + timedelta(hours=25))
    assert len(whatsapp.FAKE.posted) == 1


def test_a_passing_failure_is_retried_and_then_falls_back(client):
    person(channels=("email",))
    message()
    queue()
    email_providers.FAKE.fail = contract.ProviderError("smtp451")
    at = AT
    for attempt in (1, 2, 3):
        drain(at)
        row = sends(channel="email")[0]
        assert row.attempts == attempt
        at = max(at, row.send_after)
    assert status() == {"email": "failed", "app": "sent"}


def test_marketing_limits_per_user_and_per_day(client):
    person(channels=("whatsapp",))
    for mid in ("m1", "m2", "m3"):
        message(mid=mid)
        queue(mid)
    drain()
    assert len(whatsapp.FAKE.posted) == 2
    assert [r.status for r in sends()].count("queued") == 1
    drain(AT + timedelta(hours=25))
    assert [r.status for r in sends()] == ["sent"] * 3
    add(ChannelState(channel="whatsapp", daily_limit=0))
    person("u2", phone="+910000000001", address="two@example.com", channels=("whatsapp",))
    message("u2", "m4")
    queue("m4")
    drain()
    assert status(message_id="m4") == {"whatsapp": "queued"}


def test_a_reply_opens_the_allowance_again(client, monkeypatch):
    person(channels=("whatsapp",))
    monkeypatch.setattr(contract, "ask_question", lambda *a, **k: "")
    for mid in ("m1", "m2"):
        message(mid=mid)
        queue(mid)
    drain()
    monkeypatch.setattr(delivery, "now", lambda: AT + timedelta(minutes=5))
    with db.session() as s:
        delivery.inbound(s, PHONE, "wamid.x", "thanks", AT + timedelta(minutes=5))
    message(mid="m3")
    queue("m3")
    drain(AT + timedelta(minutes=10))
    assert len(whatsapp.FAKE.posted) == 3


def test_a_suppressed_address_gets_the_app_copy_only(client):
    person(channels=("email",))
    message()
    queue()
    with db.session() as s:
        email_providers.suppress(s, ADDRESS.upper(), "bounce")
        s.commit()
    drain()
    assert status() == {"email": "failed", "app": "sent"} and email_providers.FAKE.sent == []


def test_the_digest_and_the_birthday_do_not_go_by_whatsapp(client):
    person()
    message(template="")  # no change inside it: nothing for WhatsApp
    assert queue() == ["app", "email"]


def test_birthday_pdf_and_missing_configuration(client, monkeypatch):
    person(channels=("email", "whatsapp"))
    message(pdf=True)
    monkeypatch.setattr(compose, "pdf_of", lambda m: b"%PDF-1")
    monkeypatch.setenv("WHATSAPP_PROVIDER", "log")
    config.get_settings.cache_clear()
    queue()
    drain()
    assert email_providers.FAKE.sent[0]["attachments"][0].content == b"%PDF-1"
    assert sends(channel="whatsapp")[0].error == "notConfigured"


def test_push_is_logged_and_a_dead_device_removed(client, monkeypatch):
    person(channels=("app",))
    message()
    add(db.Device(id="d1", user_id="u1", token_hash="h", token_enc=encrypt("tok"), platform="android"))
    got = []
    monkeypatch.setattr(notify, "get_push", lambda: type("P", (), {"send": lambda self, *a: got.append(a)})())
    queue()
    drain()
    assert got == [("tok", "android", "alerts", "updateMessage", "en")]
    assert status() == {"app": "sent", "push": "sent"}

    def dead(*_a):
        raise contract.ProviderError("unregistered", True)

    monkeypatch.setattr(notify, "get_push", lambda: type("P", (), {"send": staticmethod(dead)})())
    message(mid="m2")
    queue("m2")
    drain()
    assert status(message_id="m2")["push"] == "failed" and one(db.Device, "d1") is None


def test_service_notice_queues_email_and_the_utility_template(client):
    person()
    with db.session() as s:
        contract.service_notice(s, "u1", "preDebitNotice", {}, "account")
        s.commit()
    assert [r.channel for r in rows(db.Outbox)] == ["email"]
    drain()
    [posted] = whatsapp.FAKE.posted
    assert posted["template"]["name"] == "notice_preDebitNotice" and sends()[0].category == "utility"
    assert all(f"notice_{code}" in whatsapp.templates() for code in contract.NOTICE_CODES)


# -- webhooks and STOP ------------------------------------------------------------------------------------------------


def test_meta_status_webhooks(client):
    person(channels=("whatsapp",))
    message()
    queue()
    drain()
    ref = "wamid.fake1"  # the provider's own id; only its hash is stored
    assert sends()[0].provider_ref == delivery.ref_key(ref)
    report(client, ref, "read")
    report(client, ref, "delivered")  # never backwards
    report(client, ref, "read")
    assert sends()[0].status == "read"
    message(mid="m2")
    queue("m2")
    drain()
    report(client, "wamid.fake2", "failed", 131049)
    drain()
    assert status(message_id="m2") == {"whatsapp": "fallback", "app": "sent", "email": "sent"}
    assert one(WhatsAppContact, keyed_hash("phone:" + PHONE)).marketing_retry_after == AT + timedelta(hours=24)


def test_webhooks_are_checked(client):
    assert meta(client, {}, secret="wrong").status_code == 400
    ok = client.get(
        "/api/v1/webhooks/whatsapp",
        params={"hub.mode": "subscribe", "hub.verify_token": "verify-me", "hub.challenge": "42"},
    )
    assert ok.text == "42"
    assert client.get("/api/v1/webhooks/whatsapp", params={"hub.mode": "subscribe"}).status_code == 403


def test_quality_tier_and_template_status(client):
    add(db.User(id="boss"))
    add(db.UserRole(user_id="boss", role="admin"))
    assert meta(client, fixture("meta_webhooks.json")["quality"]).status_code == 200
    state = one(ChannelState, "whatsapp")
    assert (state.quality, state.marketing_paused, state.daily_limit) == ("red", True, 1000)
    assert len(rows(db.Notification)) == 1
    person(channels=("whatsapp",))
    message()
    queue()
    drain()
    assert status() == {"whatsapp": "queued"}
    meta(client, fixture("meta_webhooks.json")["template"])
    assert one(UpdateTemplate, ("wa:update_ad_change", "en")).meta_status == "rejected"


@pytest.mark.parametrize("word", ["STOP", " stop. ", "थांबवा", "रोको।"])
def test_stop_turns_whatsapp_off_at_once(client, word):
    person()
    message()
    queue()
    inbound(client, word)
    inbound(client, word)  # a repeated delivery
    with db.session() as s:
        assert not contract.has_consent(s, "u1", "whatsapp_updates")
    [posted] = whatsapp.FAKE.posted
    assert posted["type"] == "text" and status(message_id="m1")["whatsapp"] == "skipped"
    drain()
    assert len(whatsapp.FAKE.posted) == 1 and status(message_id="m1")["email"] == "sent"
    assert one(WhatsAppContact, keyed_hash("phone:" + PHONE)).stopped_at == AT


def test_a_question_in_the_window_is_answered_and_counted(client, monkeypatch):
    person()
    asked = []
    monkeypatch.setattr(
        contract,
        "ask_question",
        lambda s, uid, text, *, key, channel, profile_id=None: asked.append((uid, key)) or "Answer",
    )
    monkeypatch.setattr(subscription, "quota_of", lambda s, uid: 6)
    free = contract.config()["whatsapp"]["service_free_replies_per_month"]
    key = (keyed_hash("phone:" + PHONE), AT.strftime("%Y-%m"))
    add(WhatsAppUsage(phone_hash=key[0], month=key[1], service_replies=free, charged_replies=0))
    inbound(client, "When will work settle?")
    inbound(client, "When will work settle?")  # the same delivery again
    assert not asked and "YES" in whatsapp.FAKE.posted[0]["text"]["body"]
    assert "6" in whatsapp.FAKE.posted[0]["text"]["body"]
    inbound(client, "Yes.", mid="wamid.in2")
    assert asked == [("u1", "wamid.in1")] and whatsapp.FAKE.posted[1]["text"]["body"] == "Answer"
    inbound(client, "yes", mid="wamid.in3")  # nothing is waiting for a yes
    assert len(asked) == 1 and len(whatsapp.FAKE.posted) == 2
    usage = one(WhatsAppUsage, key)
    assert (usage.service_replies, usage.charged_replies) == (free + 2, 2)
    assert sends()[0].category == "service" and len(rows(ProviderEvent)) == 3


def test_a_late_yes_confirms_nothing(client, monkeypatch):
    person()
    monkeypatch.setattr(subscription, "quota_of", lambda s, uid: 6)
    inbound(client, "When will work settle?")
    monkeypatch.setattr(delivery, "now", lambda: AT + timedelta(hours=25))
    inbound(client, "yes", mid="wamid.in2")
    assert len(whatsapp.FAKE.posted) == 1


def test_replies_are_throttled_but_distress_is_always_answered(client, monkeypatch):
    person()
    monkeypatch.setattr(subscription, "quota_of", lambda s, uid: 6)
    for n in range(8):
        inbound(client, f"question {n}", mid=f"wamid.t{n}")
    assert len(whatsapp.FAKE.posted) == contract.config()["whatsapp"]["replies_per_hour"]
    inbound(client, "I want to kill myself", mid="wamid.care")
    assert whatsapp.FAKE.posted[-1]["text"]["body"] == i18n.t("careMessage", "en")


@pytest.mark.parametrize("text", ["STOP marriage messages", "stop please", "Unsubscribe", "थांबवा आता"])
def test_a_message_that_opens_with_a_stop_word_is_stop(client, text):
    person()
    inbound(client, text)
    with db.session() as s:
        assert not contract.has_consent(s, "u1", "whatsapp_updates")


def test_repeated_stops_are_confirmed_once(client):
    person()
    for n in range(3):
        inbound(client, "STOP", mid=f"wamid.s{n}")
    assert len(whatsapp.FAKE.posted) == 1
    limiter.clear()
    for n in range(3):  # a number we do not know
        inbound(client, "STOP", mid=f"wamid.u{n}", sender="910000000009")
    assert len(whatsapp.FAKE.posted) == 2


def test_modules_off_stop_replies_queued_sends_and_the_code_by_whatsapp(client, monkeypatch):
    person()
    message()
    queue()
    monkeypatch.setattr(subscription, "quota_of", lambda s, uid: 6)
    with db.session() as s:
        s.get(db.FeatureFlag, "subscriptions").enabled = False
        s.commit()
    inbound(client, "When will work settle?")
    drain()
    assert not whatsapp.FAKE.posted and not email_providers.FAKE.sent and set(status().values()) == {"queued"}
    with db.session() as s:
        s.get(db.FeatureFlag, "whatsapp").enabled = False
        s.commit()
    assert isinstance(sms.get_sms_sender(), sms.LogSender)
    inbound(client, "STOP", mid="wamid.stop")
    assert not whatsapp.FAKE.posted
    with db.session() as s:  # the STOP itself is honoured
        assert not contract.has_consent(s, "u1", "whatsapp_updates")


def test_the_sns_certificate_host_is_that_of_our_topics_region(client):
    assert email_providers.sns_url("https://sns.ap-south-1.amazonaws.com/x.pem")
    for url in ("https://sns.us-east-1.amazonaws.com/x.pem", "https://sns.evil.amazonaws.com/x.pem",
                "http://sns.ap-south-1.amazonaws.com/x.pem"):  # fmt: skip
        assert not email_providers.sns_url(url)


def test_provider_ids_are_kept_only_as_hashes_and_go_with_the_account(client):
    person()
    message()
    queue()
    drain()
    report(client, "wamid.fake1", "delivered")
    inbound(client, "STOP", mid="wamid.HBgMOTEwMDAwMDAwMDAw")
    add(WhatsAppUsage(phone_hash=keyed_hash("phone:" + PHONE), month="2026-12", service_replies=1,
                      charged_replies=0))  # fmt: skip
    for one_send in sends():
        assert "wamid" not in (one_send.provider_ref or "")
    assert rows(ProviderEvent) and all("wamid" not in e.event_id and e.user_id == "u1" for e in rows(ProviderEvent))
    with db.session() as s:
        privacy.delete_account(s, s.get(db.User, "u1"))
    assert not rows(ProviderEvent) and not rows(WhatsAppUsage) and not rows(WhatsAppContact)


def test_the_emailed_pdf_leaves_out_private_blocks(client):
    person()
    message(private=True, pdf=True)
    with db.session() as s:
        data = contract.Message.model_validate(decrypt(s.get(UpdateMessage, "m1").data_enc))
    page = compose.html_of(data)
    assert "SECRET-HEALTH" not in page and "A steady period for study." in page


def signer(monkeypatch):
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "sns.test")])
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
            .serial_number(1).not_valid_before(datetime(2026, 1, 1)).not_valid_after(datetime(2040, 1, 1))
            .sign(key, hashes.SHA256()))  # fmt: skip
    monkeypatch.setattr(email_providers, "fetch", lambda url: cert.public_bytes(serialization.Encoding.PEM))
    email_providers._certificate.cache_clear()

    def make(note: dict, mid: str, topic="arn:aws:sns:ap-south-1:1:ses") -> bytes:
        body = {"Type": "Notification", "MessageId": mid, "TopicArn": topic, "Message": json.dumps(note),
                "Timestamp": "2027-01-10T06:00:00Z", "SignatureVersion": "2",
                "SigningCertURL": "https://sns.ap-south-1.amazonaws.com/x.pem"}  # fmt: skip
        signed = key.sign(email_providers.sns_signed(body).encode(), padding.PKCS1v15(), hashes.SHA256())
        return json.dumps(body | {"Signature": base64.b64encode(signed).decode()}).encode()

    return make


def test_ses_bounces_and_complaints_suppress_the_address(client, monkeypatch):
    person(channels=("email",))
    message()
    queue()
    drain()
    ref = "fake-mail-1"
    make = signer(monkeypatch)
    hashed = email_providers.address_hash(ADDRESS)

    def post(kind: str, mid: str, **kwargs):
        text = json.dumps(fixture("ses_notices.json")[kind]).replace("ADDRESS", ADDRESS).replace("REF", ref)
        return client.post("/api/v1/webhooks/ses", content=make(json.loads(text), mid, **kwargs))

    assert post("delivery", "1").status_code == 200 and sends()[0].status == "delivered"
    assert post("transient", "2").status_code == 200 and one(EmailSuppression, hashed) is None
    assert post("bounce", "3", topic="arn:other").status_code == 400
    assert post("bounce", "4").status_code == 200 and post("bounce", "4").status_code == 200
    assert one(EmailSuppression, hashed).reason == "bounce"
    assert post("complaint", "5").status_code == 200
    assert client.post("/api/v1/webhooks/ses", content=b"{}").status_code == 400


def test_one_click_unsubscribe_works_with_every_flag_off(client):
    person()
    message()
    queue()
    with db.session() as s:
        for row in s.scalars(select(db.FeatureFlag)):
            row.enabled = False
        s.commit()
    url = email_providers.unsubscribe_url("u1", "updates").removeprefix("https://example.com")
    assert client.get(url).status_code == 200
    with db.session() as s:
        assert contract.has_consent(s, "u1", "email_updates")  # opening the link changes nothing
    assert client.post(url, data={"List-Unsubscribe": "One-Click"}).status_code == 200
    with db.session() as s:
        assert not contract.has_consent(s, "u1", "email_updates")
    assert status()["email"] == "skipped"
    assert client.post(url + "x").status_code == 404
    offers = email_providers.unsubscribe_url("u1", "offers").removeprefix("https://example.com")
    assert client.post(offers).status_code == 200
    assert json.loads(one(db.NotificationSettings, "u1").categories) == {"offers": False}


def test_other_mails_carry_the_header_and_marketing_is_not_sent_as_utility(client):
    person()
    add(db.Consent(user_id="u1", purpose="whatsapp", version="1"))
    with db.session() as s:
        notify.notify(s, "u1", "reports", "reportReady")
        notify.notify(s, "u1", "horoscope", "horoscopeReady")
        s.commit()
        while notify.run_one(s, AT):
            pass
    assert len(email_providers.FAKE.sent) == 2
    assert all("List-Unsubscribe" in m["headers"] for m in email_providers.FAKE.sent)
    assert [p["template"]["name"] for p in whatsapp.FAKE.posted] == ["account_notice"]


# -- the providers against recorded replies -----------------------------------------------------------------------


def test_meta_cloud_posts_and_reads_errors(client, monkeypatch):
    calls = []

    def call(method, url, headers, data):
        calls.append((method, url, json.loads(data)))
        return fixture("meta_send_reply.json")

    cloud = whatsapp.MetaCloud("tok", "555", "v21.0", call=call)
    assert cloud.send_template(PHONE, whatsapp.AUTH_TEMPLATE, "mr", ["123456"]) == "wamid.HBgMFIXTURE0001"
    assert calls[0][1] == "https://graph.facebook.com/v21.0/555/messages"
    assert [c["type"] for c in calls[0][2]["template"]["components"]] == ["body", "button"]
    body = (FIXTURES / "meta_error_131049.json").read_bytes()

    def refuse(request, timeout):
        raise urllib.error.HTTPError(request.full_url, 400, "bad", {}, io.BytesIO(body))

    monkeypatch.setattr(whatsapp.urllib.request, "urlopen", refuse)
    with pytest.raises(contract.ProviderError) as error:
        whatsapp.MetaCloud("tok", "555", "v21.0").send_text(PHONE, "hi")
    assert error.value.code == "131049" and PHONE not in str(error.value)


def test_ses_takes_the_message_id_from_the_relay(client, monkeypatch):
    monkeypatch.setenv("EMAIL_PROVIDER", "ses")
    for key in ("SES_REGION", "SES_SMTP_USER", "SES_SMTP_PASSWORD"):
        monkeypatch.setenv(key, "x")
    monkeypatch.setenv("SES_FROM", "Kundli <updates@example.com>")
    config.get_settings.cache_clear()
    seen = {"rcpt": 250}

    class Relay:
        def __init__(self, host, port, timeout):
            seen["host"] = host

        def __enter__(self):
            return self

        def __exit__(self, *_a):
            return False

        def starttls(self, context):
            pass

        def login(self, user, password):
            pass

        def ehlo_or_helo_if_needed(self):
            pass

        def mail(self, sender):
            seen["from"] = sender
            return 250, b"ok"

        def rcpt(self, to):
            return seen["rcpt"], b"ok"

        def data(self, raw):
            seen["raw"] = raw
            return 250, b"Ok 0100abc-000000"

    monkeypatch.setattr(mail.smtplib, "SMTP", Relay)
    ref = email_providers.provider().send(ADDRESS, "s", "t", "<p>t</p>", {"List-Unsubscribe": "<https://x>"},
                                          [contract.Attachment(filename="a.pdf", content=b"%PDF")])  # fmt: skip
    assert ref == "0100abc-000000" and seen["host"] == "email-smtp.x.amazonaws.com"
    assert seen["from"] == "updates@example.com" and b"List-Unsubscribe" in seen["raw"] and b"a.pdf" in seen["raw"]
    seen["rcpt"] = 550
    with pytest.raises(contract.ProviderError) as error:
        email_providers.provider().send(ADDRESS, "s", "t")
    assert error.value.code == "smtp550" and error.value.permanent


def test_fcm_signs_in_and_sends_a_general_line(client):
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                            serialization.NoEncryption()).decode()  # fmt: skip
    calls = []

    def call(method, url, headers, data):
        calls.append((url, data))
        return {"access_token": "a", "expires_in": 3600}

    sender = push.FcmPush("proj", {"client_email": "a@b.example", "private_key": pem}, call=call)
    sender.send("tok", "android", "alerts", "updateMessage", "en")
    sender.send("tok", "ios", "account", "deletionScheduled", "en")
    assert len(calls) == 3 and calls[1][0] == "https://fcm.googleapis.com/v1/projects/proj/messages:send"
    first, second = (json.loads(c[1])["message"]["notification"]["body"] for c in calls[1:])
    assert first == i18n.strings()["en"]["mail_updateMessage"] and second == i18n.strings()["en"]["mail_other"]


def test_sign_in_code_by_authentication_template(client, monkeypatch):
    sms.get_sms_sender().send(PHONE, "123456")
    assert whatsapp.FAKE.posted[0]["template"]["name"] == "sign_in_code"
    monkeypatch.setenv("WHATSAPP_PROVIDER", "log")
    config.get_settings.cache_clear()
    assert isinstance(sms.get_sms_sender(), sms.LogSender)


def test_templates_in_three_languages_and_the_submit_script(client, monkeypatch, capsys):
    for name, template in whatsapp.templates().items():
        for lang in contract.LANGS:
            numbers = [f"{{{{{n}}}}}" for n in range(1, len(template["variables"]) + 1)]
            body = template["body"][lang]
            assert all(n in body for n in numbers) and body.count("{{") == len(numbers), (name, lang)
            if template["category"] != "authentication":
                assert not body.startswith("{{") and not body.endswith("}}")
    assert submit_whatsapp_templates.main(["--only", "update_ad_change", "--lang", "mr"]) == 0
    assert '"category": "MARKETING"' in capsys.readouterr().out
    assert submit_whatsapp_templates.main(["--send"]) == 2
    monkeypatch.setenv("WHATSAPP_ACCESS_TOKEN", "t")
    monkeypatch.setenv("WHATSAPP_BUSINESS_ACCOUNT_ID", "9")
    config.get_settings.cache_clear()
    sent = []
    assert submit_whatsapp_templates.main(["--send", "--only", "sign_in_code"],
                                          call=lambda *a: sent.append(a) or {"status": "PENDING"}) == 0  # fmt: skip
    assert len(sent) == 3


@pytest.mark.parametrize("text", ["please stop", "कृपया थांबवा", "अब रोको।", "please stop these messages"])
def test_a_short_message_holding_a_stop_word_is_stop(client, text):
    person()
    inbound(client, text)
    with db.session() as s:
        assert not contract.has_consent(s, "u1", "whatsapp_updates")


def test_a_short_question_about_stopping_is_not_stop(client, monkeypatch):
    person()
    monkeypatch.setattr(subscription, "quota_of", lambda s, uid: 6)
    inbound(client, "will this stop?")
    with db.session() as s:
        assert contract.has_consent(s, "u1", "whatsapp_updates")


def waiting_question(client, monkeypatch) -> list[str]:
    person()
    asked: list[str] = []
    monkeypatch.setattr(contract, "ask_question",
                        lambda s, uid, text, *, key, channel, profile_id=None: asked.append(text) or "Answer")
    monkeypatch.setattr(subscription, "quota_of", lambda s, uid: 6)
    inbound(client, "When will my marriage happen?")
    return asked


@pytest.mark.parametrize("yes", ["yes please", "Yes, please!", "जी हाँ", "जी हां", "ji haan", "haan", "sure", "ok yes",
                                 "हो जी", "हाँ जी", "होय कृपया"])  # fmt: skip
def test_a_polite_yes_confirms(client, monkeypatch, yes):
    asked = waiting_question(client, monkeypatch)
    inbound(client, yes, mid="wamid.yes")
    assert asked == ["When will my marriage happen?"]


@pytest.mark.parametrize("short", ["thank you", "ok", "👍", "धन्यवाद", "ठीक है ना", "हाँ बिल्कुल पूछिए", "my job too"])
def test_a_short_reply_asks_for_the_yes_again_and_keeps_the_question(client, monkeypatch, short):
    asked = waiting_question(client, monkeypatch)
    inbound(client, short, mid="wamid.short")
    assert not asked and len(whatsapp.FAKE.posted) == 2 and "YES" in whatsapp.FAKE.posted[1]["text"]["body"]
    inbound(client, "जी हाँ", mid="wamid.yes")
    assert asked == ["When will my marriage happen?"]


@pytest.mark.parametrize("other", ["नौकरी कब", "do it", "will do", "thank you for your reply", "can ask", "is ok",
                                   "हो का", "tell me about my work this year"])  # fmt: skip
def test_a_waiting_question_is_never_replaced(client, monkeypatch, other):
    asked = waiting_question(client, monkeypatch)
    inbound(client, other, mid="wamid.other")
    assert "When will my marriage happen?" in whatsapp.FAKE.posted[-1]["text"]["body"]
    inbound(client, "yes", mid="wamid.yes")
    assert asked == ["When will my marriage happen?"]


def test_after_a_no_another_question_can_be_asked(client, monkeypatch):
    asked = waiting_question(client, monkeypatch)
    inbound(client, "no", mid="wamid.no")
    inbound(client, "When will work settle?", mid="wamid.new")
    inbound(client, "yes", mid="wamid.yes")
    assert asked == ["When will work settle?"]


def test_a_no_drops_the_waiting_question(client, monkeypatch):
    person()
    monkeypatch.setattr(subscription, "quota_of", lambda s, uid: 6)
    inbound(client, "When will work settle?")
    inbound(client, "no thanks", mid="wamid.no")
    inbound(client, "yes", mid="wamid.yes")
    assert len(whatsapp.FAKE.posted) == 1
