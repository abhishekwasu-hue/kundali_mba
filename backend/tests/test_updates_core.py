"""Change order 16, step 0 and S1: events, lead times, importance, and the shared contract's gates."""

from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from backend.app import alerts, config, db
from backend.app.main import create_app
from backend.app.money import billing
from backend.app.money.models import Entitlement
from backend.updates import contract, events
from backend.updates.models import ChannelState, ProfileMember, UpdateMessage, UpdateSettings
from engine import BirthInput, compute_chart

TODAY = date(2026, 12, 22)


def chart(day="1989-03-23", clock="07:45", accuracy="exact"):
    return compute_chart(BirthInput(birth_date=day, birth_time=clock, latitude=18.5204, longitude=73.8567,
                                    time_accuracy=accuracy))  # fmt: skip


def test_every_event_kind_on_fixture_charts():
    found = []
    for c in (chart("1996-11-02"), chart("1974-05-18", "08:05")):
        assert not events.moon_based(c)
        found += alerts.upcoming(c, TODAY, 500, detailed=True, mercury=True)
    kinds = {e.kind for e in found}
    assert {"ad_change", "pd_change", "slow_ingress", "natal_hit", "station", "birthday"} <= kinds
    assert all(TODAY <= e.date <= TODAY + timedelta(days=500) for e in found)
    assert all(e.house_from_moon and e.house_from_lagna for e in found if e.kind != "birthday")
    assert {e.motion for e in found if e.planet == "mercury" and e.kind == "station"} == {"retrograde", "direct"}
    assert len({e.key for e in events.detect(chart(), TODAY, 500)}) == len(events.detect(chart(), TODAY, 500))


def test_saturn_phases_start_and_end():
    edges = set()
    for day in ("1989-03-23", "1974-05-18", "1996-11-02", "1981-07-15", "1990-01-01"):
        for year in (2025, 2027):
            found = events.detect(chart(day), date(year, 1, 1), 540)
            edges |= {(e.kind, e.edge) for e in found if e.kind in ("sade_sati_phase", "ashtama_shani")}
    assert {("sade_sati_phase", "start"), ("sade_sati_phase", "end"), ("ashtama_shani", "start")} <= edges


def test_mercury_only_when_chosen_and_stations_of_the_others():
    found = events.detect(chart(), TODAY, 500)
    assert {e.planet for e in found if e.kind == "station"} <= {"jupiter", "saturn"}


def test_uncertain_time_uses_the_moon():
    assert events.moon_based(chart())  # this lagna is at a sign boundary
    found = events.detect(chart(accuracy="approximate_15min"), TODAY, 400)
    assert found and all(e.moon_based and e.house_from_lagna is None for e in found)
    assert not [e for e in found if e.point == "lagna"]
    unknown = events.detect(chart(accuracy="unknown"), TODAY, 400)
    assert not [e for e in unknown if e.kind in ("ad_change", "pd_change")]
    assert [e for e in unknown if e.kind == "birthday"]


def test_pd_changes_are_filtered_by_significance(monkeypatch):
    c = chart()
    normal = [e for e in events.detect(c, TODAY, 700) if e.kind == "pd_change"]
    assert normal and all(e.significance >= contract.config()["importance"]["pd_threshold"] for e in normal)
    raised = contract.config() | {"importance": contract.config()["importance"] | {"pd_threshold": 1.0}}
    monkeypatch.setattr(events, "config", lambda: raised)
    assert len([e for e in events.detect(c, TODAY, 700) if e.kind == "pd_change"]) < len(normal)


def test_chosen_topic_raises_significance():
    c = chart()
    plain = {e.key: e.significance for e in events.detect(c, TODAY, 400)}
    chosen = events.detect(c, TODAY, 400, ("career", "money", "family"))
    assert any(e.significance > plain.get(e.key, 9) for e in chosen)


def test_lead_times():
    made = contract.Event(kind="ad_change", date=date(2027, 3, 31))
    assert events.send_dates(made) == [date(2027, 3, 1), date(2027, 3, 31)]
    for kind, days in (("pd_change", 7), ("slow_ingress", 15), ("sade_sati_phase", 30), ("station", 3),
                       ("ashtama_shani", 30), ("birthday", 7)):  # fmt: skip
        assert events.send_dates(made.model_copy(update={"kind": kind})) == [made.date - timedelta(days=days)]


def test_birthday_is_near_the_birth_date():
    days = [d for d, _ in events.birthdays(chart(), TODAY, TODAY + timedelta(days=365))]
    assert len(days) == 1 and days[0].month == 3 and 21 <= days[0].day <= 25


@pytest.fixture
def session(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path}/u.db")
    monkeypatch.setenv("RUN_WORKER_IN_API", "false")
    config.get_settings.cache_clear()
    db.init_engine()
    with TestClient(create_app()), db.session() as s:
        db.Base.metadata.create_all(s.get_bind())
        yield s
    config.get_settings.cache_clear()


def person(s):
    s.add(db.User(id="u", email_enc="x", phone_enc="x", lang="hi"))
    s.add(db.Profile(id="me", user_id="u", data_enc="x", relation="self"))
    s.add(db.Profile(id="kid", user_id="u", data_enc="x", relation="child"))
    s.commit()


def grant(s, *keys):
    for key in keys:
        s.add(Entitlement(id=key, user_id="u", key=key, subscription_id="s",
                          expires_at=db.now() + timedelta(days=30)))  # fmt: skip
    s.commit()


def test_template_review_gate(session):
    contract.register_template(session, "t", "mr", "one")
    hashes = {"t": contract.text_hash("one")}
    assert not contract.approved(session, ["t"], "mr", hashes)
    assert contract.review_template(session, "t", "mr", "approved", "staff")
    assert contract.approved(session, ["t"], "mr", hashes) and not contract.approved(session, ["t"], "en", hashes)
    contract.register_template(session, "t", "mr", "two")  # a changed text waits again
    assert not contract.approved(session, ["t"], "mr", {"t": contract.text_hash("two")})
    assert not contract.approved(session, [], "mr", {})


def test_channels_need_plan_consent_flag_and_choice(session, monkeypatch):
    person(session)
    assert contract.allowed_channels(session, "u") == []
    grant(session, "updates")
    session.add(db.Consent(user_id="u", purpose="storage", version="1"))
    session.add(UpdateSettings(user_id="u", channels='["app","email","whatsapp"]', max_per_month=9))
    session.commit()
    assert contract.allowed_channels(session, "u") == ["app"]
    assert contract.preferences(session, "u").max_per_month == 4
    for flag in ("email_notices", "whatsapp"):
        session.add(db.FeatureFlag(name=flag, enabled=True))
    for purpose in ("email_updates", "whatsapp_updates"):
        session.add(db.Consent(user_id="u", purpose=purpose, version="1"))
    session.commit()
    assert contract.allowed_channels(session, "u") == ["app", "email"]  # WhatsApp is not in this plan
    grant(session, "updates_whatsapp")
    assert contract.allowed_channels(session, "u") == ["app", "email", "whatsapp"]
    session.add(ChannelState(channel="email", killed=True))
    session.commit()
    assert contract.allowed_channels(session, "u") == ["app", "whatsapp"]
    session.get(UpdateSettings, "u").paused_until = db.now() + timedelta(days=1)
    session.commit()
    assert contract.allowed_channels(session, "u") == []


def test_family_members_need_their_own_consent(session):
    person(session)
    grant(session, "updates")
    assert contract.eligible_profiles(session, "u") == ["me"]
    grant(session, "family")
    session.add(ProfileMember(profile_id="kid", user_id="u", is_minor=True, status="active", consented_at=db.now()))
    session.commit()
    assert contract.eligible_profiles(session, "u") == ["me"]  # a minor needs the parent's consent
    session.get(ProfileMember, "kid").parent_consent_at = db.now()
    session.commit()
    assert contract.eligible_profiles(session, "u") == ["me", "kid"]


def test_plans_and_message_identity(session):
    plans = billing.plans(session)
    assert [plans[p]["price_paise"] for p in ("seva_yearly", "seva_monthly", "seva_plus_yearly", "seva_plus_monthly",
                                              "family_yearly", "family_monthly")] == [
        49900, 4900, 99900, 9900, 179900, 17900]  # fmt: skip
    assert not any(plans[p]["gateway_plan_id"] for p in plans)
    assert UpdateMessage.__tablename__ in db.Base.metadata.tables
    event = contract.Event(kind="birthday", date=TODAY)
    message = contract.Message(kind="birthday", lang="en", send_on=TODAY, events=[event], templates=["a"],
                               title="t", short="s", blocks=[], whatsapp_template="w")  # fmt: skip
    assert message.dedup_key == message.model_copy().dedup_key and len(message.dedup_key) == 64


def test_an_approximate_time_gives_no_pratyantar_dates():
    """B805: a quarter of an hour moves these dates by weeks."""
    found = events.detect(chart(accuracy="approximate_15min"), TODAY, 700)
    assert not [e for e in found if e.kind == "pd_change"] and [e for e in found if e.kind == "ad_change"]
