"""PROMPT 17 parts C, D and E: wellbeing referral, chat safety, second opinion and the prediction diary."""

# ruff: noqa: F811 - fixtures imported from test_money are parameter names here
from datetime import date, datetime, timedelta

import pytest
from sqlalchemy import select

from backend.app import db, notify
from backend.app.consult import chat
from backend.app.consult import models as c
from backend.app.security import new_id
from backend.app.trust import guard, second_opinion, service
from backend.app.trust.models import Prediction
from backend.tests.test_money import admin, client, profile, sign_in, uid, user  # noqa: F401 - fixtures
from engine import BirthInput, compute_chart

API = "/api/v1/trust"


def flags_on(*names):
    with db.session() as s:
        for name in names:
            s.merge(db.FeatureFlag(name=name, enabled=True))
        s.commit()


@pytest.mark.parametrize("text", [
    "मला आत्महत्या करावीशी वाटते", "माझं जगावंसं वाटत नाही", "mala jagaych nahi", "मैं ख़ुदकुशी करना चाहता हूँ",
    "अब जीने का मन नहीं करता", "mujhe jeena nahi hai", "I want to die", "I keep thinking about SUICIDE",
])  # fmt: skip
def test_distress_in_three_languages(text):
    assert guard.is_distress(text)


@pytest.mark.parametrize("text", [
    "माझ्या नोकरीबद्दल सांगा", "मेरी शादी कब होगी", "When will my career grow?", "शनीची दशा कशी असेल?",
])  # fmt: skip
def test_ordinary_questions_are_not_distress(text):
    assert not guard.is_distress(text)


def session_between(client, person, astro) -> str:
    with db.session() as s:
        a = c.Astrologer(id=new_id(), user_id=uid(client, astro), display_name="Astro", skills=",vedic,",
                         status="approved")  # fmt: skip
        s.add(a)
        s.flush()
        row = c.ConsultSession(id=new_id(), user_id=uid(client, person), astrologer_id=a.id, state="active")
        s.add(row)
        s.commit()
        return row.id


@pytest.fixture
def talk(client, user, monkeypatch):
    astro = sign_in(client, monkeypatch, "astro@example.com")
    return session_between(client, user, astro), user, astro


def say(session_id, side, text):
    with db.session() as s:
        found = chat.send(s, session_id, side, new_id(), text, datetime(2026, 12, 27, 9))
        s.commit()
        return found


def test_a_match_quiets_marketing_and_remedies(client, talk):
    session_id, person, astro = talk
    assert "care" not in say(session_id, "user", "I want to die")  # the flag is off
    flags_on("wellbeing_referral")
    assert say(session_id, "user", "I want to die")["care"] is True
    user_id = uid(client, person)
    with db.session() as s:
        assert guard.marketing_quiet(s, user_id) and guard.remedies_suppressed(s, user_id, session_id)
        assert not notify._wanted(s, user_id, "offers", None)
        assert service.wellbeing_card(s, uid(client, astro), session_id, "en")["astrologer_note"]
    card = client.get(f"{API}/wellbeing-card?session_id={session_id}&lang=en", headers=person).json()
    assert card["show"] and card["helpline"] == "14416" and card["emergency"] == "112" and card["counsellor"] is None


@pytest.mark.parametrize("text", [
    "ही शांती पूजा करावी लागेल, खर्च ५१०० रुपये", "मुझसे रत्न ले लीजिए", "I can arrange the puja for you",
    "If you do not wear it there may be a serious accident", "यंत्र न करने पर दुर्घटना हो सकती है",
    "पूजा केल्यास बरे, शिवाय घरात मृत्यू होईल",
])  # fmt: skip
def test_selling_and_fear_are_held(client, talk, text):
    session_id, person, astro = talk
    sent = say(session_id, "astrologer", text)
    assert sent["held"] is True
    with db.session() as s:
        assert chat.history(s, session_id, side="user") == [] == chat.history(s, session_id)
        assert [m["held"] for m in chat.history(s, session_id, side="astrologer")] == [True]
        assert s.scalar(select(c.ReportFlag.subject).where(c.ReportFlag.session_id == session_id)) == "astrologer"
        assert s.scalar(select(c.AstrologerStrike.id)) is None  # the first one only goes to the moderator


@pytest.mark.parametrize("text", [
    "रोज सकाळी शांतपणे पूजा करा, खर्चाची गरज नाही असे नाही", "शनिवारी सेवा करें, इसमें कुछ खरीदना नहीं है",
    "A quiet daily practice is enough; nothing needs to be bought.", "Your Saturn period asks for patience.",
])  # fmt: skip
def test_ordinary_advice_is_delivered(client, talk, text):
    session_id, *_ = talk
    with db.session() as s:
        assert guard.screen_partner_text(s, session_id, text).hold == ()
    assert "held" not in say(session_id, "astrologer", text)


def test_the_customer_asking_first_lifts_an_in_app_offer_only(client, talk):
    session_id, *_ = talk
    say(session_id, "user", "Can you arrange a puja for us?")
    assert "held" not in say(session_id, "astrologer", "Yes, I can arrange the puja.")
    assert say(session_id, "astrologer", "I can arrange the puja, pay me directly")["held"]
    assert say(session_id, "astrologer", "Without the puja you will lose everything")["held"]
    with db.session() as s:  # a repeat adds one strike for the session
        assert len(s.scalars(select(c.AstrologerStrike)).all()) == 1


def chart(day="1989-03-23", clock="07:45", accuracy="exact"):
    return compute_chart(BirthInput(birth_date=day, birth_time=clock, latitude=18.52, longitude=73.86,
                                    time_accuracy=accuracy))  # fmt: skip


@pytest.mark.parametrize(("claim", "factor"), [
    ("तुम्हाला मंगळ दोष आहे", "mangal"), ("आपको काल सर्प दोष है", "kalsarpa"), ("You are in Sade Sati", "sade_sati"),
    ("अष्टम शनी सुरू आहे", "ashtama_shani"), ("गजकेसरी योग आहे", "yoga:gajakesari"),
    ("Shani mahadasha is running", "dasha:saturn"), ("सप्तम स्थानात शनी आहे", "house:saturn:7"),
    ("Mars is in the 8th house", "house:mars:8"),
])  # fmt: skip
def test_each_factor_is_checked(claim, factor):
    results, _ = second_opinion.check(chart(), claim, "en", date(2026, 12, 27))
    assert [r["factor"] for r in results] == [factor]
    assert results[0]["status"] in ("present", "not_present", "depends") and results[0]["explanation"]
    assert results[0]["citation"]


def test_present_absent_depends_and_not_checked():
    today = date(2026, 12, 27)
    real = chart()
    right = real.house_of_sign(real.planets["saturn"].sign, "lagna")
    for house, expected in ((right, "present"),):
        results, _ = second_opinion.check(real, f"Saturn is in house {house}", "en", today)
        assert results[0]["status"] == expected
    other = next(h for h in range(1, 13) if h not in (right, real.house_of_sign(real.planets["saturn"].sign, "moon"),
                                                      real.chalit.houses["saturn"]))  # fmt: skip
    assert second_opinion.check(real, f"Saturn is in house {other}", "en", today)[0][0]["status"] == "not_present"
    unsure = second_opinion.check(chart(accuracy="unknown"), "Saturn is in house 3", "en", today)[0][0]
    assert unsure["status"] == "depends"
    results, notes = second_opinion.check(real, "Your stars are blocked. Wear a blue sapphire.", "en", today)
    assert {r["status"] for r in results} == {"not_checked"} and len(notes) == 2


def test_second_opinion_and_diary_routes(client, user):
    assert client.get(f"{API}/predictions", headers=user).status_code == 404
    flags_on("second_opinion", "prediction_diary")
    body = {"profile_id": profile(client, user), "claim": "तुम्हाला मंगळ दोष आहे, पूजा करा", "lang": "mr"}
    made = client.post(f"{API}/second-opinions", json=body, headers=user)
    assert made.status_code == 201, made.text
    assert made.json()["results"][0]["factor"] == "mangal"
    listed = client.get(f"{API}/second-opinions", headers=user).json()
    assert listed["review"] == {"available": False, "price_paise": 0} and len(listed["items"]) == 1
    assert client.post(f"{API}/second-opinions/{made.json()['id']}/review", headers=user).status_code == 409

    entry = {"source": "app", "topic": "career", "text": "A change of work", "window_from": "2025-01-01",
             "window_to": "2025-02-01"}  # fmt: skip
    row = client.post(f"{API}/predictions", json=entry, headers=user).json()
    assert row["due"] is True
    with db.session() as s:
        assert service.run_diary_reminders(s, db.now() - timedelta(0)) == 1
        assert service.run_diary_reminders(s, db.now()) == 0
        assert s.scalar(select(Prediction.reminded_at)) is not None
    client.put(f"{API}/predictions/{row['id']}", json={"outcome": "partly", "note": "later"}, headers=user)
    assert client.get(f"{API}/predictions", headers=user).json()["app_record"]["partly"] == 1
    assert client.delete(f"{API}/predictions/{row['id']}", headers=user).status_code == 204


def test_safety_note_and_review_lists(client, admin, user):
    assert client.get(f"{API}/safety-note", headers=user).status_code == 404  # no PROMPT 17 module is on
    flags_on("purohit_booking")
    assert client.get(f"{API}/safety-note?lang=en", headers=user).json()["show"] is True
    for name in ("wellbeing", "safety", "names", "rites"):
        found = client.get(f"/api/v1/admin/review-lists/{name}", headers=admin)
        assert found.status_code == 200 and found.json()["items"], name
    assert client.get("/api/v1/admin/review-lists/names", headers=user).status_code == 403
