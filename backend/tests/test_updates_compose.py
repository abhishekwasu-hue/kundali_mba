"""Change order 16, S2 and S8: composition, merge and cap, privacy, review gate, birthday PDF. Fictional births."""

from datetime import date, datetime, timedelta

import pytest
from sqlalchemy import select

from backend.app import config, db
from backend.app.money.models import Entitlement
from backend.app.security import decrypt, encrypt
from backend.tools import simulate_updates as sim
from backend.updates import compose, contract, events, messages, whatsapp
from backend.updates.models import UpdateMessage, UpdateState, UpdateTemplate
from backend.updates.planner import Slot, month_end, plan_month
from engine import BirthInput, compute_chart

AT = datetime(2027, 1, 1, 3, 0)


def birth(day="1996-11-02", clock="07:45", accuracy="exact"):
    return {"birth_date": day, "birth_time": clock, "latitude": 18.52, "longitude": 73.85, "time_accuracy": accuracy}


def chart(*a, **k):
    return compute_chart(BirthInput(**birth(*a, **k)))


def event(kind="pd_change", day=date(2027, 3, 10), importance=1.0, planet="jupiter", **kw):
    return contract.Event(kind=kind, date=day, planet=planet, importance=importance, **kw)


# -- merge and cap ----------------------------------------------------------------------------------------------


def test_close_events_merge_and_the_cap_keeps_the_most_important():
    since = date(2027, 3, 1)
    found = [event("station", date(2027, 3, d), importance=i, planet=p)
             for d, i, p in ((6, 1.0, "saturn"), (10, 3.0, "jupiter"), (20, 2.0, "saturn"),
                             (28, 9.0, "jupiter"))]  # fmt: skip
    slots = plan_month(found, since, 4)
    assert [s.send_on.day for s in slots] == [1, 17, 25]  # 3 and 7 March join the digest
    assert slots[0].digest and slots[0].kind == "monthly_digest" and [e.date.day for e in slots[0].events] == [10, 6]
    assert all(b.send_on - a.send_on >= timedelta(days=7) for a, b in zip(slots, slots[1:], strict=False))
    two = plan_month(found, since, 2)
    assert [s.send_on.day for s in two] == [1, 25]  # the digest, then the most important
    assert plan_month(found, since, 0) == []
    assert not any(s.digest for s in plan_month(found, date(2027, 3, 5), 4))  # joined after the 1st
    with_birthday = plan_month([*found, event("birthday", date(2027, 3, 22), planet="")], since, 1)
    assert [s.kind for s in with_birthday] == ["birthday"]


def test_a_year_of_plans_never_exceeds_the_cap():
    c = chart()
    month = date(2027, 1, 1)
    for _ in range(12):
        for cap in (1, 4):
            slots = plan_month(events.detect(c, month, 400), month, cap)
            assert 1 <= len(slots) <= cap
        month = month_end(month) + timedelta(days=1)


# -- the text ----------------------------------------------------------------------------------------------------


def every_kind(c):
    found = events.detect(c, date(2026, 12, 22), 900, mercury=True)
    out = {}
    for e in found:
        out.setdefault((e.kind, e.level, e.edge, e.motion), e)
    return found, list(out.values())


@pytest.mark.parametrize("day", ["1996-11-02", "1974-05-18", "1989-03-23", "1981-07-15"])
def test_every_kind_in_three_languages_passes_the_checks(day):
    c = chart(day)
    found, sample = every_kind(c)
    for lang in contract.LANGS:
        writer = messages.Writer(c, lang, "Sample", seed="s")
        slots = [Slot(e.date, [e]) for e in sample] + [Slot(date(2027, 3, 1), found[:2], digest=True),
                                                       Slot(date(2027, 3, 1), [], digest=True)]  # fmt: skip
        for slot in slots:
            m = writer.message(slot, found, "abc")
            assert messages.validate(m) == [], (lang, slot.kind)
            assert len(m.short) <= 600 and m.short.endswith(messages.disclaimer(lang))
            assert "/updates/abc" in m.short and m.link_path == "/updates/abc"
            assert m.blocks[-1].part == "disclaimer" and not m.blocks[-1].private
            assert all(b.source for b in m.blocks if b.part in messages.INTERPRETIVE)
            assert all("{" not in t for t in (m.short, m.title, *(b.text for b in m.blocks)))
            assert m.templates and set(m.templates) <= {t["id"] for t in compose.templates()}
            told = next((e for e in slot.events if e.kind != "birthday"), None)
            if told is None:  # a digest or a birthday with no change in it goes by email and in the app
                assert not m.whatsapp_template and not m.whatsapp_vars
            else:  # a change merged into a digest or a birthday message still reaches WhatsApp
                assert m.whatsapp_template == f"update_{told.kind}"
                assert set(m.whatsapp_vars) == {"name", "dates", "lord", "meaning", "link"}
                assert all(m.whatsapp_vars.values())
            assert m.pdf == (slot.kind == "birthday")


def test_health_and_partnership_stay_on_the_app_page():
    c = chart()
    found, sample = every_kind(c)
    hidden = [e.model_copy(update={"topics": ["health_routine"], "house_from_lagna": 7}) for e in sample]
    for lang in contract.LANGS:
        writer = messages.Writer(c, lang)
        for e in hidden:
            m = writer.message(Slot(e.date, [e]), found, "abc")
            for text in (m.title, m.short.replace(messages.disclaimer(lang), ""), m.whatsapp_vars.get("meaning", "")):
                assert not messages.is_private(text, lang), text
            assert all(b.private for b in m.blocks if "health_routine" in b.topics)
    assert messages.is_private("Care for your health and your partner.", "en")


def test_uncertain_time_says_so_and_uses_the_moon():
    c = chart(accuracy="approximate_15min")
    found = events.detect(c, date(2027, 1, 1), 400)
    m = messages.Writer(c, "en").message(Slot(found[0].date, [found[0]]), found, "abc")
    note = messages.say("shared.moon_note", "en")
    assert note in m.short and any(b.text == note for b in m.blocks)


def test_validator_reports_what_is_wrong():
    c = chart()
    found, sample = every_kind(c)
    m = messages.Writer(c, "en").message(Slot(sample[0].date, [sample[0]]), found, "abc")
    bad = m.model_copy(update={"short": "Bad", "title": "Your health", "blocks": [
        contract.Block(part="meaning", text="Buy a gemstone, success is guaranteed for you now.")]})  # fmt: skip
    problems = " ".join(messages.validate(bad))
    for wanted in ("no source", "guarantee", "no disclaimer", "title: private", "short: short"):
        assert wanted in problems


def test_templates_and_their_review_pack():
    rows = compose.templates()
    composed = [t for t in rows if not t["id"].startswith("wa:")]
    assert {(t["id"], t["lang"]) for t in composed} == {
        (f"update_{k}", x) for k in contract.MESSAGE_KINDS for x in contract.LANGS}  # fmt: skip
    # the WhatsApp templates of the config file are reviewed on the same screen
    assert [t for t in rows if t["id"].startswith("wa:")] == whatsapp.review_rows()
    for t in rows:
        assert t["hash"] == contract.text_hash(t["body"])
    for t in composed:
        assert messages.disclaimer(t["lang"]) in t["body"]
    for lang in contract.LANGS:  # regenerate with backend/tools/simulate_updates.py
        assert (sim.PACK / f"templates_{lang}.md").read_text(encoding="utf-8") == sim.template_pack(lang)


def test_the_simulation_of_one_profile():
    out = sim.simulate((0, sim.births(1)[0]))
    assert len(out["counts"]) == 12 and max(out["counts"]) <= 4 and out["problems"] == []
    assert 0 < out["pd"] <= out["pd_all"] or out["pd_all"] == 0


def test_birthday_pdf():
    c = chart()
    found = events.detect(c, date(2027, 1, 1), 400)
    birthday = next(e for e in found if e.kind == "birthday")
    m = messages.Writer(c, "mr").message(Slot(birthday.date, [birthday]), found, "abc")
    assert sum(b.part == "outline" for b in m.blocks) == 12
    assert "<script" not in compose.html_of(m.model_copy(update={"title": "<script>"}))
    assert compose.pdf_of(m).startswith(b"%PDF")


# -- the worker and the review gate ------------------------------------------------------------------------------


@pytest.fixture
def session(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path}/u.db")
    monkeypatch.setenv("APP_URL", "https://app.example")
    config.get_settings.cache_clear()
    db.init_engine()
    with db.session() as s:
        db.Base.metadata.create_all(s.get_bind())
        yield s
    config.get_settings.cache_clear()


@pytest.fixture
def world(session, monkeypatch):
    sent: list[str] = []
    monkeypatch.setattr(compose, "enabled", lambda _db, key: True)
    monkeypatch.setattr(contract, "enqueue", lambda _db, mid, at=None: sent.append(mid) or ["app"])
    user = db.User(id="u1", lang="en")
    session.add(user)
    session.add(db.Profile(id="p1", user_id="u1", data_enc=encrypt({"name": "Sample", "birth": birth()})))
    session.add(db.Profile(id="p2", user_id="u1", relation="other", data_enc=encrypt({"name": "x", "birth": birth()})))
    session.add(db.Consent(user_id="u1", purpose="storage", version="1"))
    session.add(
        Entitlement(id="e1", user_id="u1", subscription_id="s1", key="updates", expires_at=AT + timedelta(days=400))
    )
    session.commit()
    return session, sent


def drain(session, at):
    for _ in range(50):
        if not compose.run_one(session, at):
            return
    raise AssertionError("the planner does not come to an end")


def stored(session):
    return list(session.scalars(select(UpdateMessage).order_by(UpdateMessage.send_on)))


def test_nothing_while_the_module_is_off(session):
    assert compose.run_one(session, AT) is False


def test_messages_are_held_until_the_owner_approves(world):
    session, sent = world
    drain(session, AT)
    rows = stored(session)
    assert rows and {r.profile_id for r in rows} == {"p1"} and {r.status for r in rows} == {"held"} and not sent
    message = contract.Message.model_validate(decrypt(rows[0].data_enc))
    assert message.dedup_key == rows[0].dedup_key and message.link_path == f"/updates/{rows[0].id}"
    assert f"https://app.example/#/updates/{rows[0].id}" in message.short
    pending = session.scalars(select(UpdateTemplate)).all()
    assert len(pending) == len(compose.templates()) and {t.status for t in pending} == {"review_pending"}
    for name in message.templates:
        assert contract.review_template(session, name, "en", "approved", "staff1")
    session.commit()
    drain(session, AT + timedelta(hours=1))
    session.expire_all()
    assert rows[0].status == "queued" and sent == [rows[0].id]
    drain(session, AT + timedelta(days=1))  # planned again the next day: nothing twice
    assert len(stored(session)) == len(rows) and sent == [rows[0].id]


def test_a_year_of_the_worker_keeps_the_cap_and_sends_once(world, monkeypatch):
    session, sent = world
    # detection costs seconds and its input changes with the month only, so a year of daily runs computes it once each
    found, real = {}, compose.alerts.upcoming

    def upcoming(c, start, days, **kw):
        if start not in found:
            found[start] = real(c, start, days, **kw)
        return found[start]

    monkeypatch.setattr(compose.alerts, "upcoming", upcoming)
    compose.register(session)
    for row in session.scalars(select(UpdateTemplate)):
        row.status = "approved"
    session.commit()
    for day in range(365):
        drain(session, AT + timedelta(days=day))
    rows = stored(session)
    months = [f"{r.send_on:%Y-%m}" for r in rows]
    assert len(months) >= 12 and max(months.count(m) for m in months) <= 4
    assert len(sent) == len(set(sent)) == len(rows)
    for a, b in zip(rows, rows[1:], strict=False):
        if a.send_on.month == b.send_on.month:
            assert b.send_on - a.send_on >= timedelta(days=7)
    keys = [(e["kind"], e["date"], e["planet"], e["kind"] == "ad_change" and r.send_on) for r in rows
            for e in decrypt(r.data_enc)["events"]]  # fmt: skip
    assert len(keys) == len(set(keys))


@pytest.mark.parametrize("why", ["paused", "consent", "deletion", "unplanned"])
def test_nothing_is_composed_without_leave(world, monkeypatch, why):
    session, _ = world
    if why == "paused":
        monkeypatch.setattr(contract, "preferences",
                            lambda *_: contract.Preferences(lang="en",
                                                          paused_until=AT + timedelta(days=9)))  # fmt: skip
    elif why == "consent":
        session.scalar(select(db.Consent)).withdrawn_at = AT
    elif why == "deletion":
        session.get(db.User, "u1").delete_after = AT
    else:
        session.scalar(select(Entitlement)).revoked_at = AT
    session.commit()
    drain(session, AT)
    assert stored(session) == []


def test_old_held_messages_are_dropped_and_a_bad_profile_does_not_stop_others(world):
    session, sent = world
    session.add(db.Profile(id="p0", user_id="u2", data_enc="broken"))
    session.add(db.User(id="u2"))
    session.add(db.Consent(user_id="u2", purpose="storage", version="1"))
    session.add(
        Entitlement(id="e2", user_id="u2", subscription_id="s2", key="updates", expires_at=AT + timedelta(days=400))
    )
    session.commit()
    drain(session, AT)
    assert stored(session) and session.get(UpdateState, "p0")
    drain(session, AT + timedelta(days=40))
    session.expire_all()
    assert stored(session)[0].status == "skipped" and not sent
