"""Change order 16, S2 and S8: composition, merge and cap, privacy, review gate, birthday PDF. Fictional births."""

import re
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest
import yaml
from sqlalchemy import select

from backend import i18n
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
                assert set(m.whatsapp_vars) == {"name", "dates", "lord", "meaning", "action", "note", "link"}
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


# -- second review of PR 34 -------------------------------------------------------------------------------------


def test_no_message_is_planned_in_the_last_days_of_a_month():
    found = [event("station", date(2027, 3, 31), planet="saturn"), event("station", date(2027, 4, 1))]
    march = plan_month(found, date(2027, 3, 1), 4)
    april = plan_month(found, date(2027, 4, 1), 4)
    assert march[-1].send_on <= date(2027, 3, 25)
    assert april[0].send_on - march[-1].send_on >= timedelta(days=7)


def test_an_event_on_the_31st_keeps_both_its_notices(world, monkeypatch):
    session, _ = world
    ad = event("ad_change", date(2027, 3, 31), level="antardasha", maha="venus", antar="jupiter")
    monkeypatch.setattr(compose.alerts, "upcoming", lambda *a, **k: [ad])
    for day in range(90):
        drain(session, AT + timedelta(days=day))
    told = [r for r in stored(session) if decrypt(r.data_enc)["events"]]
    assert len(told) == 2  # thirty days before and on the day
    used = decrypt(session.get(UpdateState, "p1").data_enc)["used"]
    assert {k.rsplit("@", 1)[1] for k in used if k.startswith("ad_change|")} == {"2027-03-01", "2027-03-31"}
    assert all(b.send_on - a.send_on >= timedelta(days=7) for a, b in zip(told, told[1:], strict=False))


def test_whatsapp_carries_disclaimer_action_note_and_the_whole_span():
    c = chart()
    for name, t in whatsapp.templates().items():
        if t["category"] != "authentication":
            for lang in contract.LANGS:
                assert t["body"][lang].endswith(messages.say("shared.disclaimer", lang)), (name, lang)
    e = event(end=date(2027, 4, 20), level="pratyantar", antar="venus")
    for lang in contract.LANGS:
        m = messages.Writer(c, lang, "Sample").message(Slot(e.date, [e]), [e], "abc")
        v = m.whatsapp_vars
        assert messages._day(e.date, lang) in v["dates"] and messages._day(e.end, lang) in v["dates"]
        assert v["action"] and v["note"] == messages.say("shared.lagna_note", lang)
        # what is said names the planet of this period
        assert i18n.planet(e.planet, lang) in v["meaning"]
    loose = messages.Writer(chart(accuracy="approximate_15min"), "en").message(Slot(e.date, [e]), [e], "abc")
    assert loose.whatsapp_vars["note"] == messages.say("shared.moon_note", "en")


def test_only_what_a_source_says_is_put_to_its_name():
    c = chart()
    found, sample = every_kind(c)
    writer = messages.Writer(c, "en", seed="s")
    ours = messages.say("shared.ours", "en")
    for e in sample:
        if e.kind == "birthday":
            continue
        for b in writer.event_blocks(e):
            if b.part == "action":
                assert b.source == ours, b
            if "Phaladeepika" in b.source:  # the one thing it is cited for: the place counted from the Moon
                assert b.text.startswith("Counted from your Moon sign"), b
            if "BPHS ch. 11" in b.source:  # what the houses speak for
                assert "house" in b.text, b


def test_text_is_built_from_the_chart_without_appended_lines():
    assert not [k for k in contract._texts("compose") if k.startswith(("shared.tie_", "shared.area_"))]
    c = chart()
    writer = messages.Writer(c, "en")
    said = " ".join(b.text for b in writer.facts("jupiter"))
    assert all(f"house {h}" in said for h in writer.frame.occupied("jupiter")[:1])


def test_a_family_message_names_whose_chart_it_is():
    c = chart()
    e = event(level="pratyantar", antar="venus")
    for lang in contract.LANGS:
        m = messages.Writer(c, lang, "Anil", person="Anil").message(Slot(e.date, [e]), [e], "abc")
        assert m.title.startswith("Anil: ") and m.person == "Anil" and "Anil" in m.short
        assert m.blocks[0].text == messages.say("shared.whose", lang, name="Anil")
        assert messages.validate(m) == []


def test_the_worker_names_the_person_for_another_profile(world):
    session, _ = world
    session.get(db.Profile, "p2").relation = "other"
    session.get(db.Profile, "p1").relation = "other"
    session.commit()
    drain(session, AT)
    assert all(contract.Message.model_validate(decrypt(r.data_enc)).title.startswith("Sample: ")
               for r in stored(session))  # fmt: skip


def test_the_disclaimer_says_no_guarantee_and_no_line_alarms():
    for lang, word in (("en", "guarantee"), ("mr", "हमी"), ("hi", "गारंटी")):
        assert word in messages.disclaimer(lang)
    root = Path(__file__).resolve().parents[2]
    for path in (root / "content").rglob("*.yaml"):
        text = path.read_text(encoding="utf-8").lower()
        assert "do not panic" not in text and "money loss may" not in text, path


# -- private subjects in library text (S2.3) -------------------------------------------------------------------------

# words that must never pass, listed here on their own so that the list in messages.py cannot lose one unseen
MUST_HIDE = {"en": r"\b(child|children|bile|fatigue|stress|tension|worry|spouse|fever)\b",
             "mr": "मुलांची|पित्त|थकवा|ताण|तणाव|आजार", "hi": "बच्चे|पित्त|थकान|तनाव|बीमारी"}  # fmt: skip


def library():
    root = Path(__file__).resolve().parents[2] / "content"
    for name in ("antardasha", "pratyantar"):
        for r in yaml.safe_load((root / "rules_classical" / f"{name}.yaml").read_text(encoding="utf-8")):
            yield r["id"], r["text"]
            yield r["id"], r.get("action") or {}
    for r in yaml.safe_load((root / "guidance" / "transit.yaml").read_text(encoding="utf-8")):
        for field in ("alt", "actions"):
            table = r.get(field) or {}
            for n in range(len(table.get("en", []))):
                yield r["key"], {lang: rows[n] for lang, rows in table.items() if n < len(rows)}
    for path in (root / "karma" / "guidance").glob("*.yaml"):
        for r in yaml.safe_load(path.read_text(encoding="utf-8")):
            if isinstance(r, dict):
                for t in [*r.get("actions", []), r.get("improves") or {}]:
                    yield r.get("id"), t


def test_no_library_sentence_about_health_or_children_is_public():
    import re

    seen = 0
    for where, texts in library():
        if any(re.search(MUST_HIDE[lang], texts.get(lang, ""), re.I) for lang in MUST_HIDE):
            seen += 1
            assert messages.any_private(texts), (where, texts)
    assert seen > 50


def test_the_reported_sentence_stays_off_whatsapp():
    c = chart()
    root = Path(__file__).resolve().parents[2] / "content" / "rules_classical" / "pratyantar.yaml"
    record = next(r for r in yaml.safe_load(root.read_text(encoding="utf-8")) if r["id"] == "pd.saturn.mars")
    for lang in contract.LANGS:
        writer = messages.Writer(c, lang, seed="s")
        blocks = writer._record(record, [], "mars")
        assert blocks and all(b.private for b in blocks), lang


# -- what can reach WhatsApp and push (S2.3) --------------------------------------------------------------------------

PLANETS = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu")
# stricter than the list of messages.py: no family, mind or birth word either in the closed set
NEVER = {"en": r"health|mind|mood|energy|birth of|child|family|mother|father|partner|spouse|marri|relationship|friend",
         "mr": "आरोग्य|मन|ऊर्जा|मुल|कुटुंब|घर|आई|वडील|जोडीदार|विवाह|नाते|नाती|मित्र",
         "hi": "स्वास्थ्य|मन |ऊर्जा|बच्च|परिवार|घर|माँ|पिता|जीवनसाथी|विवाह|रिश्त|मित्र"}  # fmt: skip


def closed_set(lang: str, days: list[date]) -> tuple[set[str], set[str]]:
    """Every meaning and every action the short form can hold."""
    say = messages.say
    themes = [say(f"short.theme_{h}", lang) for h in range(1, 13)]
    natal = say("shared.reading_after", lang, source=messages.cite(messages.NATAL_SOURCE, lang))
    gochara = say("shared.reading_after", lang, source=messages.cite(messages.GOCHARA_SOURCE, lang))
    meanings = {f"{say(key, lang, planet=i18n.planet(p, lang), theme=t)} ({source})"
                for key, source in (("short.natal", natal), ("short.transit_good", gochara),
                                    ("short.transit_hard", gochara))
                for p in PLANETS for t in themes}  # fmt: skip
    actions = {f"{say('short.action', lang, date=messages._day(d, lang), theme=t)} ({say('shared.ours', lang)})"
               for d in days for t in themes}  # fmt: skip
    return meanings, actions


def test_the_closed_set_names_nothing_private():
    for lang in contract.LANGS:
        lines = [v[lang] for k, v in contract._texts("compose").items() if k.startswith("short.")]
        assert len(lines) == 16
        for line in lines:
            assert not messages.is_private(line, lang) and not re.search(NEVER[lang], line, re.I), line


@pytest.mark.parametrize("day", ["1996-11-02", "1974-05-18", "1989-03-23"])
def test_every_word_of_the_short_form_comes_from_the_closed_set(day):
    c = chart(day)
    found, sample = every_kind(c)
    slots = [Slot(e.date, [e]) for e in sample] + [Slot(date(2027, 3, 1), found[:3], digest=True),
                                                   Slot(date(2027, 3, 1), [], digest=True)]  # fmt: skip
    for lang in contract.LANGS:
        writer = messages.Writer(c, lang, "Sample", seed="s")
        notes = {messages.say("shared.moon_note", lang), messages.say("shared.lagna_note", lang)}
        for slot in slots:
            m = writer.message(slot, found, "abc")
            lead = slot.events[0] if slot.events else None
            # a to-do line is due after the day the message is read, never on it
            due = [messages.finish_by(d, slot.send_on) for d in (slot.send_on, *(e.date for e in slot.events))]
            meanings, actions = closed_set(lang, due)
            if slot.digest:
                change = messages.say("monthly_digest.change", lang, month=i18n.month_year(slot.send_on, lang))
            else:
                change = writer.change(lead)
            rest = m.short
            fixed = [change, *notes, messages.say("shared.link", lang, link=contract.app_link("/updates/abc")),
                     messages.disclaimer(lang),
                     messages.say("shared.more", lang, n=i18n.num(len(slot.events) - 1, lang))]  # fmt: skip
            for part in [*fixed, *sorted(meanings | actions, key=len, reverse=True)]:
                rest = rest.replace(part, "")
            assert not rest.strip(), (lang, slot.kind, rest)
            if v := m.whatsapp_vars:
                meanings, actions = closed_set(lang, due)
                assert v["meaning"] in meanings and v["action"] in actions and v["note"] in notes
                assert v["name"] == "Sample" and v["link"].endswith("/updates/abc")
                assert v["lord"] in {i18n.planet(p, lang) for p in PLANETS}


@pytest.mark.parametrize("lang", contract.LANGS)
def test_no_task_is_due_on_the_day_the_message_goes_out(lang):
    c = chart()
    found, _ = every_kind(c)
    birthday = event("birthday", date(2027, 11, 2), planet="")
    change = event("ad_change", date(2027, 3, 10), maha="saturn", antar="jupiter", end=date(2029, 5, 1))
    writer = messages.Writer(c, lang, "Sample", seed="s")

    def due(slot: Slot) -> tuple[str, str]:
        m = writer.message(slot, found, "abc")
        today = messages._day(slot.send_on, lang)
        lines = [b.text for b in m.blocks if b.part == "action"] + [m.short, m.whatsapp_vars.get("action", "")]
        sentence = messages.say("short.action", lang, date=today, theme="|").split("|")[0]
        first = messages.say("shared.plain_action", lang, date=today, theme="|", other="").split("|")[0]
        now = re.compile(rf"(?<!\d)(?:{re.escape(sentence)}|{re.escape(first)})")  # "31 January" holds "1 January"
        assert not any(now.search(x) for x in lines), lines
        return m.short, messages.say("short.action", lang, date="{}", theme="|").split("|")[0]

    for slot, day in ((Slot(date(2027, 1, 1), [], digest=True), date(2027, 1, 31)),
                      (Slot(date(2027, 10, 26), [birthday]), date(2027, 11, 2)),  # sent a week before
                      (Slot(date(2027, 11, 2), [birthday]), date(2027, 11, 30)),
                      (Slot(date(2027, 3, 10), [change]), date(2027, 3, 31)),  # the reminder of the day itself
                      (Slot(date(2027, 2, 8), [change]), date(2027, 3, 10))):  # fmt: skip
        short, sentence = due(slot)
        assert sentence.replace("{}", messages._day(day, lang)) in short, short
