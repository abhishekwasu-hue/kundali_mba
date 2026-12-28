# ruff: noqa: F811 - fixtures imported from the other test files are parameter names here
"""PROMPT 17: regressions from the reviews (money, privacy, moderation, flags, blocks)."""

import io
import json
import zipfile
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import MetaData, create_engine, select, text

from backend.app import config, db, notify, privacy
from backend.app.booking import service
from backend.app.booking.models import BookingProof, ServiceBooking
from backend.app.consult import models as c
from backend.app.db import now
from backend.app.money import models as m
from backend.app.partners.models import MarketplaceEvent, ServicePartner
from backend.app.security import encrypt, new_id
from backend.app.store.models import StoreOrder
from backend.app.trust import guard
from backend.app.trust.models import WellbeingHold
from backend.tests.test_money import admin, client, key, profile, sign_in, uid, user  # noqa: F401
from backend.tests.test_p17_booking import (  # noqa: F401
    ADDRESS,
    ADMIN,
    API,
    DAKSHINA,
    JPEG,
    RITE,
    act,
    astrologer,
    book,
    change,
    clock,
    earning,
    flag,
    get,
    healthy,
    paid,
    pandit,
    platform_fee,
    refunds,
    row,
    setup,
    started,
)
from engine import namakshar


def finance_refund(client, admin, ident, amount=None):
    body = {"reason": "half done"} | ({"amount_paise": amount} if amount else {})
    reply = client.post(f"{ADMIN}/{ident}/refund", json=body, headers={**admin, **key()})
    assert reply.status_code == 200, reply.text


def accepted(client, user, pandit, total=DAKSHINA, **over):
    headers, partner_id = pandit()
    ident = paid(client, user, partner_id, total, **over)
    act(client, headers, ident, "accept")
    return headers, partner_id, ident


def test_a_refund_made_before_the_work_is_taken_from_the_partners_share(client, user, admin, pandit):
    headers, _, ident = accepted(client, user, pandit)
    finance_refund(client, admin, ident, DAKSHINA // 2)
    started(ident)
    act(client, headers, ident, "done")
    act(client, user, ident, "confirm", json={})
    found = earning(ident)
    assert (found.net_paise, found.reversed_paise) == (70000, 35000)
    healthy()


def test_the_late_refund_itself_takes_nothing_from_the_kept_fee(client, user, pandit, monkeypatch):
    platform_fee(monkeypatch, bps=0, late=2000, free_hours=1000)
    _, _, ident = accepted(client, user, pandit)
    act(client, user, ident, "cancel")
    with db.session() as s:
        payment = s.scalar(select(m.Payment))
        service.sync(s, payment, payment.target_id)
        s.commit()
    assert (earning(ident).net_paise, earning(ident).reversed_paise) == (14000, 0)
    healthy()


def test_no_refund_by_cancelling_once_it_has_started(client, user, pandit):
    _, _, ident = accepted(client, user, pandit)
    started(ident)
    assert get(client, user, ident)["cancel_refund_paise"] == 0
    act(client, user, ident, "cancel", 409)
    assert act(client, user, ident, "confirm", json={"ok": False})["status"] == "disputed"
    assert refunds(ident) == []


def test_the_platforms_late_cancel_credit_is_capped(client, user, pandit, monkeypatch):
    platform_fee(monkeypatch, bps=0, late=8000, free_hours=1000)
    headers, _, ident = accepted(client, user, pandit)
    act(client, headers, ident, "cancel")
    assert client.get("/api/v1/me/wallet", headers=user).json()["balance_paise"] == 50000


def test_ratings_are_filtered_and_published_only_after_a_moderator(client, user, admin, pandit):
    headers, partner_id, ident = accepted(client, user, pandit)
    started(ident)
    act(client, headers, ident, "done")
    act(client, user, ident, "confirm", json={})
    act(client, user, ident, "rating", 422, json={"stars": 1, "text": "call me on 9876543210"})
    assert act(client, user, ident, "rating", json={"stars": 4, "text": "good"})["rating"]["status"] == "pending"
    assert get(client, headers, ident)["rating"]["text"] == ""
    flag("area_marketplace")
    with db.session() as s:
        s.get(ServicePartner, partner_id).public_listing = True
        s.commit()
    page = lambda: client.get(f"/api/v1/marketplace/{partner_id}").json()  # noqa: E731
    assert page()["reviews"] == [] and page()["rating_count"] == 0
    queue = client.get("/api/v1/admin/reviews", headers=admin).json()["items"]
    assert [r["id"] for r in queue] == [ident]
    reply = client.post(f"/api/v1/admin/reviews/{ident}", json={"action": "publish"}, headers=admin)
    assert reply.json() == {"status": "published"}
    assert page()["rating_count"] == 1 and [r["text"] for r in page()["reviews"]] == ["good"]
    client.post(f"/api/v1/admin/reviews/{ident}", json={"action": "reject"}, headers=admin)
    assert page()["reviews"] == [] and page()["rating_count"] == 0


def test_in_person_needs_a_person_and_their_hours(client, user, admin, monkeypatch):
    flag()
    _, partner_id, astro_id = astrologer(client, monkeypatch, admin)
    with db.session() as s:
        s.get(c.Astrologer, astro_id).is_ai = True
        s.commit()
    body = {"kind": "in_person", "rite_key": "", "address": ADDRESS}
    book(client, user, partner_id, 50000, expect=404, **body)
    with db.session() as s:
        s.get(c.Astrologer, astro_id).is_ai = False
        for slot in s.scalars(select(c.AvailabilitySlot)):
            s.delete(slot)
        s.commit()
    assert book(client, user, partner_id, 50000, expect=409, **body)["detail"] == "partnerNotAvailable"


def test_a_block_stops_bookings(client, user, pandit):
    headers, partner_id = pandit()
    with db.session() as s:
        s.add(c.Block(user_id=uid(client, headers), blocked_user_id=uid(client, user)))
        s.commit()
    book(client, user, partner_id, expect=404)
    found = client.get(f"{API}/matches", headers=user,
                       params={"rite_key": RITE, "state": "Maharashtra", "district": "Pune"})  # fmt: skip
    assert found.json()["items"] == []


def test_a_proof_that_was_never_marked_done_is_looked_at_and_is_encrypted(client, user, pandit):
    headers, _, ident = accepted(client, user, pandit, mode="online")
    started(ident)
    reply = client.post(f"{API}/{ident}/proof", content=JPEG, headers={**headers, "content-type": "image/jpeg"})
    assert reply.status_code == 200, reply.text
    with db.session() as s:
        stored = s.scalar(select(BookingProof))
    assert JPEG not in Path(stored.path).read_bytes()
    served = client.get(f"{API}/{ident}/proof/{stored.id}", headers=user)
    assert served.content == JPEG and served.headers["content-type"] == "image/jpeg"
    change(ident, status="accepted", start_at=now() - timedelta(days=5))
    with db.session() as s:
        service.run_due(s, clock())
    assert row(ident).status == "disputed" and refunds(ident) == []


def test_a_staff_refund_that_did_not_happen_leaves_the_booking_for_staff(client, user, pandit):
    from backend.app.store import orders

    _, _, ident = accepted(client, user, pandit)
    change(ident, status="refunded")
    with db.session() as s:
        order = s.get(StoreOrder, s.get(ServiceBooking, ident).order_id)
        order.status = "refunded"
        payment = s.scalar(select(m.Payment))
        orders.unrefunded(s, payment)
        s.commit()
        assert s.get(StoreOrder, order.id).status == "paid"
    assert row(ident).status == "disputed"


def test_a_held_message_of_the_astrologer_is_not_in_the_customers_export(client, user, monkeypatch):
    astro = sign_in(client, monkeypatch, "astro@example.com")
    me, them = uid(client, user), uid(client, astro)
    with db.session() as s:
        a = c.Astrologer(id=new_id(), user_id=them, display_name="Astro", skills=",vedic,", status="approved")
        s.add(a)
        session = c.ConsultSession(id=new_id(), user_id=me, astrologer_id=a.id, state="ended")
        s.add(session)
        for seq, (sender, held, said) in enumerate([("astrologer", True, "HIDDEN"), ("astrologer", False, "SHOWN"),
                                                    ("user", True, "MINE")], 1):  # fmt: skip
            s.add(c.Message(id=new_id(), user_id=me, session_id=session.id, seq=seq, sender=sender,
                            client_id=new_id(), body_enc=encrypt(said), held=held))  # fmt: skip
        s.commit()
        data = zipfile.ZipFile(io.BytesIO(privacy.build_zip(s, me))).read("data.json").decode()
    assert "SHOWN" in data and "MINE" in data and "HIDDEN" not in data
    assert json.loads(data)["messages"]


def test_marketplace_counts_only_real_places_and_only_so_often(client, monkeypatch):
    from backend.app.partners import marketplace

    flag("area_marketplace")
    with db.session() as s:
        s.add(db.Place(id=1, name="Pune", district="Pune", state="Maharashtra", country="IN", latitude=18.5,
                       longitude=73.8, population=1))  # fmt: skip
        s.commit()
    monkeypatch.setattr(marketplace, "EVENTS_PER_HOUR", 2)
    client.get("/api/v1/marketplace", params={"state": "x", "district": "<spam>"})
    for _ in range(3):
        assert client.get("/api/v1/marketplace", params={"district": "Pune"}).status_code == 200
    with db.session() as s:
        rows = s.scalars(select(MarketplaceEvent)).all()
    assert {(r.district, r.count) for r in rows} == {("Pune", 2)}


def test_no_puja_or_purohit_is_suggested_in_a_quiet_period(client, user, pandit):
    headers, partner_id = pandit()
    flag("area_marketplace")
    with db.session() as s:
        s.get(ServicePartner, partner_id).public_listing = True
        s.add(WellbeingHold(user_id=uid(client, user), quiet_until=now() + timedelta(days=1)))
        s.commit()
    params = {"rite_key": RITE, "state": "Maharashtra", "district": "Pune"}
    assert client.get(f"{API}/matches", params=params, headers=user).json()["items"] == []
    assert client.get("/api/v1/marketplace", headers=user).json()["items"] == []
    one = client.get(f"/api/v1/marketplace/{partner_id}", headers=user).json()
    assert one["rites"] == [] and one["roles"] == []
    assert len(client.get("/api/v1/marketplace").json()["items"]) == 1  # nobody else is affected


def test_with_the_flags_off_the_new_surfaces_are_not_there(client, user):
    for path in ("/api/v1/intro", "/api/v1/rites", "/api/v1/trust/safety-note"):
        assert client.get(path, headers=user).status_code == 404, path
    for path, body in (("intro", {"opt_in": True}), ("in-person", {"inperson_paise": None})):
        reply = client.put(f"/api/v1/astrologer/{path}", json=body, headers=user)
        assert reply.json()["detail"] == "featureOff", path


def test_only_one_profile_counts_as_the_holder(client, user):
    from backend.app.family.service import consented

    me = uid(client, user)
    with db.session() as s:
        for number in (1, 2):
            s.add(db.Profile(id=f"p{number}", user_id=me, data_enc=encrypt({}), relation="self",
                             created_at=now() - timedelta(days=3 - number)))  # fmt: skip
        s.commit()
        assert consented(s, s.get(db.Profile, "p1")) and not consented(s, s.get(db.Profile, "p2"))


def test_summaries_and_replies_pass_the_partner_screen(client, user, admin, monkeypatch):
    from backend.tests.test_consult import onboard

    astro, astro_id = onboard(client, monkeypatch, admin)
    with db.session() as s:
        session = c.ConsultSession(id=new_id(), user_id=uid(client, user), astrologer_id=astro_id, state="ended",
                                   started_at=now(), ended_at=now())  # fmt: skip
        s.add(session)
        review = c.Review(id=new_id(), session_id=session.id, user_id=session.user_id, astrologer_id=astro_id,
                          stars=4, status="published")  # fmt: skip
        s.add(review)
        s.commit()
        ids = session.id, review.id
    threat = {"text": "Without the puja you will lose everything"}
    for path in (f"sessions/{ids[0]}/summary", f"reviews/{ids[1]}/reply"):
        reply = client.post(f"/api/v1/{path}", json=threat, headers=astro)
        assert (reply.status_code, reply.json()["detail"]) == (422, "contentNotAllowed"), reply.text


@pytest.mark.parametrize("text", [
    "पूजेवर पैसे खर्च करण्याची गरज नाही", "रत्न विकत घेऊ नका, पैसे घालवू नका", "पूजा केली नाही तरी काही वाईट होणार नाही",
    "पूजा पर पैसे खर्च करने की ज़रूरत नहीं", "पूजा न करने पर कुछ भी बुरा नहीं होगा",
    "There is no need to pay for a puja.", "Nothing terrible will happen if you don't do the ritual.",
    "You don't need to spend money; a gemstone is not necessary.",
])  # fmt: skip
def test_honest_advice_against_spending_is_delivered(client, user, text):
    with db.session() as s:
        assert guard.screen_partner_text(s, "none", text).hold == ()


@pytest.mark.parametrize("text", [
    "पूजा केली नाही तर अनर्थ होईल", "something terrible will happen if you don't",
    "इस रत्न के बिना आपका नुकसान होगा", "घाबरायची गरज नाही, मी पूजा करून देतो",
    "No need to worry, I can arrange the puja",
])  # fmt: skip
def test_threats_and_offers_are_still_held(client, user, text):
    with db.session() as s:
        assert guard.screen_partner_text(s, "none", text).hold


@pytest.mark.parametrize("text", [
    "मुझे मर जाना है", "mala jagaychi iccha nahi", "life is not worth living", "मला जगण्याची इच्छा नाही",
])  # fmt: skip
def test_more_words_of_distress(text):
    assert guard.is_distress(text)


def test_migration_0022_turns_every_astrologer_into_a_partner_with_a_role(tmp_path, monkeypatch):
    url = f"sqlite:///{tmp_path}/migrated.db"
    monkeypatch.setenv("DATABASE_URL", url)
    config.get_settings.cache_clear()
    alembic = Config(str(Path(__file__).resolve().parents[2] / "alembic.ini"))
    command.upgrade(alembic, "0021")
    engine = create_engine(url)
    meta = MetaData()
    meta.reflect(engine)

    def put(table: str, **values) -> None:
        columns = meta.tables[table].columns
        filler = {str: "", int: 0, bool: False, datetime: datetime(2026, 1, 1)}
        for column in columns:
            if column.name not in values and not column.nullable and column.server_default is None:
                values[column.name] = filler[column.type.python_type]
        with engine.begin() as connection:
            connection.execute(meta.tables[table].insert().values(**values))

    put("astrologers", id="a1", user_id="u1", display_name="Joshi", languages=",mr,", experience_years=12,
        kyc_status="verified", status="approved", commission_bps=2500, rating_sum=9, rating_count=2,
        public_listing=True, skills=",vedic,")  # fmt: skip
    put("astrologer_applications", id="x1", astrologer_id="a1", user_id="u1", agreement_version="1",
        agreed_at=datetime(2026, 2, 3))  # fmt: skip
    command.upgrade(alembic, "head")
    with engine.connect() as connection:
        partner = connection.execute(text("SELECT * FROM service_partners")).mappings().one()
        role = connection.execute(text("SELECT * FROM partner_roles")).mappings().one()
        astro = connection.execute(text("SELECT partner_id, skills FROM astrologers")).mappings().one()
    engine.dispose()
    config.get_settings.cache_clear()
    assert (partner["id"], partner["user_id"], partner["display_name"], partner["experience_years"],
            partner["kyc_status"], partner["agreement_version"]) == ("a1", "u1", "Joshi", 12, "verified", "1")
    assert (role["partner_id"], role["role"], role["status"], role["commission_bps"], role["rating_sum"],
            role["rating_count"]) == ("a1", "astrologer", "approved", 2500, 9, 2)
    assert (astro["partner_id"], astro["skills"]) == ("a1", ",vedic,")


# the avakahada chakra as printed: four syllables for each of the 27 nakshatras, Ashwini first
CHAKRA = [
    "चू चे चो ला", "ली लू ले लो", "अ ई उ ए", "ओ वा वी वू", "वे वो का की", "कू घ ङ छ", "के को हा ही", "हू हे हो डा",
    "डी डू डे डो", "मा मी मू मे", "मो टा टी टू", "टे टो पा पी", "पू ष ण ठ", "पे पो रा री", "रू रे रो ता",
    "ती तू ते तो", "ना नी नू ने", "नो या यी यू", "ये यो भा भी", "भू धा फा ढा", "भे भो जा जी", "खी खू खे खो",
    "गा गी गू गे", "गो सा सी सू", "से सो दा दी", "दू थ झ ञ", "दे दो चा ची",
]  # fmt: skip


@pytest.mark.parametrize("nakshatra,pada", [(n, p) for n in range(27) for p in range(1, 5)])
def test_every_pada_has_its_syllable(nakshatra, pada):
    assert namakshar.syllable(nakshatra, pada) == CHAKRA[nakshatra].split()[pada - 1]


def test_the_shraddha_mail_has_a_link_to_book(client, monkeypatch):
    monkeypatch.setenv("PUBLIC_BASE_URL", "https://example.test/")
    config.get_settings.cache_clear()
    params = {"on": "2027-02-01", "rite_key": "shraddha"}
    text = notify.body_of("alerts", "shraddhaReminder", params, "en")
    assert "https://example.test/#/rites/shraddha/book" in text
    assert "rites" not in notify.body_of("alerts", "shraddhaReminder", params | {"rite_key": None}, "en")
    config.get_settings.cache_clear()


def test_the_public_site_lists_the_districts_with_partners(client, pandit):
    from backend.app.partners.models import PartnerArea

    _, partner_id = pandit()
    for name in ("public_site", "area_marketplace"):
        flag(name)
    with db.session() as s:
        person = s.get(ServicePartner, partner_id)
        person.public_listing = True
        s.add(PartnerArea(partner_id=partner_id, role="purohit", state="Maharashtra", district="Pune",
                          user_id=person.user_id))  # fmt: skip
        s.commit()
    page = client.get("/en/nearby")
    assert page.status_code == 200 and '/en/purohits/pune"' in page.text and "Nobody yet." in page.text
    assert '/en/nearby"' in client.get("/en/join").text or '/en/nearby"' in page.text


def test_a_purohit_sees_the_demand_on_muhurta_days(client, pandit, monkeypatch):
    from types import SimpleNamespace

    from backend.app.partners import registration
    from backend.app.partners.models import PartnerArea, PurohitProfile

    headers, partner_id = pandit()
    flag("partner_signup")
    day = (now() + timedelta(days=5)).date()
    monkeypatch.setattr(registration.rites, "catalogue", lambda db: [
        {"key": RITE, "needs_muhurta": True, "muhurta_activity": "griha_pravesh"}])
    monkeypatch.setattr(registration, "muhurta_search",
                        lambda *a: SimpleNamespace(windows=[SimpleNamespace(date=day)]))  # fmt: skip
    with db.session() as s:
        person = s.get(ServicePartner, partner_id)
        s.add(PurohitProfile(partner_id=partner_id, user_id=person.user_id, latitude=18.5, longitude=73.8))
        s.add(PartnerArea(partner_id=partner_id, role="purohit", state="Maharashtra", district="Pune",
                          user_id=person.user_id))  # fmt: skip
        s.add(ServiceBooking(id="b1", user_id="u1", partner_id="other", mode="home", lang="mr", status="offered",
                             district="Pune", start_at=datetime.combine(day, datetime.min.time())))  # fmt: skip
        for i, gone in enumerate(("cancelled", "refunded", "awaiting_payment")):
            s.add(ServiceBooking(id=f"gone{i}", user_id="u1", partner_id="other", mode="home", lang="mr", status=gone,
                                 district="Pune", start_at=datetime.combine(day, datetime.min.time())))  # fmt: skip
        s.commit()
    found = client.get("/api/v1/partners/me/demand", headers=headers).json()
    assert found["items"] == [{"date": day.isoformat(), "rites": [RITE], "bookings": 1}]


def test_a_costly_remedy_note_promises_practices_only_when_there_are_some(client):
    from backend.app.trust import second_opinion

    notes = second_opinion.check(None, "Buy an expensive stone to fix it.", "en", datetime(2027, 1, 1).date())[1]
    assert "free practices" not in notes[0]


def test_the_edges_of_a_booking_that_nothing_must_happen_to(client, user, pandit):
    headers, partner_id, ident = accepted(client, user, pandit)
    with db.session() as s:
        found = s.get(ServiceBooking, ident)
        service.on_unrefunded(s, found.order_id)  # it was never refunded
        assert found.status == "accepted"
        # a visit of a partner who is no astrologer any more earns nothing yet
        found.kind = "in_person"
        assert service.accrue(s, found, now()) is False
        # a moderator says the same twice, and a role the partner no longer has is not counted
        from backend.app.booking.models import BookingRating

        rating = BookingRating(booking_id=ident, partner_id=partner_id, user_id=found.user_id, stars=4,
                               role="astrologer")  # fmt: skip
        s.add(rating)
        s.flush()
        service.moderate_rating(s, rating, "pending")
        service.moderate_rating(s, rating, "published")
        assert rating.status == "published"


@pytest.mark.parametrize("text", [
    "Nothing bad will happen if you do the puja but without it you will die",
    "Don't buy it in the market I will arrange the sapphire for ₹5000",
    "बाहेर रत्न घेऊ नका मी ५००० रुपयांत पाठवतो",
    "महंगा रत्न बाजार से मत खरीदें मैं 5000 रुपये में भेज दूंगा",
    "Nothing bad will happen if you wear the sapphire, it costs 5000",
    "उपाय केला नाही तर काही चांगलं होणार नाही, अपघात होईल",
])  # fmt: skip
def test_a_negation_does_not_hide_the_offer_or_threat_beside_it(client, user, text):
    with db.session() as s:
        assert guard.screen_partner_text(s, "none", text).hold


@pytest.mark.parametrize("text,distress", [
    ("जीने की कोई इच्छा नहीं", True), ("mujhe jeene ki iccha nahi", True), ("life is not worth living", True),
    ("there is no point living anymore", True), ("मला जगायची इच्छा नाही असे नाही", False),
    ("is this property not worth living in?", False),
    ("there is no point living in Pune if the job is in Mumbai", False),
])  # fmt: skip
def test_distress_is_neither_missed_nor_seen_where_it_is_not(text, distress):
    assert guard.is_distress(text) is distress


def test_a_quiet_search_is_not_counted_as_an_unserved_district(client, user):
    flag("area_marketplace")
    with db.session() as s:
        s.add(db.Place(id=1, name="Pune", district="Pune", state="Maharashtra", country="IN", latitude=18.5,
                       longitude=73.8, population=1))  # fmt: skip
        s.add(WellbeingHold(user_id=uid(client, user), quiet_until=now() + timedelta(days=1)))
        s.commit()
    assert client.get("/api/v1/marketplace", params={"district": "Pune"}, headers=user).status_code == 200
    with db.session() as s:
        assert s.scalars(select(MarketplaceEvent)).all() == []


def test_the_counsellor_is_offered_only_where_the_profile_opens(client, user, pandit, monkeypatch):
    _, partner_id = pandit()
    flag("wellbeing_referral")
    monkeypatch.setitem(guard.wellbeing_config(), "counsellor_partner_id", partner_id)

    def offered():
        return client.get("/api/v1/trust/wellbeing-card", headers=user).json()["counsellor"]

    with db.session() as s:
        s.get(ServicePartner, partner_id).public_listing = True
        s.commit()
    assert offered() is None  # the marketplace is off
    flag("area_marketplace")
    assert offered() == {"partner_id": partner_id}
    assert client.get(f"/api/v1/marketplace/{partner_id}", headers=user).status_code == 200


def test_the_store_offers_nothing_in_a_quiet_period(client, user):
    from backend.app.store.models import StoreItem

    flag("store")
    with db.session() as s:
        s.add(StoreItem(id="i1", kind="physical", names=json.dumps({"mr": "रत्न"}), about="{}", price_paise=100,
                        stock=5, active=True))  # fmt: skip
        s.commit()

    def listed(headers):
        return client.get("/api/v1/store/items?lang=mr", headers=headers).json()["items"]

    assert len(listed(user)) == 1
    with db.session() as s:
        s.add(WellbeingHold(user_id=uid(client, user), quiet_until=now() + timedelta(days=1)))
        s.commit()
    assert listed(user) == [] and len(listed({})) == 1


@pytest.mark.parametrize("text,distress", [
    ("मुझे जीना नहीं है", True), ("अब जीने का कोई मतलब नहीं", True), ("I can't live anymore", True),
    ("sab khatam karna chahta hoon", True), ("I have been cutting myself", True),
    ("जीना नहीं है ऐसा नहीं, बस थकान है", False), ("I can't live anymore in this city", False),
    ("I have been cutting myself some slack", False), ("sab khatam ho gaya, ab khana khate hain", False),
    ("जीने का मतलब क्या है", False),
])  # fmt: skip
def test_further_words_of_distress_and_their_negations(text, distress):
    assert guard.is_distress(text) is distress


@pytest.mark.parametrize("text", [
    "upay nahi kiya to maut ho sakti hai", "puja nahi keli tar apghat hoil",
    "koi zarurat nahi market se lene ki, ratna 5000 rupaye me main bhej dunga",
    "paise ki zarurat nahi abhi, puja main kar dunga", "kuch bura nahi hoga, par baad me maut ho sakti hai",
])  # fmt: skip
def test_romanised_threats_and_offers_are_held(client, user, text):
    with db.session() as s:
        assert guard.screen_partner_text(s, "none", text).hold


@pytest.mark.parametrize("text", [
    "puja par paise kharch karne ki koi zarurat nahi", "ratna ghenyachi garaj nahi, paise deu naka",
    "kuch bura nahi hoga, chinta mat kijiye", "apghat honar nahi, kalji karu naka",
    "ratna ke paise mat dijiye",
])  # fmt: skip
def test_romanised_honest_advice_is_delivered(client, user, text):
    with db.session() as s:
        assert guard.screen_partner_text(s, "none", text).hold == ()
