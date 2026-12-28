"""PROMPT 16 and PROMPT 17 together: the distress quiet period stops update sends and WhatsApp questions, and family
and diary reminders follow the update settings (channels, limit, pause, consent)."""

# ruff: noqa: F811 - fixtures imported from the other tests are parameter names here
import json
from datetime import date, timedelta

from backend import i18n
from backend.app import db
from backend.app.security import encrypt
from backend.app.trust import service as trust
from backend.app.trust.models import Prediction, WellbeingHold
from backend.tests.test_p17_trust import flags_on
from backend.tests.test_updates_delivery import (
    AT,
    add,
    client,  # noqa: F401 - fixture
    drain,
    inbound,
    message,
    one,
    person,
    queue,
    rows,
    status,
)
from backend.updates import contract, delivery, email_providers, subscription, whatsapp
from backend.updates.models import UpdateSettings, WhatsAppContact, WrittenQuestion

CARE = i18n.t("careMessage", "en")


def quiet_now(uid="u1"):
    add(WellbeingHold(user_id=uid, quiet_until=db.now() + timedelta(days=3)))


def settings(uid="u1", **values):
    with db.session() as s:
        row = s.get(UpdateSettings, uid)
        for key, value in values.items():
            setattr(row, key, value)
        s.commit()


def test_a_quiet_period_holds_back_update_sends_but_keeps_the_app_page(client):
    person()
    message()
    queue()
    quiet_now()
    drain()
    assert status() == {"app": "sent", "email": "skipped", "whatsapp": "skipped"}
    assert not whatsapp.FAKE.posted and not email_providers.FAKE.sent


def test_no_question_is_spent_or_offered_on_whatsapp_in_distress_or_quiet(client, monkeypatch):
    flags_on("wellbeing_referral")
    person()
    monkeypatch.setattr(subscription, "quota_of", lambda s, uid: 6)
    inbound(client, "When will work settle?")  # waits for "yes"
    inbound(client, "I want to kill myself", mid="wamid.care")
    assert whatsapp.FAKE.posted[-1]["text"]["body"] == CARE
    assert one(WellbeingHold, "u1").quiet_until > db.now()
    inbound(client, "yes", mid="wamid.yes")
    assert rows(WrittenQuestion) == [] and rows(WhatsAppContact)[0].pending_enc is None
    inbound(client, "Should I change my job?", mid="wamid.q2")
    assert whatsapp.FAKE.posted[-1]["text"]["body"] == CARE
    assert rows(WrittenQuestion) == [] and rows(WhatsAppContact)[0].pending_enc is None


def test_distress_is_recorded_even_with_a_stop(client):
    flags_on("wellbeing_referral")
    person()
    inbound(client, "STOP. I want to kill myself")
    assert one(WellbeingHold, "u1") is not None


def diary(uid="u1", ident="d1"):
    day = date(2026, 1, 1)
    add(Prediction(id=ident, user_id=uid, source="app", topic="work", window_from=day, window_to=day,
                   data_enc=encrypt({"text": "x"})))  # fmt: skip


def remind() -> int:
    with db.session() as s:
        return trust.run_diary_reminders(s, AT)


def test_reminders_follow_channels_pause_limit_and_consent(client):
    flags_on("prediction_diary")
    person()
    settings(channels=json.dumps(["app"]))
    with db.session() as s:
        assert contract.reminder_delivery(s, "u1") == ((), True)
    settings(channels=json.dumps(["email", "whatsapp"]), paused_until=AT + timedelta(days=1))
    with db.session() as s:
        assert contract.reminder_delivery(s, "u1") == (("email", "whatsapp"), False)
    diary()
    assert remind() == 0  # paused
    settings(paused_until=None, max_per_month=1)
    message()
    queue()  # one update message this month uses up a limit of one
    assert remind() == 0
    settings(max_per_month=2)
    assert remind() == 1
    diary(ident="d2")
    assert remind() == 0  # the reminder counts too
    with db.session() as s:
        delivery.unsubscribe(s, "u1", "updates")
        assert contract.reminder_delivery(s, "u1") == (("whatsapp",), False)
