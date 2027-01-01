"""PROMPT 17 part B: the shraddha answer key, ancestors, family board and baby names."""

# ruff: noqa: F811 - fixtures imported from test_money are parameter names here
from datetime import date, datetime
from pathlib import Path

import pytest
import yaml
from sqlalchemy import select

from backend import i18n
from backend.app import db
from backend.app.family import names, service
from backend.app.family.models import FamilyReminder
from backend.tests.test_money import admin, client, profile, sign_in, uid, user  # noqa: F401 - fixtures
from backend.updates.models import ProfileMember
from engine import namakshar, shraddha
from engine.lunar import MONTHS

API = "/api/v1/family"
KEY = yaml.safe_load((Path(__file__).resolve().parents[2] / "tests/fixtures/shraddha_key.yaml").read_text("utf-8"))
PUNE = {"place_name": "Pune", "latitude": 18.5204, "longitude": 73.8567}
FLAGS = ("family_tithi", "family_board", "baby_names", "purohit_booking")


@pytest.fixture
def family(client, user):
    with db.session() as s:
        for name in FLAGS:
            s.merge(db.FeatureFlag(name=name, enabled=True))
        s.commit()
    client.post("/api/v1/me/consents", json={"purpose": "storage", "version": "1"}, headers=user)
    return user


def test_the_answer_key_has_the_cases_asked_for():
    """The key is a second calculation of ours (tests/fixtures/shraddha_key.py, the same DE440 ephemeris), NOT an
    independent or printed panchang: the owner comparison B1.5 asks for is still open (docs/OPEN_QUESTIONS.md B993)."""
    kinds = [c["kind"] for c in KEY]
    assert len(KEY) >= 30 and {"two_days", "no_day", "adhik", "plain"} <= set(kinds)
    assert {"new_york", "london", "sydney"} <= {c["city"] for c in KEY}


@pytest.mark.parametrize("case", KEY, ids=[f"{c['city']}-{c['after'][:4]}-{c['month']}-{c['tithi']}" for c in KEY])
def test_shraddha_answer_key(case):
    days = shraddha.days_of(case["latitude"], case["longitude"])
    found = shraddha.next_observance(case["tithi"], MONTHS.index(case["month"]), date.fromisoformat(case["after"]),
                                     days)  # fmt: skip
    assert found.date.isoformat() == case["expected"]
    if case["kind"] in ("two_days", "no_day"):
        assert case["kind"] in found.flags and len(found.candidates) == 2
    if case["kind"] == "adhik":
        assert "adhik_month" in found.flags


def test_month_systems_and_pitru_paksha_tithi():
    ashwina = MONTHS.index("ashwina")
    assert shraddha.amanta_month(ashwina, 20, "purnimanta") == MONTHS.index("bhadrapada")
    assert shraddha.amanta_month(ashwina, 5, "purnimanta") == ashwina
    assert [shraddha.pitru_paksha_tithi(n) for n in (1, 16, 8, 15, 30)] == [16, 16, 23, 30, 30]
    assert [shraddha.pitru_paksha_tithi(n) for n in (14, 29)] == [30, 30]  # Dharmasindhu, Mahalaya


def test_the_two_exceptions_that_keep_a_shraddha_in_the_adhik_month():
    """2023 had an adhik Shravana (18 July to 16 August), 2004 as well (18 July to 16 August)."""
    days, shravana = shraddha.days_of(PUNE["latitude"], PUNE["longitude"]), MONTHS.index("shravana")

    def find(after, **kw):
        return shraddha.next_observance(8, shravana, after, days, **kw)

    usual = find(date(2023, 7, 1))
    assert usual.date > date(2023, 8, 16) and "adhik_month" in usual.flags
    first = find(date(2023, 7, 1), death=date(2022, 8, 5))
    assert date(2023, 7, 18) <= first.date <= date(2023, 8, 16) and "adhik_kept" in first.flags
    # once it has been observed, the nija month of the same year does not ask for it again
    assert find(date(2023, 8, 12), death=date(2022, 8, 5)).date.year == 2024
    assert find(date(2023, 7, 1), death=date(2015, 8, 5)).date == usual.date
    assert "adhik_kept" in find(date(2023, 7, 1), death=date(2004, 7, 25), died_adhik=True).flags


def test_a_tithi_birthday_needs_two_muhurtas_after_sunrise():
    days = shraddha.days_of(PUNE["latitude"], PUNE["longitude"])
    moved = 0
    for number in range(1, 31):
        found = shraddha.next_observance(number, 0, date(2026, 1, 1), days, "sunrise")
        rise, sset, _ = days.sun(found.date)
        tithi = next(t for t in shraddha.tithi_span(rise - 3, rise + 3, "lahiri") if t.number == number)
        left = (tithi.end - rise) / (sset - rise) * 15
        assert left > 2 and ("no_day" in found.flags or tithi.start < days.sun(found.date)[2])
        moved += tithi.start > rise and "no_day" not in found.flags
    assert moved


def test_ancestor_dates_reminders_and_deletion(client, family):
    body = {"name": "आजोबा", "city": PUNE, "death": {"date": "2025-03-10", "time": "07:30", "place": PUNE}}
    made = client.post(f"{API}/ancestors", json=body, headers=family)
    assert made.status_code == 201, made.text
    made = made.json()
    assert made["observed"]["month"] == "phalguna" and made["next"]["date"] and made["pitru_paksha"]["date"]
    assert made["sarva_pitru"] is None and made["book"]["rite_key"] == "shraddha"
    day = date.fromisoformat(made["next"]["date"])
    before = datetime.combine(date.fromordinal(day.toordinal() - 7), datetime.min.time().replace(hour=6))
    with db.session() as s:
        assert service.run_reminders(s, before) >= 1
    with db.session() as s:
        assert service.run_reminders(s, before) == 0  # once only
        kinds = s.scalars(select(FamilyReminder.kind).where(FamilyReminder.on_date == day)).all()
        assert kinds == ["shraddha:7"]
    inbox = client.get("/api/v1/notifications", headers=family)
    assert "shraddhaReminder" in inbox.text
    assert client.delete(f"{API}/ancestors/{made['id']}", headers=family).status_code == 204
    assert client.get(f"{API}/ancestors", headers=family).json()["items"] == []


def test_unknown_tithi_offers_sarva_pitru(client, family):
    made = client.post(f"{API}/ancestors", json={"name": "पणजी", "city": PUNE}, headers=family).json()
    assert made["observed"] is None and made["next"] is None and made["sarva_pitru"]["date"]


def test_board_needs_each_members_consent_and_holds_no_sensitive_text(client, family):
    mine = profile(client, family)
    other = client.post("/api/v1/profiles", headers=family, json={
        "name": "अनामिक", "relation": "spouse", "permission_confirmed": True,
        "birth": {"birth_date": "1990-01-01", "birth_time": "10:00", "place_name": "Nagpur", "latitude": 21.15,
                  "longitude": 79.09}}).json()["id"]  # fmt: skip
    cards = {c["profile_id"]: c for c in client.get(f"{API}/board?lang=en", headers=family).json()["items"]}
    assert cards[mine]["consent"] == "ok" and cards[mine]["dasha"]["maha"]["name"]
    assert cards[other]["consent"] == "needed" and cards[other]["dasha"] is None and cards[other]["saturn"] is None
    assert set(cards[mine]) == {"profile_id", "name", "relation", "consent", "report", "dasha", "saturn",
                                "next_change", "next_vrat", "next_birthday", "settings"}  # fmt: skip
    refused = client.put(f"{API}/members/{other}", json={}, headers=family)
    assert refused.status_code == 403
    with db.session() as s:
        s.add(ProfileMember(profile_id=other, user_id=uid(client, family), status="active",
                            consented_at=datetime(2026, 1, 1)))  # fmt: skip
        s.commit()
    london = {"place_name": "London", "latitude": 51.5074, "longitude": -0.1278}
    saved = client.put(f"{API}/members/{other}", json={"city": london, "vrats": ["ekadashi"]}, headers=family)
    assert saved.status_code == 200 and saved.json()["city"]["place_name"] == "London"
    card = next(c for c in client.get(f"{API}/board", headers=family).json()["items"] if c["profile_id"] == other)
    assert card["consent"] == "ok" and card["next_vrat"]["id"] == "ekadashi"
    month = card["next_vrat"]["date"].split("-")
    events = client.get(f"{API}/calendar?year={month[0]}&month={int(month[1])}", headers=family).json()["items"]
    assert any(e["profile_id"] == other and e["id"] == "ekadashi" for e in events)


def test_each_city_has_its_own_vrat_dates():
    settings = {"vrats": ["ekadashi"], "festivals": [], "city": PUNE}
    far = {**settings, "city": {"latitude": 40.7128, "longitude": -74.006}}
    assert service.chosen_days(settings, 2027, "mr") != service.chosen_days(far, 2027, "mr")


def test_all_108_padas_and_a_source_on_every_name():
    flat = [s for row in namakshar.SYLLABLES for s in row]
    assert len(namakshar.SYLLABLES) == 27 and all(len(row) == 4 for row in namakshar.SYLLABLES) and len(flat) == 108
    # the first and last padas of each third, as the traditional table gives them
    assert [namakshar.syllable(n, p) for n, p in ((0, 1), (8, 4), (9, 1), (17, 4), (18, 1), (26, 4))] == [
        "चू", "डो", "मा", "यू", "ये", "ची"]  # fmt: skip
    rows = names.data()["names"]
    assert all(r["source"].strip() and set(r["name"]) == set(r["meaning"]) == {"mr", "hi", "en"} for r in rows)
    assert all(any(namakshar.same(r["syllable"], s) for s in flat) for r in rows)
    assert all(r["name"]["mr"].startswith(r["syllable"][0]) for r in rows)


def test_names_by_profile_and_shared_shortlist(client, family):
    found = client.get(f"{API}/names?profile_id={profile(client, family)}&lang=en", headers=family).json()
    assert found["pada"] in (1, 2, 3, 4) and len(found["syllables"]) == 1
    some = client.get(f"{API}/names?gender=girl&q=light", headers=family).json()["items"]
    assert all(i["gender"] in ("girl", "unisex") for i in some)
    saved = client.post(f"{API}/names/shortlists", json={"names": ["meera" if names.by_id(["meera"], "en") else "neha"],
                                                          "share": True}, headers=family).json()  # fmt: skip
    public = client.get(f"{API}/names/shared/{saved['share_token']}?lang=en")
    assert public.status_code == 200 and set(public.json()) == {"items"}
    assert client.get(f"{API}/names/shared/nothing").status_code == 404


def test_flags_off_hide_the_routes(client, user):
    for path in ("ancestors", "board", "names"):
        assert client.get(f"{API}/{path}", headers=user).status_code == 404


def test_a_pada_without_a_name_says_so(client, family):
    # 20 of the 108 syllables begin no common name: the list says so instead of looking broken
    found = client.get(f"{API}/names?syllable=ङ&lang=en", headers=family).json()
    assert found["items"] == [] and i18n.t("p17NamesNone", "en") in found["notes"]
