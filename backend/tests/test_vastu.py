# ruff: noqa: F811 - fixtures imported from the other test files are parameter names here
"""Module V: the Vastu API, its privacy, the report, shares with experts and the wording check. Shares the database
and helpers of test_money.py and test_consult.py. Tests that calculate need engine.vastu."""

import importlib.util
import io
import json
import re
import unicodedata
import zipfile
from datetime import timedelta

import pytest
import yaml
from markupsafe import escape
from sqlalchemy import select

from backend import i18n
from backend.app import db, heavy, privacy
from backend.app.consult import billing
from backend.app.consult import models as c
from backend.app.vastu import content
from backend.app.vastu import models as v
from backend.app.vastu import privacy as vastu_privacy
from backend.narrator.validator import vastu_problems
from backend.tests.test_consult import act, clock, onboard, quiet_ticker, request  # noqa: F401 - fixtures
from backend.tests.test_money import (  # noqa: F401 - fixtures
    admin,
    client,
    count,
    recharge,
    sign_in,
    uid,
    user,
)
from backend.tools import gen_openapi

API = "/api/v1"
V = f"{API}/vastu"
needs_engine = pytest.mark.skipif(importlib.util.find_spec("engine.vastu") is None, reason="engine.vastu is missing")
# the owner of the first sample property: the dummy profile of the independent review
ROHAN = {"birth_date": "1990-08-15", "birth_time": "10:30", "place_name": "Pune", "latitude": 18.5204,
         "longitude": 73.8567}  # fmt: skip
PUNE = {"place_name": "Pune", "latitude": 18.5204, "longitude": 73.8567}
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 100


def box(x0, y0, x1, y1) -> list:
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def room(kind, *corners) -> dict:
    return {"type": kind, "polygon": box(*corners)}


# (a) 30 x 40 ft east-facing house: kitchen SE, puja NE, master bedroom SW; plan "up" is north
HOUSE = {"units": "ft", "north_deg": 0, "outline": box(0, 0, 30, 40), "entrance": {"point": [30, 12]},
         "rooms": [room("kitchen", 20, 30, 30, 40),
                  room("puja", 22, 0, 30, 8), room("master_bedroom", 0, 28, 12, 40)]}  # fmt: skip
# (b) 2BHK flat facing north-west with the kitchen in the north-east: north is 45 degrees clockwise from "up"
FLAT = {"units": "ft", "north_deg": 45, "outline": box(0, 0, 30, 30), "entrance": {"point": [15, 0]},
        "rooms": [room("kitchen", 22, 11, 30, 19),
                  room("master_bedroom", 0, 11, 8, 19), room("bedroom", 10, 22, 20, 30),
                  room("living", 8, 2, 22, 12), room("toilet", 0, 22, 8, 30)]}  # fmt: skip
# (c) L-shaped plot with the north-east corner cut
PLOT = {"units": "ft", "north_deg": 0, "outline": [[0, 0], [20, 0], [20, 10], [30, 10], [30, 40], [0, 40]]}
# (d) shop facing south
SHOP = {"units": "ft", "north_deg": 0, "outline": box(0, 0, 12, 20), "entrance": {"point": [6, 20]},
        "rooms": [room("store", 0, 0, 5, 5)]}  # fmt: skip
SAMPLES = {
    "house": ({"type": "house", "name": "Deshpande house", "entrance_facing": "E"}, HOUSE),
    "flat": ({"type": "flat", "name": "फ्लॅट", "entrance_facing": "NW"}, FLAT),
    "plot": ({"type": "plot", "name": "L plot"}, PLOT),
    "shop": ({"type": "shop", "name": "दुकान", "entrance_facing": "S"}, SHOP),
}


def ok(reply, status=200):
    assert reply.status_code == status, f"{reply.status_code} {reply.text}"
    return reply.json() if reply.content and status != 204 else None


def refused(reply, status, code):
    assert (reply.status_code, reply.json()["detail"]) == (status, code), reply.text


def flags(**values) -> None:
    with db.session() as s:
        for name, on in values.items():
            s.merge(db.FeatureFlag(name=name, enabled=on))
        s.commit()


def new_property(client, person, consent=True, **fields) -> str:
    body = {"type": "house", "name": "Home", **PUNE, **fields, "consent": consent}
    return ok(client.post(f"{V}/properties", json=body, headers=person), 201)["id"]


def save_plan(client, person, property_id, plan, floor=0, version=0):
    body = {"version": version, "plan": plan}
    return client.put(f"{V}/properties/{property_id}/plans/{floor}", json=body, headers=person)


def owner_profile(client, person) -> str:
    ok(client.post(f"{API}/me/consents", json={"purpose": "storage", "version": "1"}, headers=person), 201)
    body = {"name": "Rohan Deshpande", "birth": ROHAN}
    return ok(client.post(f"{API}/profiles", json=body, headers=person), 201)["id"]


def put_image(client, person, property_id, data=PNG, kind="image/png", floor=0):
    headers = {**(person or {}), "Content-Type": kind}
    return client.post(f"{V}/properties/{property_id}/plans/{floor}/image", content=data, headers=headers)


def export_of(user_id) -> zipfile.ZipFile:
    with db.session() as s:
        return zipfile.ZipFile(io.BytesIO(privacy.build_zip(s, user_id)))


def all_strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for value in node.values():
            yield from all_strings(value)
    elif isinstance(node, list):
        for value in node:
            yield from all_strings(value)


# -- access ------------------------------------------------------------------------------------------------


def test_an_account_and_the_flag_are_needed(client, user):
    guest = {"Authorization": "Bearer " + ok(client.post(f"{API}/auth/guest"))["token"]}
    refused(client.get(f"{V}/properties", headers=guest), 403, "signInFirst")
    assert client.get(f"{V}/properties").status_code == 401
    assert client.get(f"{V}/guide/site").status_code == 401
    flags(vastu=False)
    refused(client.get(f"{V}/properties", headers=user), 404, "featureOff")
    refused(client.get(f"{V}/guide/site", headers=user), 404, "featureOff")


def test_admin_sees_the_vastu_flags_and_their_defaults(client, admin):
    found = {f["name"]: f["enabled"] for f in ok(client.get(f"{API}/admin/flags", headers=admin))["items"]}
    assert {k: found[k] for k in found if k.startswith("vastu")} == {
        "vastu": True, "vastu_report": False, "vastu_experts": False, "vastu_modern": False, "vastu_map": False,
    }  # fmt: skip


# -- properties and plans ----------------------------------------------------------------------------------


def test_the_learn_articles_go_with_the_module(client, user):
    def slugs():
        return [a["slug"] for a in ok(client.get(f"{API}/learn?lang=mr"))["items"]]

    assert "vastu-what" in slugs()
    flags(vastu=False)
    assert not [s for s in slugs() if s.startswith("vastu-")] and slugs()
    assert client.get(f"{API}/learn/vastu-what").status_code == 404


def test_the_editor_sends_empty_lists_and_they_say_nothing(client, user):
    pid = new_property(client, user)
    empty = {"units": "ft", "north_deg": 0, "outline": [], "rooms": [], "entrance": None, "obstructions": [],
             "door_faults": [], "water": [], "trees": [], "slope_down": None, "site_tests": {}}  # fmt: skip
    ok(save_plan(client, user, pid, empty))
    assert save_plan(client, user, pid, {"outline": [[0, 0], [1, 1]]}, version=1).status_code == 422


def test_properties_need_consent_once_and_keep_a_history(client, user, monkeypatch):
    refused(client.post(f"{V}/properties", json={"type": "flat", "name": "F"}, headers=user), 422, "needConsent")
    pid = new_property(client, user, address="12, Some Road")
    second = new_property(client, user, consent=False, type="plot", name="Land")
    listed = ok(client.get(f"{V}/properties?lang=mr", headers=user))
    assert [p["id"] for p in listed["items"]] == [second, pid] and listed["disclaimer"]
    with db.session() as s:
        stored = s.get(v.VastuProperty, pid)
        assert "Some Road" not in stored.data_enc and "18.52" not in stored.data_enc
    body = {"type": "house", "name": "Renamed", "floor": 2, **PUNE}
    assert ok(client.put(f"{V}/properties/{pid}", json=body, headers=user))["name"] == "Renamed"
    ok(client.put(f"{V}/properties/{pid}", json=body, headers=user))  # nothing changed: no new entry
    history = ok(client.get(f"{V}/properties/{pid}/history", headers=user))["items"]
    assert [h["fields"] for h in history] == [["address", "floor", "name"]] and history[0]["at"].endswith("Z")

    other = sign_in(client, monkeypatch, "other@example.com")
    for path in ("", "/history", "/checks", "/mandala", "/plans/0", "/plans/0/image"):
        assert client.get(f"{V}/properties/{pid}{path}", headers=other).status_code == 404, path
    assert client.delete(f"{V}/properties/{pid}", headers=other).status_code == 404
    assert save_plan(client, other, pid, HOUSE).status_code == 404
    assert put_image(client, other, pid).status_code == 404
    refused(client.post(f"{V}/properties", headers=other,
                        json={"type": "flat", "name": "x", "consent": True,
                              "owner_profile_id": owner_profile(client, user)}), 404, "not found")  # fmt: skip

    ok(client.delete(f"{V}/properties/{pid}", headers=user), 204)
    assert client.get(f"{V}/properties/{pid}", headers=user).status_code == 404
    assert count(v.VastuPropertyChange) == 0


def test_a_plan_is_saved_over_the_version_it_was_made_on(client, user):
    pid = new_property(client, user)
    assert client.get(f"{V}/properties/{pid}/plans/0", headers=user).status_code == 404
    saved = ok(save_plan(client, user, pid, HOUSE))
    assert saved["version"] == 1 and saved["plan"]["rooms"][0]["type"] == "kitchen"
    assert "slope_down" not in saved["plan"]  # what was not sent is not stored as known
    refused(save_plan(client, user, pid, HOUSE), 409, "vastuVersionConflict")
    assert ok(save_plan(client, user, pid, {**HOUSE, "door_faults": []}, version=1))["plan"]["door_faults"] == []
    assert save_plan(client, user, pid, HOUSE, floor=1).json()["version"] == 1
    assert [f["floor"] for f in ok(client.get(f"{V}/properties/{pid}", headers=user))["floors"]] == [0, 1]
    for bad in ({"rooms": [{"type": "gym", "polygon": box(0, 0, 1, 1)}]}, {"outline": [[0, 0], [1, 1]]},
                {"north_deg": 360}, {"outline": box(0, 0, 1e9, 1)}, {"extra": 1}, {"site_tests": {"x": "y"}},
                {"rooms": [room("kitchen", 0, 0, 1, 1)] * 41}):  # fmt: skip
        assert save_plan(client, user, pid, bad, floor=3).status_code == 422, bad
    ok(client.delete(f"{V}/properties/{pid}/plans/1", headers=user), 204)
    assert client.get(f"{V}/properties/{pid}/plans/1", headers=user).status_code == 404


def test_plan_images_are_checked_and_stored_encrypted(client, user):
    pid = new_property(client, user)
    big = PNG + b"\x01" * 200_000  # far over the size of any other request
    ok(put_image(client, user, pid, big), 201)
    reply = client.get(f"{V}/properties/{pid}/plans/0/image", headers=user)
    assert reply.content == big and reply.headers["content-type"] == "image/png"
    assert reply.headers["content-disposition"] == "attachment"
    with db.session() as s:
        assert PNG[:8] not in s.scalars(select(v.VastuPlan)).one().image
    for data, kind in ((b"GIF89a", "image/gif"), (PNG, "image/jpeg"), (b"<html>", "image/png")):
        refused(put_image(client, user, pid, data, kind), 415, "vastuBadFile")
    ok(put_image(client, user, pid, b"%PDF-1.7 x", "application/pdf", floor=1), 201)
    assert put_image(client, user, pid, PNG + b"\x00" * (5 * 1024 * 1024)).status_code == 413
    assert put_image(client, None, pid, big).status_code == 413  # only a signed-in sender may send that much
    assert put_image(client, {"Authorization": "Bearer x.y"}, pid, big).status_code == 413
    ok(save_plan(client, user, pid, HOUSE))  # the drawing goes beside the image, from version 0
    ok(client.delete(f"{V}/properties/{pid}/plans/0/image", headers=user), 204)
    assert ok(client.get(f"{V}/properties/{pid}/plans/0", headers=user))["image"] is None
    ok(client.delete(f"{V}/properties/{pid}/plans/1/image", headers=user), 204)
    assert count(v.VastuPlan) == 1  # an image alone leaves no empty plan behind


# -- privacy -----------------------------------------------------------------------------------------------


def stored_property(client, person) -> str:
    pid = new_property(client, person, address="Secret lane 7")
    ok(save_plan(client, person, pid, HOUSE))
    ok(put_image(client, person, pid), 201)
    ok(client.put(f"{V}/properties/{pid}", json={"type": "house", "name": "B", **PUNE}, headers=person))
    with db.session() as s:
        row = s.get(v.VastuProperty, pid)
        s.add(v.VastuReading(id="r" + pid[1:], property_id=pid, user_id=row.user_id,
                             data_enc=row.data_enc))  # fmt: skip
        s.commit()
    return pid


TABLES = (v.VastuProperty, v.VastuPlan, v.VastuReading, v.VastuPropertyChange)


def test_export_holds_every_table_and_the_images(client, user):
    stored_property(client, user)
    archive = export_of(uid(client, user))
    data = json.loads(archive.read("data.json"))
    for model in (*TABLES, v.VastuShare):
        assert model.__tablename__ in data
    assert data["vastu_properties"][0]["data"]["name"] == "B"
    assert data["vastu_plans"][0]["data"]["north_deg"] == 0 and "image" not in data["vastu_plans"][0]
    assert data["vastu_property_changes"][0]["fields"]
    assert archive.read("vastu/plan-1-floor0.png") == PNG


@pytest.mark.parametrize("how", ["account", "storage"])
def test_deletion_and_withdrawal_remove_everything(client, user, how):
    ok(client.post(f"{API}/me/consents", json={"purpose": "storage", "version": "1"}, headers=user), 201)
    stored_property(client, user)
    me = uid(client, user)
    if how == "account":
        with db.session() as s:
            privacy.delete_account(s, s.get(db.User, me))
    else:
        ok(client.delete(f"{API}/me/consents/{how}?erase=true", headers=user), 204)
    assert [count(m) for m in TABLES] == [0, 0, 0, 0]


def test_retention_deletes_only_what_is_old_and_only_when_set(client, user, monkeypatch):
    old, fresh = stored_property(client, user), new_property(client, user, consent=False)
    with db.session() as s:
        s.get(v.VastuProperty, old).updated_at = db.now() - timedelta(days=400)
        s.commit()
        vastu_privacy.purge(s, db.now())
    assert count(v.VastuProperty) == 2  # 0 days = kept while the account lives
    monkeypatch.setenv("VASTU_RETENTION_DAYS", "365")
    from backend.app import config

    config.get_settings.cache_clear()
    with db.session() as s:
        vastu_privacy.purge(s, db.now())
    with db.session() as s:
        assert [r.id for r in s.scalars(select(v.VastuProperty))] == [fresh]
    assert count(v.VastuPlan) == 0 and count(v.VastuReading) == 0


# -- site guide and wording --------------------------------------------------------------------------------


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_site_guide(client, user, lang):
    guide = ok(client.get(f"{V}/guide/site?lang={lang}", headers=user))
    assert guide["title"] and guide["engineer_note"] and guide["disclaimer"] == i18n.t("vastuDisclaimer", lang)
    assert {s["site_test"] for s in guide["steps"]} >= {"pit_refill", "pit_water", "soil_smell"}
    for step in guide["steps"]:
        assert step["title"] and step["how"] and all(o["label"] for o in step["options"])
        assert step["rules"] and all(r["text"] and r["basis"] for r in step["rules"])
    texts = [t for key, value in guide.items() if key not in ("disclaimer", "steps") for t in all_strings(value)]
    for text in [*texts, *all_strings(guide["steps"])]:
        assert not vastu_problems(text, "en"), text


@pytest.mark.parametrize("lang,text", [
    ("en", "This placement brings death."), ("en", "It can cause disease."), ("en", "Fear of accidents."),
    ("en", "Leads to poverty."), ("en", "This will cure you."), ("en", "Guaranteed success."),
    ("en", "The dosha will destroy the family."), ("mr", "यामुळे मृत्यूचा धोका आहे."), ("mr", "आजारपण येते."),
    ("mr", "अपघातांची भीती."), ("mr", "घरात दारिद्र्य येते."), ("mr", "रोग बरा होतो."), ("mr", "यशाची हमी."),
    ("mr", "हा दोष सर्वनाश करेल."), ("hi", "इससे मौत हो सकती है।"), ("hi", "बीमारियाँ आती हैं।"),
    ("hi", "दुर्घटना का डर।"), ("hi", "गरीबी आती है।"), ("hi", "रोग का इलाज।"), ("hi", "सफलता की गारंटी।"),
    ("hi", "यह दोष नष्ट कर देगा।"), ("mr", "This brings death."),
])  # fmt: skip
def test_the_validator_refuses_fear_cure_and_guarantee(lang, text):
    assert vastu_problems(text, lang)


@pytest.mark.parametrize("lang,text", [
    ("en", "The kitchen is in the south-east, which the texts prefer."), ("en", "Dhana (wealth). A preferred part."),
    ("mr", "सकाळी नाश्ता करण्याची जागा पूर्वेला ठेवा."), ("mr", "बाजारात जा आणि स्मरण ठेवा."),
    ("hi", "हमें यह जगह साफ़ रखनी चाहिए।"), ("mr", "निरोगी झाड तोडू नका."), ("mr", "समाधानाशी जोडलेले, नेहमी."),
    ("mr", "रोग"), ("mr", "हे वायव्येचे पद (रोग) आहे."),
])  # fmt: skip
def test_the_validator_lets_ordinary_words_pass(lang, text):
    assert vastu_problems(text, lang) == []


def test_every_vastu_text_passes_the_wording_check():
    for lang in ("mr", "hi", "en"):
        file = content.ROOT / "text" / f"{lang}.yaml"
        texts = yaml.safe_load(file.read_text(encoding="utf-8")) if file.is_file() else {}
        texts |= {k: t for k, t in i18n.strings()[lang].items() if k.startswith("vastu")}
        for key, text in texts.items():
            # a disclaimer says that nothing is promised, and may use the very words to say so
            if not key.lower().endswith("disclaimer"):
                assert not vastu_problems(text, lang), (lang, key, text)
        assert not vastu_problems(i18n.t("vastuDisclaimer", lang), lang)


def test_citations_lose_words_of_fear():
    says = {"en": "causes disease", "mr": "मुख्य दार", "hi": "मुख्य द्वार"}
    basis = {"text": "brihat_samhita", "quote": "brings death", "variants": [{"says": says, "ref": "1"}]}
    assert content.clean_basis(basis) == {
        "text": "brihat_samhita", "variants": [{"ref": "1", "says": {"mr": "मुख्य दार", "hi": "मुख्य द्वार"}}],
    }  # fmt: skip


def test_openapi_v_is_current():
    assert gen_openapi.PATH_V.read_text(encoding="utf-8") == gen_openapi.document_v()


# -- the calculations --------------------------------------------------------------------------------------


@needs_engine
def test_compass_gives_magnetic_and_true_directions(client, user):
    pid = new_property(client, user)
    body = {"readings": [{"heading": 359, "accuracy": 5}, {"heading": 1, "accuracy": 10}, {"heading": 3}]}
    found = ok(client.post(f"{V}/properties/{pid}/compass", json=body, headers=user))
    assert found["magnetic"] == pytest.approx(1, abs=0.01) and found["spread"] == pytest.approx(2, abs=0.01)
    assert found["true"] == pytest.approx((found["magnetic"] + found["declination"]) % 360, abs=0.02)
    assert abs(found["declination"]) < 3 and found["accuracy"] == 10
    assert found["zone8"] == "N" and found["zone16"] == "N" and found["zone32"]
    refused(client.post(f"{V}/properties/{pid}/compass", json={"readings": [{"heading": 0}, {"heading": 180}]},
                        headers=user), 422, "vastuReadings")  # fmt: skip
    bare = new_property(client, user, consent=False, latitude=None, longitude=None)
    refused(client.post(f"{V}/properties/{bare}/compass", json=body, headers=user), 422, "vastuPlaceNeeded")


def band(checks: dict, rule_id: str) -> str | None:
    return next((r["band"] for r in checks["results"] if r["rule_id"] == rule_id), None)


@needs_engine
@pytest.mark.parametrize("sample", list(SAMPLES))
def test_sample_properties(client, user, sample):
    fields, plan = SAMPLES[sample]
    profile = owner_profile(client, user)
    pid = new_property(client, user, owner_profile_id=profile, **fields)
    ok(save_plan(client, user, pid, plan))
    for lang in ("mr", "hi", "en"):
        checks = ok(client.get(f"{V}/properties/{pid}/checks?lang={lang}", headers=user))
        assert checks["disclaimer"] and checks["floor"] == 0
        counts = checks["summary"]["counts"]
        assert counts["not_checked"] == len(checks["not_checked"]) > 0
        assert sum(counts[b] for b in ("favourable", "neutral", "needs_attention")) == len(checks["results"])
        assert len(checks["summary"]["strengths"]) <= 3 and len(checks["summary"]["look_at"]) <= 5
        for result in checks["results"]:
            assert result["text"] and result["basis"], result["rule_id"]
        shown = {k: val for k, val in checks.items() if k != "disclaimer"}
        for text in all_strings(shown):
            assert not vastu_problems(text, lang), text
        for grid in (81, 64):
            overlay = ok(client.get(f"{V}/properties/{pid}/mandala?grid={grid}&lang={lang}", headers=user))
            assert len(overlay["squares"]) == grid and all(s["names"] for s in overlay["squares"])
    english = ok(client.get(f"{V}/properties/{pid}/checks", headers=user))
    overlay = ok(client.get(f"{V}/properties/{pid}/mandala", headers=user))
    if sample == "house":
        assert band(english, "bs53.room.kitchen_se") == "favourable"
        assert band(english, "bs53.room.puja_ne") == "favourable"
        assert overlay["entrance_pada"].startswith("E")
    elif sample == "flat":
        assert band(english, "mm27.room.kitchen_ne") == "neutral"
    elif sample == "plot":
        assert band(english, "bs53.shape.cut_ne") == "needs_attention"
        assert overlay["entrance_pada"] is None
    else:
        assert overlay["entrance_pada"].startswith("S")


@needs_engine
def test_a_property_without_a_plan_has_nothing_to_check(client, user):
    pid = new_property(client, user)
    checks = ok(client.get(f"{V}/properties/{pid}/checks", headers=user))
    assert checks["results"] == [] and checks["not_checked"] and checks["floor"] is None
    ok(save_plan(client, user, pid, {"outline": [], "obstructions": [], "door_faults": []}, floor=1))
    assert ok(client.get(f"{V}/properties/{pid}/checks?floor=1", headers=user))["results"] == []
    refused(client.get(f"{V}/properties/{pid}/mandala", headers=user), 422, "vastuPlanNeeded")
    ok(save_plan(client, user, pid, {"rooms": []}, floor=2))
    refused(client.get(f"{V}/properties/{pid}/mandala", headers=user), 422, "vastuPlanNeeded")
    assert client.get(f"{V}/properties/{pid}/checks?floor=4", headers=user).status_code == 404


@needs_engine
@pytest.mark.parametrize("sides,expected", [
    ((24, 16), {"aya": 12, "vyaya": 4, "riksha": 3, "yoni": 8, "vara": 6, "tithi": 30, "amsha": 5}),
    ((25, 17), {"aya": 8, "vyaya": 3, "riksha": 11, "yoni": 3, "vara": 7, "tithi": 6, "amsha": 3}),
])  # fmt: skip
def test_ayadi_answer_keys(client, user, sides, expected):
    body = {"length": sides[0], "breadth": sides[1], "unit": "hasta"}
    found = ok(client.post(f"{V}/ayadi?lang=mr", json=body, headers=user))
    assert {k: x["value"] for k, x in found["values"].items()} == expected
    assert all(x["label"] and x["name"] for x in found["values"].values())
    assert found["aya_gt_vyaya"] is True and found["nakshatra_relation"] is None and found["disclaimer"]
    assert all(n["text"] and n["basis"] for n in found["notes"])


@needs_engine
def test_ayadi_takes_the_birth_star_from_the_profile(client, user):
    profile = owner_profile(client, user)
    body = {"length": 30, "breadth": 20, "unit": "ft", "profile_id": profile, "spouse_profile_id": profile}
    found = ok(client.post(f"{V}/ayadi", json=body, headers=user))
    assert found["nakshatra"] == 4  # Rohini
    assert found["nakshatra_relation"]["birth_star"] == 4
    assert found["spouse_nakshatra_relation"] == found["nakshatra_relation"]
    search = ok(client.post(f"{V}/ayadi/find", json=body, headers=user))
    assert search["items"] and all(i["all_favourable"] and i["values"]["aya"]["name"] for i in search["items"])
    refused(client.post(f"{V}/ayadi", json={"length": 1e-9, "breadth": 1, "unit": "ft"}, headers=user),
            422, "vastuDimensions")  # fmt: skip
    assert client.post(f"{V}/ayadi", json={"length": -1, "breadth": 1}, headers=user).status_code == 422


@needs_engine
@pytest.mark.parametrize("kind", ["bhoomi_puja", "door_fixing", "griha_pravesh", "griha_pravesh_renovation"])
def test_building_muhurtas_use_the_property_and_the_owner(client, user, kind):
    pid = new_property(client, user, owner_profile_id=owner_profile(client, user))
    for lang in ("mr", "hi", "en"):
        body = {"kind": kind, "from": "2027-02-01", "to": "2027-03-15"}
        found = ok(client.post(f"{V}/properties/{pid}/muhurta?lang={lang}", json=body, headers=user))
        assert found["result"]["kind"] == kind and found["text"]["sections"] and found["disclaimer"]
    body = {"kind": kind, "from": "2027-01-01", "to": "2027-12-31"}
    refused(client.post(f"{V}/properties/{pid}/muhurta", json=body, headers=user), 422, "dateRange")
    flags(muhurta=False)
    refused(client.post(f"{V}/properties/{pid}/muhurta", json=body, headers=user), 404, "featureOff")


# -- report ------------------------------------------------------------------------------------------------


def test_the_report_is_off_and_never_free(client, user, monkeypatch):
    pid = new_property(client, user)
    refused(client.get(f"{V}/properties/{pid}/report/pdf?demo=1", headers=user), 404, "featureOff")
    flags(vastu_report=True)
    refused(client.get(f"{V}/properties/{pid}/report/pdf", headers=user), 409, "priceUnavailable")
    monkeypatch.setenv("APP_ENV", "production")
    from backend.app import config

    config.get_settings.cache_clear()
    refused(client.get(f"{V}/properties/{pid}/report/pdf?demo=1", headers=user), 409, "priceUnavailable")


@needs_engine
@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_the_report_pdf(client, user, monkeypatch, lang):
    from backend.app.vastu import report

    flags(vastu_report=True)
    pid = new_property(client, user, owner_profile_id=owner_profile(client, user), **SAMPLES["house"][0])
    ok(save_plan(client, user, pid, HOUSE))
    ok(client.post(f"{V}/properties/{pid}/compass", json={"readings": [{"heading": 90}]}, headers=user))
    pages = []
    render = report.render_html

    def keep(data, language):
        pages.append(render(data, language))
        return pages[-1]

    monkeypatch.setattr(report, "render_html", keep)
    reply = client.get(f"{V}/properties/{pid}/report/pdf?demo=1&lang={lang}", headers=user)
    assert reply.status_code == 200 and reply.content.startswith(b"%PDF"), reply.text
    assert f"_Vastu_{lang}.pdf" in reply.headers["content-disposition"]
    page = pages[0]
    assert "<svg" in page and i18n.t("vastuDisclaimer", lang) in page
    for key in ("vastuRptCompass", "vastuRptAyadi", "vastuRptMuhurta", "vastuRptAppendix"):
        assert i18n.t(key, lang) in page, key
    assert "None" not in page and "vastu.rule" not in page
    # the drawing holds the deity names of the mandala, one of which is Roga
    visible = re.sub(r"<svg.*?</svg>", "", page[page.index("<body>") :], flags=re.S)
    visible = visible.replace(i18n.t("vastuDisclaimer", lang), "")
    assert not vastu_problems(visible, lang), vastu_problems(visible, lang)
    link = ok(client.get(f"{V}/properties/{pid}/report/pdf-key", headers=user))["key"]
    assert client.get(f"{V}/properties/{pid}/report/pdf?demo=1&lang={lang}&key={link}").status_code == 200
    assert client.get(f"{V}/properties/{pid}/report/pdf?demo=1&key=1.bad").status_code == 401


@needs_engine
def test_report_downloads_share_the_pdf_limit(client, user, monkeypatch):
    flags(vastu_report=True)
    pid = new_property(client, user)
    monkeypatch.setattr(heavy, "RENDERS_PER_PERSON", 0)
    refused(client.get(f"{V}/properties/{pid}/report/pdf?demo=1", headers=user), 429, "rateLimited")


# -- experts -----------------------------------------------------------------------------------------------


@needs_engine
def test_sharing_with_an_expert_takes_consent_per_session(client, monkeypatch, admin, user, clock):
    expert, expert_id = onboard(client, monkeypatch, admin, skills=["vastu"])
    other, other_id = onboard(client, monkeypatch, admin, "second@example.com", skills=["vedic"])
    recharge(client, user, 50000)
    pid = new_property(client, user, address="Secret lane 7")
    ok(save_plan(client, user, pid, HOUSE))
    session = request(client, user, expert_id)["id"]
    body = {"session_id": session, "consent": True}
    refused(client.post(f"{V}/properties/{pid}/share", json=body, headers=user), 404, "featureOff")
    flags(vastu_experts=True)
    refused(client.post(f"{V}/properties/{pid}/share", json=body | {"consent": False}, headers=user), 422,
            "needConsent")  # fmt: skip
    assert client.post(f"{V}/properties/{pid}/share", json=body, headers=expert).status_code == 404
    assert client.get(f"{V}/shares/{session}", headers=expert).status_code == 404  # nothing before the consent

    ok(client.post(f"{V}/properties/{pid}/share", json=body, headers=user), 201)
    # nothing for the expert before the session is accepted
    refused(client.get(f"{V}/shares/{session}", headers=expert), 403, "forbidden")
    refused(client.post(f"{V}/shares/{session}/notes", json={"text": "x"}, headers=expert), 403, "forbidden")
    act(client, expert, session, "accept")
    with db.session() as s:  # nor while the client's account is waiting to be deleted
        s.get(db.User, uid(client, user)).delete_after = db.now() + timedelta(days=7)
        s.commit()
    refused(client.get(f"{V}/shares/{session}", headers=expert), 403, "forbidden")
    refused(client.post(f"{V}/shares/{session}/notes", json={"text": "x"}, headers=expert), 403, "forbidden")
    with db.session() as s:
        s.get(db.User, uid(client, user)).delete_after = None
        s.commit()
    seen = ok(client.get(f"{V}/shares/{session}?lang=mr", headers=expert))
    assert seen["shared"] and seen["plan"]["north_deg"] == 0 and seen["checks"]["results"]
    assert "Secret lane" not in json.dumps(seen) and "latitude" not in seen["property"]
    assert client.get(f"{V}/shares/{session}", headers=other).status_code == 404
    assert client.get(f"{V}/properties/{pid}", headers=expert).status_code == 404  # the snapshot, nothing else

    assert seen["as"] == "astrologer" and seen["notes"] == [] and seen["checks"]["summary"]["counts"]
    notes = f"{V}/shares/{session}/notes"
    refused(client.post(notes, json={"text": "This will cure illness."}, headers=expert), 422, "contentNotAllowed")
    refused(client.post(notes, json={"text": "आजार होईल."}, headers=expert), 422, "contentNotAllowed")
    assert client.post(notes, json={"text": "Keep the north-east open."}, headers=user).status_code == 403
    ok(client.post(notes, json={"text": "Keep the north-east open."}, headers=expert), 201)
    kept = ok(client.get(f"{V}/shares/{session}", headers=user))
    assert [n["text"] for n in kept["notes"]] == ["Keep the north-east open."] and kept["as"] == "user"

    data = json.loads(export_of(uid(client, user)).read("data.json"))
    assert data["vastu_shares"][0]["notes"][0]["text"] == "Keep the north-east open."

    assert client.delete(f"{V}/shares/{session}", headers=expert).status_code == 404
    ok(client.delete(f"{V}/shares/{session}", headers=user), 204)
    assert client.get(f"{V}/shares/{session}", headers=expert).status_code == 403
    kept = ok(client.get(f"{V}/shares/{session}", headers=user))
    assert not kept["shared"] and "plan" not in kept and kept["notes"]

    # a share needs an open session with a Vastu expert, and ends with the session's window
    ok(client.post(f"{V}/properties/{pid}/share", json=body, headers=user), 201)
    with db.session() as s:  # ended after it had started: the expert keeps the view for the summary window
        row = s.get(c.ConsultSession, session)
        was = row.state, row.started_at, row.ended_at
        row.state, row.started_at, row.ended_at = "ended", billing.clock(), billing.clock()
        s.commit()
    assert client.get(f"{V}/shares/{session}", headers=expert).status_code == 200
    with db.session() as s:
        row = s.get(c.ConsultSession, session)
        row.ended_at = billing.clock() - timedelta(days=2)
        s.commit()
    assert client.get(f"{V}/shares/{session}", headers=expert).status_code == 403
    with db.session() as s:
        row = s.get(c.ConsultSession, session)
        row.state, row.started_at, row.ended_at = was
        s.commit()
    act(client, user, session, "end")
    refused(client.post(f"{V}/properties/{pid}/share", json=body, headers=user), 409, "vastuSessionClosed")
    assert client.get(f"{V}/shares/{session}", headers=expert).status_code == 403
    second = request(client, user, other_id)["id"]
    refused(client.post(f"{V}/properties/{pid}/share", json={"session_id": second, "consent": True}, headers=user),
            409, "vastuExpertNeeded")  # fmt: skip

    with db.session() as s:
        s.get(c.ConsultSession, session).ended_at = db.now() - timedelta(days=400)
        s.commit()
        vastu_privacy.purge(s, db.now())
    assert count(v.VastuShare) == 0
    flags(consult_chat=False)
    refused(client.get(f"{V}/shares/{session}", headers=user), 404, "featureOff")


# -- review fixes ------------------------------------------------------------------------------------------


def test_images_are_limited_per_account_and_never_loaded_by_a_listing(client, user, monkeypatch):
    from sqlalchemy import inspect

    from backend.app.vastu import routes

    pid = new_property(client, user)
    monkeypatch.setattr(routes, "MAX_IMAGES", 2)
    ok(put_image(client, user, pid, floor=0), 201)
    ok(put_image(client, user, pid, floor=1), 201)
    refused(put_image(client, user, pid, floor=2), 409, "vastuImageLimit")
    ok(put_image(client, user, pid, floor=1), 201)  # replacing is not a new file
    monkeypatch.setattr(routes, "MAX_IMAGES", 30)
    with db.session() as s:
        used = sum(len(p.image) for p in s.scalars(select(v.VastuPlan)))
    monkeypatch.setattr(routes, "MAX_IMAGE_BYTES", used + 10)
    refused(put_image(client, user, pid, floor=2), 409, "vastuImageLimit")
    for floor in (-1, 6):  # the floors the app draws
        assert put_image(client, user, pid, floor=floor).status_code == 422
        assert save_plan(client, user, pid, HOUSE, floor=floor).status_code == 422
    with db.session() as s:
        row = s.get(v.VastuProperty, pid)
        assert all("image" in inspect(p).unloaded for p in routes.plan_rows(s, row))
    names = export_of(uid(client, user)).namelist()
    assert {"vastu/plan-1-floor0.png", "vastu/plan-2-floor1.png"} <= set(names)


def test_without_the_storage_consent_nothing_of_vastu_is_written(client, monkeypatch, admin, user, clock):
    flags(vastu_experts=True)
    expert, expert_id = onboard(client, monkeypatch, admin, skills=["vastu"])
    recharge(client, user, 50000)
    pid = new_property(client, user)
    ok(save_plan(client, user, pid, HOUSE))
    session = request(client, user, expert_id)["id"]
    body = {"session_id": session, "consent": True}
    ok(client.post(f"{V}/properties/{pid}/share", json=body, headers=user), 201)
    act(client, expert, session, "accept")
    ok(client.delete(f"{API}/me/consents/storage", headers=user), 204)

    change = {"type": "house", "name": "New", **PUNE}
    refused(client.put(f"{V}/properties/{pid}", json=change, headers=user), 422, "needConsent")
    refused(save_plan(client, user, pid, HOUSE, version=1), 422, "needConsent")
    refused(put_image(client, user, pid), 422, "needConsent")
    reading = {"readings": [{"heading": 1}]}
    refused(client.post(f"{V}/properties/{pid}/compass", json=reading, headers=user), 422, "needConsent")
    refused(client.post(f"{V}/properties/{pid}/share", json=body, headers=user), 422, "needConsent")
    refused(client.post(f"{V}/shares/{session}/notes", json={"text": "Keep it open."}, headers=expert), 403,
            "forbidden")  # fmt: skip
    assert client.get(f"{V}/shares/{session}", headers=expert).status_code == 403
    with db.session() as s:
        held = s.get(v.VastuShare, session)
        assert held.snapshot_enc is None and held.withdrawn_at and held.notes_enc is None


def test_a_note_checks_the_consent_again_after_the_lock(client, monkeypatch, admin, user, clock):
    from backend.app.vastu import shares

    flags(vastu_experts=True)
    expert, expert_id = onboard(client, monkeypatch, admin, skills=["vastu"])
    recharge(client, user, 50000)
    pid = new_property(client, user)
    session = request(client, user, expert_id)["id"]
    ok(client.post(f"{V}/properties/{pid}/share", json={"session_id": session, "consent": True}, headers=user), 201)
    act(client, expert, session, "accept")
    real = shares.moderation.flags

    def withdraws_meanwhile(value):
        ok(client.delete(f"{V}/shares/{session}", headers=user), 204)
        return real(value)

    monkeypatch.setattr(shares.moderation, "flags", withdraws_meanwhile)
    refused(client.post(f"{V}/shares/{session}/notes", json={"text": "Keep it open."}, headers=expert), 403,
            "forbidden")  # fmt: skip


def test_a_latitude_that_is_no_number_is_refused(client, user):
    headers = {**user, "Content-Type": "application/json"}
    body = '{"type": "house", "name": "x", "latitude": NaN, "longitude": 73.8, "consent": true}'
    assert client.post(f"{V}/properties", content=body, headers=headers).status_code == 422


def test_the_name_in_the_page_header_is_plain_css():
    from backend.app.vastu import report

    value = report.css_text('A\x00\r\n\x1b"B\\ \' & </style> \u202e घर‍')
    assert not any(ord(c) < 32 for c in value) and "\u202e" not in value
    assert value == 'A    \\"B\\\\ \' & \\3C /style>   घर‍'


def test_citations_show_no_internal_notes_and_only_what_was_read():
    says = {"mr": "तीच यादी", "hi": "वही सूची", "en": "the same list"}
    basis = {"text": "mayamata", "chapter": 9, "verse": "a note", "quote": "words", "verified": True, "variants": [
        {"text": "brihat_samhita", "ref": "53.54", "pages": "1-2", "says": says, "verified": True},
        {"text": "manasara", "ref": "9.75", "says": says, "verified": False},
        {"text": "brihat_samhita", "ref": "1", "says": "a research note", "internal": True, "verified": True},
    ]}  # fmt: skip
    assert content.clean_basis(basis, "mr") == {
        "text": "mayamata", "chapter": 9, "verified": True,
        "variants": [{"text": "brihat_samhita", "ref": "53.54", "pages": "1-2", "verified": True, "says": says},
                     {"text": "manasara", "verified": False, "says": says}],
    }  # fmt: skip
    assert content.clean_basis(basis, "en")["quote"] == "words"
    unread = content.clean_basis({"text": "manasara", "chapter": 9, "verse": "68", "verified": False}, "en")
    assert unread == {"text": "manasara", "verified": False, "variants": []}


@needs_engine
@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_new_facts_reach_the_replies_and_the_report(client, user, lang):
    from backend.app.vastu import report

    pid = new_property(client, user)
    plan = {"units": "ft", "north_deg": 45, "outline": box(0, 0, 30, 30), "entrance": {"point": [15, 0]},
            "rooms": [room("kitchen", 22, 11, 30, 19), room("kitchen", 0, 0, 8, 8), room("balcony", 10, 0, 20, 4)],
            "water": [{"point": [15, 15]}]}  # fmt: skip
    ok(save_plan(client, user, pid, plan))
    checks = ok(client.get(f"{V}/properties/{pid}/checks?lang={lang}", headers=user))
    assert "balcony" in checks["no_rule_rooms"] and checks["silent_rooms"] == [] and checks["silent_trees"] == []
    assert all("room_indices" in r for r in checks["results"])
    assert {"app.entrance.measure_again", "bs53.water.center"} <= {r["rule_id"] for r in checks["results"]}
    overlay = ok(client.get(f"{V}/properties/{pid}/mandala?lang={lang}", headers=user))
    assert overlay["entrance_unclear"] and overlay["entrance_unclear_text"] and overlay["entrance_cell"] is None
    sums = ok(client.post(f"{V}/ayadi?lang={lang}", json={"length": 16, "breadth": 24}, headers=user))
    assert sums["length_shorter"] and sums["length_text"]
    with db.session() as s:
        row = s.get(v.VastuProperty, pid)
        data = report.report_data(s, s.get(db.User, row.user_id), row, lang, None)
    page = report.render_html(data, lang)
    assert i18n.t("vastuRoom_balcony", lang) in data["unjudged"][0] and str(escape(data["unjudged"][0])) in page
    assert len(data["citations"]) == len({json.dumps(c, sort_keys=True) for c in data["citations"]})


@needs_engine
@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_the_report_text(client, user, monkeypatch, lang):
    from backend.app.vastu import report, routes

    with db.session() as s:
        s.merge(db.Place(id=1, name="Pune", name_mr="पुणे", name_hi="पुणे", state="", country="IN",
                         latitude=18.52, longitude=73.86))  # fmt: skip
        s.flush()
        s.merge(db.PlaceName(name_norm="pune", place_id=1))
        s.commit()
    pid = new_property(client, user, owner_profile_id=owner_profile(client, user), floor=0, name="O'Neil & Co")
    plan = {**HOUSE, "rooms": [*HOUSE["rooms"], room("toilet", 22, 0, 28, 6)]}
    ok(save_plan(client, user, pid, plan))
    flags(muhurta=False)
    monkeypatch.setattr(routes, "muhurta_of", lambda *a, **k: pytest.fail("muhurta is off"))
    with db.session() as s:
        row = s.get(v.VastuProperty, pid)
        me = s.get(db.User, row.user_id)
        data = report.report_data(s, me, row, lang, None)
    page = report.render_html(data, lang)
    body = page[page.index("<body>") :]
    style = page[page.index("<style>") : page.index("</style>")]
    assert 'content: "O\'Neil & Co"' in style and "&#" not in style and "&amp;" not in style
    assert f'content: "{i18n.t("vastuRptTitle", lang)}"' in style
    assert not re.search(r"\b(bs\d+|mm\d+|ss\d+|trad)\.", body) and "OPEN_QUESTIONS" not in body
    assert i18n.t("vastuRptMuhurta", lang) not in body
    for key in ("vastuRptFormulaNote", "vastuRptClosing", "vastuGroundFloor"):
        assert i18n.t(key, lang) in body, key
    assert data["property"]["place_name"] == ("Pune" if lang == "en" else "पुणे")
    counts, plain = data["summary"]["counts"], data["ayadi_counts"]
    assert plain["needs_attention"] and counts["needs_attention"] >= plain["needs_attention"]
    found = sum(len(rows) for rows in data["results"].values())
    assert sum(counts[b] for b in report.BANDS) == found + sum(plain.values())
    assert i18n.num(data["ayadi"]["base"]["length"], lang) in body and str(escape(data["ayadi_step"])) in body


@needs_engine
@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_the_drawing_uses_short_names_that_do_not_overlap(lang):
    from backend.app.vastu import report, routes

    for plan in (HOUSE, FLAT, PLOT, SHOP):
        svg = report.plan_svg(plan, routes.overlay(plan, 81, lang), lang)
        boxes = []
        for x, y, size, value in re.findall(
                r'<text x="([-\d.]+)" y="([-\d.]+)" class="(?:deity|roomname)" style="font-size:([\d.]+)px" '
                r'text-anchor="middle">([^<]*)</text>', svg):  # fmt: skip
            assert "(" not in value
            x, y, size = float(x), float(y), float(size)
            wide = sum(unicodedata.category(c) != "Mn" for c in value) * size * 0.6
            boxes.append((x - wide / 2, y - size * 0.8, x + wide / 2, y + size * 0.1, value))
        assert len(boxes) > 20
        deity = [b for b in boxes if b[4] not in {i18n.t(f"vastuRoom_{r['type']}", lang)
                                                  for r in plan.get("rooms", [])}]  # fmt: skip
        for i, a in enumerate(deity):
            for b in deity[i + 1 :]:
                assert a[2] <= b[0] or a[0] >= b[2] or a[3] <= b[1] or a[1] >= b[3], (a, b)


def test_a_crossing_outline_and_an_unknown_tree_are_refused(client, user):
    pid = new_property(client, user)
    for plan in (
        HOUSE | {"outline": [[0, 0], [30, 40], [30, 0], [0, 40]]},
        HOUSE | {"trees": [{"species": "mango_x", "point": [1, 1]}]},
    ):
        reply = client.put(f"{V}/properties/{pid}/plans/0", json={"version": 0, "plan": plan}, headers=user)
        assert reply.status_code == 422, reply.text
