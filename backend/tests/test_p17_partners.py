# ruff: noqa: F811 - fixtures imported from the money and consult tests
"""PROMPT 17 part "partners": registration, roles, approval per role, marketplace, /join, district pages."""

from datetime import datetime, timedelta

import pytest
from sqlalchemy import select

from backend.app import db, privacy
from backend.app.booking import service as booking
from backend.app.partners import models as p
from backend.app.partners import rites
from backend.app.partners import service as partners
from backend.app.store.models import PujaPartner
from backend.tests.test_consult import API, ok, onboard, quiet_ticker, refused  # noqa: F401
from backend.tests.test_money import admin, client, sign_in, uid, user  # noqa: F401
from engine import muhurta

ME = f"{API}/partners/me"
STAFF = f"{API}/admin/service-partners"
PUNE = {"state": "Maharashtra", "district": "Pune", "taluka": ""}
BANK = {"account_name": "Guruji Kulkarni", "account_number": "123456789012", "ifsc": "SBIN0001234"}
FLAGS = ("partner_signup", "area_marketplace", "public_site", "purohit_booking")
# Monday 2027-01-11, 10:00 IST
MONDAY = datetime(2027, 1, 11, 4, 30)


@pytest.fixture
def on(client, tmp_path, monkeypatch):
    with db.session() as s:
        for name in FLAGS:
            s.add(db.FeatureFlag(name=name, enabled=True))
        for number, (name, district) in enumerate([("Pune", "Pune"), ("Baramati", "Pune"), ("Nashik", "Nashik")]):
            s.add(db.Place(id=900 + number, name=name, district=district, state="Maharashtra", country="IN",
                           latitude=18.5 + number / 2, longitude=73.8, population=1000 - number))  # fmt: skip
        s.commit()
    return client


def purohit(client, monkeypatch, address="guruji@example.com", name="गुरुजी कुलकर्णी", areas=None, listed=True,
            **profile):  # fmt: skip
    """A registered purohit, not yet checked."""
    headers = sign_in(client, monkeypatch, address)
    ok(client.put(ME, json={"display_name": name, "languages": ["mr"], "experience_years": 20,
                            "public_listing": listed, "agreement": {"version": "1", "accept": True},
                            "bank": BANK}, headers=headers))  # fmt: skip
    body = {"traditions": ["rigvedi"], "home_radius_km": 30, "online_sankalp": True} | profile
    ok(client.post(f"{ME}/roles/purohit", json=body, headers=headers))
    ok(client.put(f"{ME}/areas/purohit", json={"items": areas or [PUNE]}, headers=headers))
    rite = {"rite_key": "satyanarayan_puja", "dakshina_paise": 110000, "travel_paise": 10000}
    ok(client.put(f"{ME}/rites", json={"items": [rite]}, headers=headers))
    hours = [{"weekday": 0, "start": "08:00", "end": "14:00"}]
    ok(client.put(f"{ME}/hours", json={"hours": hours, "blocked_dates": ["2027-01-18"]}, headers=headers))
    refs = [{"name": "Trustee One", "phone": "9800000001", "relation": "temple trust"},
            {"name": "Client Two", "phone": "9800000002", "relation": "regular client"}]  # fmt: skip
    mine = ok(client.put(f"{ME}/references", json={"items": refs}, headers=headers))
    return headers, mine["id"]


def check(client, admin, partner_id):
    """Staff: verify the bank account and record one positive reference."""
    bank = ok(client.get(f"{STAFF}/{partner_id}/bank", headers=admin))
    ok(client.post(f"{STAFF}/{partner_id}/kyc", json={"version": bank["version"]}, headers=admin))
    ref = ok(client.get(f"{STAFF}/{partner_id}", headers=admin))["references"][0]
    ok(client.post(f"{STAFF}/references/{ref['id']}", json={"outcome": "positive", "notes": "spoke well"},
                   headers=admin))  # fmt: skip


def decide(client, admin, partner_id, action, role="purohit", status=200):
    reply = client.post(f"{STAFF}/{partner_id}/roles/{role}/decision",
                        json={"action": action, "reason": "checked"}, headers=admin)  # fmt: skip
    return ok(reply, status) if status == 200 else reply


def approved(client, monkeypatch, admin, **kwargs):
    headers, partner_id = purohit(client, monkeypatch, **kwargs)
    check(client, admin, partner_id)
    decide(client, admin, partner_id, "approve")
    return headers, partner_id


def match(mode="home", start=MONDAY, **changes):
    args = {"state": "Maharashtra", "district": "Pune", "taluka": "", "lang": "mr"} | changes
    with db.session() as s:
        return partners.match_purohits(s, "satyanarayan_puja", start_at=start, mode=mode, **args)


def test_flags_off(client, user):
    for path in (ME, f"{API}/partners/join-info", f"{API}/marketplace"):
        refused(client.get(path, headers=user), 404, "featureOff")


def test_catalogue_is_complete(on):
    keys = {r["key"] for r in ok(on.get(f"{API}/rites?lang=en"))["items"]}
    assert {"satyanarayan_puja", "shraddha", "namakaran", "griha_pravesh"} <= keys
    with db.session() as s:
        for row in rites.catalogue(s):
            assert all(row[f][lang].strip() for f in ("names", "description") for lang in ("mr", "hi", "en"))
            assert 0 < row["min_paise"] <= row["max_paise"]
            assert set(row["places"]) <= {"home", "temple", "online-sankalp"}
            assert row["needs_muhurta"] == bool(row["muhurta_activity"])
            if row["muhurta_activity"]:
                assert muhurta.kind_rule(row["muhurta_activity"])
            for item in row["family_samagri"] + row["purohit_samagri"]:
                assert item in rites.samagri_names()


def test_registration_saves_progress_and_checks_input(on, monkeypatch, admin):
    me = sign_in(on, monkeypatch, "a@example.com")
    assert ok(on.get(ME, headers=me)) == {"exists": False}
    first = ok(on.put(ME, json={"display_name": "Guru", "progress": {"step": 2}}, headers=me))
    assert first["progress"] == {"step": 2} and len(first["referral_code"]) == 8 and not first["roles"]
    assert ok(on.get(ME, headers=me))["progress"] == {"step": 2}
    refused(on.put(ME, json={"display_name": "Call 9876543210"}, headers=me), 422, "contentNotAllowed")
    refused(on.post(f"{ME}/roles/astrologer", headers=me), 409, "astrologerApplicationNeeded")
    other = sign_in(on, monkeypatch, "b@example.com")
    refused(on.put(ME, json={"referred_by_code": "NOPE"}, headers=other), 422, "badReferralCode")
    ok(on.put(ME, json={"referred_by_code": first["referral_code"].lower()}, headers=other))
    with db.session() as s:
        assert partners.partner_of(s, uid(on, other)).referred_by == first["id"]
    headers, _ = purohit(on, monkeypatch)
    bad_area = {"items": [{"state": "Maharashtra", "district": "Nowhere"}]}
    refused(on.put(f"{ME}/areas/purohit", json=bad_area, headers=headers), 422, "badArea")
    cheap = {"items": [{"rite_key": "satyanarayan_puja", "dakshina_paise": 1}]}
    refused(on.put(f"{ME}/rites", json=cheap, headers=headers), 422, "rateOutOfRange")
    refused(on.put(f"{ME}/rites", json={"items": [{"rite_key": "x", "dakshina_paise": 100}]}, headers=headers),
            422, "badRite")  # fmt: skip
    assert ok(on.get(f"{ME}/dashboard", headers=headers))["commission_bps"]["rite"] == 3000


def test_purohit_approval_needs_kyc_and_a_reference(on, monkeypatch, admin):
    headers, partner_id = purohit(on, monkeypatch)
    refused(decide(on, admin, partner_id, "approve", status=409), 409, "approvalIncomplete")
    assert decide(on, admin, partner_id, "approve", status=409).status_code == 409
    check(on, admin, partner_id)
    assert match() == []  # not approved yet
    assert decide(on, admin, partner_id, "approve")["status"] == "approved"
    with db.session() as s:
        paid = partners.puja_partner(s, partner_id)
        assert (paid.kind, paid.active, paid.commission_bps) == ("pandit", True, 3000) and paid.bank_enc
    ok(on.put(f"{STAFF}/{partner_id}/roles/purohit/commission", json={"commission_bps": 1500}, headers=admin))
    with db.session() as s:
        assert partners.commission_bps(s, partner_id, "rite") == 1500
        assert partners.commission_bps(s, partner_id, "session") == 3000
        assert partners.puja_partner(s, partner_id).commission_bps == 1500
    # new bank details wait for staff again, and nothing is paid to them meanwhile
    ok(on.put(ME, json={"bank": BANK | {"account_number": "999999999999"}}, headers=headers))
    with db.session() as s:
        assert partners.puja_partner(s, partner_id).bank_enc == ""
    assert match() == []


def test_both_roles_and_suspension_of_one(on, monkeypatch, admin):
    headers, astrologer_id = onboard(on, monkeypatch, admin, address="both@example.com", online=False)
    mine = ok(on.put(ME, json={"public_listing": True}, headers=headers))
    partner_id = mine["id"]
    assert mine["roles"]["astrologer"]["status"] == "approved" and mine["astrologer"]["id"] == astrologer_id
    ok(on.post(f"{ME}/roles/purohit", json={"traditions": ["other"], "online_sankalp": True}, headers=headers))
    ok(on.put(ME, json={"agreement": {"version": "1", "accept": True}}, headers=headers))
    ok(on.put(f"{ME}/references", json={"items": [{"name": "Guru", "phone": "9800000003", "relation": "guru"}]},
              headers=headers))  # fmt: skip
    ref = ok(on.get(f"{STAFF}/{partner_id}", headers=admin))["references"][0]
    ok(on.post(f"{STAFF}/references/{ref['id']}", json={"outcome": "positive", "notes": "fine"}, headers=admin))
    decide(on, admin, partner_id, "approve")  # identity was checked once, for the astrologer role
    assert decide(on, admin, partner_id, "suspend")["status"] == "suspended"
    with db.session() as s:
        row = partners.partner_of(s, uid(on, headers))
        assert partners.is_approved(row, "astrologer") and not partners.is_approved(row, "purohit")
        assert partners.puja_partner(s, partner_id).active is False
    decide(on, admin, partner_id, "reinstate")
    decide(on, admin, partner_id, "suspend", role="astrologer")
    with db.session() as s:
        row = partners.partner_of(s, uid(on, headers))
        assert partners.is_approved(row, "purohit") and not partners.is_approved(row, "astrologer")
        assert partners.puja_partner(s, partner_id).active is True


def test_match_area_hours_language_and_busy(on, monkeypatch, admin):
    _, near = approved(on, monkeypatch, admin)
    nashik = [{"state": "Maharashtra", "district": "Nashik"}]
    _, far = approved(on, monkeypatch, admin, address="n@example.com", areas=nashik, home_radius_km=0)
    assert [r["partner_id"] for r in match()] == [near]
    assert match()[0]["travel_paise"] == 10000 and match()[0]["distance_km"] is not None
    assert {r["partner_id"] for r in match(mode="online")} == {near, far}
    assert match(mode="online")[0]["travel_paise"] == 0
    assert match(district="Nashik") == []  # no home visits
    assert match(lang="en") == []
    assert match(start=MONDAY + timedelta(days=1)) == []  # no hours on Tuesday
    assert match(start=MONDAY + timedelta(days=7)) == []  # blocked date
    assert match(start=MONDAY + timedelta(hours=3)) == []  # the rite would run past the hours
    monkeypatch.setattr(booking, "busy_partner_ids", lambda *_: {near})
    assert match() == []


def test_marketplace_lists_only_consented_and_no_contact(on, monkeypatch, admin):
    headers, shown = approved(on, monkeypatch, admin)
    _, hidden = approved(on, monkeypatch, admin, address="h@example.com", listed=False)
    reply = on.get(f"{API}/marketplace?district=Pune&state=Maharashtra&role=purohit&rite=satyanarayan_puja")
    assert [i["id"] for i in ok(reply)["items"]] == [shown]
    one = ok(on.get(f"{API}/marketplace/{shown}?lang=en"))
    assert one["badges"] == ["kyc", "references"] and one["rites"][0]["name"] == "Satyanarayan puja"
    for text in (reply.text, on.get(f"{API}/marketplace/{shown}").text):
        assert not any(x in text for x in ("9800000001", "123456789012", "guruji@example.com", "Trustee"))
    assert on.get(f"{API}/marketplace/{hidden}").status_code == 404
    assert ok(on.get(f"{API}/marketplace?district=Nashik"))["items"] == []
    assert ok(on.get(f"{API}/marketplace?district=Pune&max_price=100"))["items"] == []
    report = ok(on.get(f"{STAFF}/report", headers=admin))
    assert {"state": "", "district": "Nashik", "role": "", "searches": 1} in report["unserved"]
    assert any(r["partner_id"] == shown and r["views"] == 2 for r in report["conversion"])
    assert report["partners_per_district"] == [
        {"state": "Maharashtra", "district": "Pune", "role": "purohit", "count": 2}]  # fmt: skip


def test_site_join_and_district_pages(on, monkeypatch, admin):
    for path in ("/mr/join", "/hi/join", "/en/join"):
        page = on.get(path)
        assert page.status_code == 200 and ("30%" in page.text or "३०%" in page.text)
    assert on.get("/join", headers={"accept-language": "hi"}, follow_redirects=False).headers[
        "location"] == "/hi/join"  # fmt: skip
    assert 'href="/en/join"' in on.get("/en").text
    empty = on.get("/en/purohits/nashik")
    assert empty.status_code == 200 and "coming soon" in empty.text and "/en/join" in empty.text
    assert on.get("/en/purohits/atlantis").status_code == 404
    approved(on, monkeypatch, admin)
    approved(on, monkeypatch, admin, address="h@example.com", name="Hidden Person", listed=False)
    page = on.get("/en/purohits/pune")
    assert "गुरुजी कुलकर्णी" in page.text and "Satyanarayan puja" in page.text
    assert "Hidden Person" not in page.text and "9800000001" not in page.text
    assert "गुरुजी" not in on.get("/en/astrologers/pune").text
    sitemap = on.get("/sitemap.xml").text
    assert "/en/purohits/pune" in sitemap and "/en/purohits/nashik" not in sitemap and "/en/join" in sitemap


def test_temple_authorisation_hides_the_name_until_verified(on, monkeypatch, admin, tmp_path):
    headers, partner_id = approved(on, monkeypatch, admin)
    pdf = b"%PDF-1.4 authorisation"
    path = f"{ME}/temple-authorisations?temple_name=Shri Ram Mandir"
    kind = {"Content-Type": "application/pdf"}
    refused(on.post(path, content=b"hello", headers=headers | kind), 415, "uploadBadFile")
    temple = ok(on.post(path, content=pdf, headers=headers | kind), 201)
    item = {"rite_key": "satyanarayan_puja", "dakshina_paise": 110000, "temple_id": temple["id"]}
    refused(on.put(f"{ME}/rites", json={"items": [item]}, headers=headers), 422, "badTemple")
    assert ok(on.get(f"{API}/marketplace/{partner_id}"))["temples"] == []
    assert on.get(f"{STAFF}/temple-authorisations/{temple['id']}/file", headers=admin).content == pdf
    ok(on.post(f"{STAFF}/temple-authorisations/{temple['id']}", json={"action": "verify"}, headers=admin))
    ok(on.put(f"{ME}/rites", json={"items": [item]}, headers=headers))
    assert ok(on.get(f"{API}/marketplace/{partner_id}"))["temples"] == ["Shri Ram Mandir"]
    assert match(mode="temple")[0]["temple_name"] == "Shri Ram Mandir"


def test_rites_editor(on, monkeypatch, admin):
    body = {"min_paise": 100, "max_paise": 200, "active": False}
    path = f"{API}/admin/rites/satyanarayan_puja"
    assert ok(on.put(path, json=body, headers=admin))["overridden"]
    assert "satyanarayan_puja" not in {r["key"] for r in ok(on.get(f"{API}/rites"))["items"]}
    assert on.put(path, json=body | {"min_paise": 300}, headers=admin).status_code == 422


def test_intro_in_person_and_ai_label(on, monkeypatch, admin, user):
    headers, astrologer_id = onboard(on, monkeypatch, admin)
    ok(on.put(f"{API}/astrologer/intro", json={"opt_in": True}, headers=headers))
    refused(on.put(f"{API}/astrologer/in-person", json={"inperson_paise": 50000}, headers=headers),
            422, "officeAddressNeeded")  # fmt: skip
    view = ok(on.put(f"{API}/astrologer/in-person",
                     json={"inperson_paise": 50000, "office_address": "12 Lane, Pune"}, headers=headers))  # fmt: skip
    assert view["has_office_address"]
    card = ok(on.get(f"{API}/astrologers/{astrologer_id}", headers=user))
    assert card["intro"] == {"price_paise": 100, "minutes": 5} and card["inperson_paise"] == 50000
    assert not card["ai"] and "Lane" not in str(card)
    ok(on.put(f"{API}/admin/astrologers/{astrologer_id}/ai", json={"is_ai": True}, headers=admin))
    card = ok(on.get(f"{API}/astrologers/{astrologer_id}", headers=user))
    assert card["ai"] and card["intro"] is None and card["inperson_paise"] is None
    assert ok(on.get(f"{API}/astrologers?intro=true", headers=user))["items"] == []


def test_account_deletion_closes_the_payout_record_and_files(on, monkeypatch, admin):
    headers, partner_id = approved(on, monkeypatch, admin)
    ok(on.post(f"{ME}/temple-authorisations?temple_name=Datta Mandir", content=b"%PDF-1.4 x",
               headers=headers | {"Content-Type": "application/pdf"}), 201)  # fmt: skip
    with db.session() as s:
        person = s.get(db.User, uid(on, headers))
        privacy.delete_account(s, person)
        paid = s.scalar(select(PujaPartner).where(PujaPartner.service_partner_id == partner_id))
        assert (paid.active, paid.bank_enc) == (False, "")
        assert not s.scalars(select(p.TempleAuthorisation)).all()
        assert not s.scalars(select(p.PartnerReference)).all()
        partners.sweep_files(s, -1)
    assert list(partners.documents_dir().glob("*.bin")) == []
