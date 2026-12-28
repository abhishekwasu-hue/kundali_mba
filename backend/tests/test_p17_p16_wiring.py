"""PROMPT 16 and PROMPT 17 together: the distress quiet period stops update sends and WhatsApp questions, and family
and diary reminders follow the update settings (channels, limit, pause, consent)."""

# ruff: noqa: F811 - fixtures imported from the other tests are parameter names here
import json
from datetime import date, timedelta

import pytest
from sqlalchemy import select

from backend import i18n
from backend.app import db, notify
from backend.app.db import Outbox
from backend.app.family import service as family
from backend.app.family.models import Ancestor, FamilyReminder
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
from backend.updates.models import FreeSample, UpdateSettings, WhatsAppContact, WrittenQuestion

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
    with db.session() as s:
        assert not contract.has_consent(s, "u1", "whatsapp_updates")
    assert (
        len(whatsapp.FAKE.posted) == 2 and whatsapp.FAKE.posted[-1]["text"]["body"] == CARE)


def diary(uid="u1", ident="d1", profile=None):
    day = date(2026, 1, 1)
    add(Prediction(id=ident, user_id=uid, source="app", topic="work", window_from=day, window_to=day,
                   profile_id=profile, data_enc=encrypt({"text": "x"})))  # fmt: skip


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


def used(profile_id: str, cap: int = 1) -> bool:
    settings(max_per_month=cap)
    with db.session() as s:
        return contract.reminders_capped(s, "u1", profile_id, AT)


def test_the_monthly_limit_is_counted_for_each_profile(client):
    person()
    add(db.Profile(id="p2", user_id="u1", relation="spouse", data_enc=encrypt({})))
    message()
    queue()
    assert used("pu1") and not used("p2")
    with db.session() as s:
        s.add(FamilyReminder(user_id="u1", subject_id="p2", kind="family:x:7", on_date=AT.date()))
        s.commit()
        assert contract.reminders_in_month(s, "u1", "p2", AT.date()) == 1  # what the planner adds
        assert contract.reminders_in_month(s, "u1", "pu1", AT.date()) == 0
    assert used("p2") and not used("p2", cap=2)


def test_diary_rows_that_must_wait_do_not_hold_back_others(client, monkeypatch):
    flags_on("prediction_diary")
    monkeypatch.setattr(trust, "DIARY_BATCH", 1)
    person()
    person("u2", phone="+919800000002", address="b@example.com")
    settings(paused_until=AT + timedelta(days=1))
    diary(ident="a1")
    diary("u2", ident="b1")
    assert remind() == 1
    assert one(Prediction, "a1").reminded_at is None and one(Prediction, "b1").reminded_at


def test_transit_alerts_are_not_sent_out_in_a_quiet_period(client):
    person()

    def alert():
        with db.session() as s:
            notify.notify(s, "u1", "alerts", "transitAlert", {"profile_id": "pu1"})
            s.commit()

    alert()
    assert rows(Outbox)  # queued before the quiet period
    quiet_now()
    with db.session() as s:
        while notify.run_one(s):
            pass
    assert not email_providers.FAKE.sent and not rows(Outbox)
    alert()
    assert not rows(Outbox) and len(rows(db.Notification)) == 2  # the inbox keeps them


@pytest.mark.parametrize("change", ["pause", "consent"])
def test_a_held_reminder_is_checked_again(client, change):
    person()
    with db.session() as s:
        notify.notify(s, "u1", "alerts", "predictionDue", {"prediction_id": "x"})
        s.commit()
    assert rows(Outbox)
    if change == "pause":
        settings(paused_until=db.now() + timedelta(days=30))
    else:
        with db.session() as s:
            for row in s.scalars(select(db.Consent).where(db.Consent.purpose == "storage")):
                row.withdrawn_at = db.now()
            s.commit()
    with db.session() as s:
        while notify.run_one(s):
            pass
    assert not email_providers.FAKE.sent and not rows(Outbox)


def test_shraddha_reminders_wait_while_updates_are_paused(client, monkeypatch):
    person()
    row = Ancestor(id="a", user_id="u1", data_enc=encrypt({"city": {}}))
    settings(paused_until=AT + timedelta(days=30))
    with db.session() as s:
        monkeypatch.setattr(family, "occurrences", lambda *a: pytest.fail("looked for days while paused"))
        assert family._shraddha_reminders(s, row, AT) == 0


def test_the_free_month_question_waits_for_the_quiet_period_to_end(client, monkeypatch):
    person()
    add(FreeSample(user_id="u1", id="s1", ends_at=AT + timedelta(days=1)))
    add(WellbeingHold(user_id="u1", quiet_until=AT + timedelta(days=5)))
    asked = []
    monkeypatch.setattr(contract, "service_notice", lambda s, user, code, params: asked.append(code))
    with db.session() as s:
        assert not subscription._sample_end(s, AT)
    assert one(FreeSample, "u1").asked_at is None and not asked
    with db.session() as s:
        assert subscription._sample_end(s, AT + timedelta(days=6))
    assert asked == ["sampleEnded"]
