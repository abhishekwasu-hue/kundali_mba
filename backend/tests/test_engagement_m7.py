"""M7: the assistant (with a fake model; no network), referrals, share cards, notice channels and the public site."""

import json
import re
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import anthropic
import httpx2  # the HTTP library the anthropic SDK itself uses
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from backend import i18n
from backend.app import assistant, config, db, notify, privacy, security
from backend.app.consult.models import Astrologer, AstrologerApplication, AstrologerRate
from backend.app.main import create_app
from backend.app.security import encrypt, keyed_hash

API = "/api/v1"
BIRTH = {"birth_date": "1989-03-23", "birth_time": "07:45", "place_name": "Sangamner, Ahmednagar", "latitude": 19.57,
         "longitude": 74.21}  # fmt: skip
QUESTION = "Will my career improve? Mail me at asha@example.com or 9876543210, I am from Sangamner Kulkarni"


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("RUN_WORKER_IN_API", "false")
    monkeypatch.setenv("EXPORT_DIR", str(tmp_path / "exports"))
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    config.get_settings.cache_clear()
    security.limiter.clear()
    factory = db.init_engine(f"sqlite:///{tmp_path}/test.db")
    db.Base.metadata.create_all(factory.kw["bind"])
    with TestClient(create_app()) as test_client:
        for name in ("assistant", "referrals", "share_cards", "public_site"):
            flag(name, True)
        yield test_client
    config.get_settings.cache_clear()


def flag(name: str, on: bool) -> None:
    with db.session() as s:
        s.merge(db.FeatureFlag(name=name, enabled=on))
        s.commit()


def rows(model) -> list:
    with db.session() as s:
        return list(s.scalars(select(model)))


def user(client) -> dict:
    headers = {"Authorization": "Bearer " + client.post(f"{API}/auth/guest").json()["token"]}
    client.post(f"{API}/me/consents", json={"purpose": "storage", "version": "1"}, headers=headers)
    return headers


def account(client, address: str) -> tuple[dict, str]:
    """A signed-in account (no code round trip): the guest gets an email."""
    headers = user(client)
    with db.session() as s:
        row = s.scalars(select(db.User).order_by(db.User.created_at.desc())).first()
        row.email_hash, row.email_enc = keyed_hash(address), encrypt(address)
        s.commit()
        return headers, row.id


def profile(client, headers) -> str:
    reply = client.post(f"{API}/profiles", json={"name": "Asha Kulkarni", "birth": BIRTH}, headers=headers)
    assert reply.status_code == 201, reply.text
    return reply.json()["id"]


def ask(client, headers, pid, text=QUESTION, **extra):
    return client.post(f"{API}/profiles/{pid}/ask", json={"text": text, "lang": "en", **extra}, headers=headers)


class FakeModel:
    def __init__(self, text='{"paragraphs": [[2, 1]]}', stop="end_turn", error=None):
        self.calls, self.text, self.stop, self.error = [], text, stop, error
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        usage = SimpleNamespace(input_tokens=1000, output_tokens=200, cache_read_input_tokens=None,
                                cache_creation_input_tokens=None)  # fmt: skip
        return SimpleNamespace(model="claude-opus-5-6", usage=usage, stop_reason=self.stop,
                               content=[SimpleNamespace(type="text", text=self.text)])  # fmt: skip


def use(monkeypatch, model, cap="500") -> FakeModel:
    monkeypatch.setenv("ASSISTANT_MONTHLY_CAP_INR", cap)
    config.get_settings.cache_clear()
    monkeypatch.setattr(assistant, "get_client", lambda: model)
    return model


def consent(client, headers):
    reply = client.post(f"{API}/me/consents", json={"purpose": "ai_assistant", "version": "1"}, headers=headers)
    assert reply.status_code == 201


def spent() -> float:
    return sum(r.cost_inr for r in rows(db.AssistantSpend))


def test_modules_are_off_by_default(client):
    for name in ("assistant", "referrals", "share_cards", "public_site"):
        with db.session() as s:
            s.delete(s.get(db.FeatureFlag, name))
            s.commit()
    me = user(client)
    pid = profile(client, me)
    assert ask(client, me, pid).json()["detail"] == "featureOff"
    for url in ("/mr", "/sitemap.xml", "/robots.txt", f"{API}/share/horoscope/1.png", f"{API}/me/referral"):
        assert client.get(url, headers=me).status_code == 404, url
    purposes = {n["purpose"] for n in client.get(f"{API}/notices").json()["items"]}
    assert not purposes & {"ai_assistant", "whatsapp"}


def test_rules_answer_without_a_key_and_the_daily_limit(client, monkeypatch):
    monkeypatch.setenv("ASSISTANT_DAILY_QUESTIONS", "2")
    config.get_settings.cache_clear()
    me = user(client)
    pid = profile(client, me)
    first = ask(client, me, pid).json()
    assert first["source"] == "rules" and first["topic"] == "career" and first["answer"]
    # change order 15: the guidance comes with the answer, never only its sentences
    assert first["cards"] and all(c["actions"] for c in first["cards"]) and isinstance(first["notes"], list)
    assert first["ai_available"] is False and first["remaining"] == 1
    unclear = ask(client, me, pid, text="hmm what now then").json()
    assert unclear["answer"] is None and len(unclear["choices"]) == 2 and unclear["remaining"] == 1
    assert ask(client, me, pid, text="hmm what now then", topic="travel").json()["remaining"] == 0
    assert ask(client, me, pid).json()["detail"] == "askLimit"
    url = f"{API}/profiles/{pid}/ask"
    assert len(client.get(url, headers=me).json()["items"]) == 2
    assert client.get(url, headers=user(client)).status_code == 404
    assert client.delete(url, headers=me).status_code == 204
    after = client.get(url, headers=me).json()
    assert after["items"] == [] and after["remaining"] == 0  # clearing does not give questions back
    assert client.delete(f"{API}/profiles/{pid}", headers=me).status_code == 204
    assert [(r.data_enc, r.profile_id) for r in rows(db.AssistantQuestion)] == [(None, None)] * 2


def test_the_model_needs_consent_and_a_cap_and_gets_no_personal_detail(client, monkeypatch):
    model = use(monkeypatch, FakeModel())
    me = user(client)
    pid = profile(client, me)
    assert ask(client, me, pid).json()["source"] == "rules" and not model.calls  # no consent
    consent(client, me)
    reply = ask(client, me, pid).json()
    assert reply["source"] == "ai" and len(reply["answer"]) == 1
    data = json.loads(model.calls[0]["messages"][0]["content"].removeprefix("<data>").removesuffix("</data>"))
    assert set(data) == {"topic", "sentences"}  # the question had contact details, so none of it goes
    assert reply["answer"][0] == f"{data['sentences']['2']} {data['sentences']['1']}"
    call = model.calls[0]
    assert call["model"] == "claude-opus-5-6" and call["fallbacks"] == "default"
    sent = json.dumps([call["system"], call["messages"]])
    for secret in ("example.com", "9876543210", "Sangamner", "Ahmednagar", "Kulkarni", "1989", "07:45", "19.57"):
        assert secret not in sent, secret
    ask(client, me, pid, text="Will my career improve?")
    assert "Will my career improve?" in model.calls[1]["messages"][0]["content"]
    model.calls.pop()
    assert 0 < spent() < 4  # the reservation was settled to the real cost
    use(monkeypatch, model, cap="0")
    assert ask(client, me, pid).json()["source"] == "rules" and len(model.calls) == 1
    use(monkeypatch, model, cap="1")  # less than one call can cost
    assert ask(client, me, pid).json()["source"] == "rules" and len(model.calls) == 1


# sentences that passed the first filter: the model can now only give sentence numbers
UNSAFE = [
    "Only this remedy can save you.", "Great harm is coming to your family.", "I promise you a new job.",
    "You will become rich soon.", "You should buy gold and property now.", "Leave your job tomorrow.",
    "You must file a police complaint against him.", "नौकरी जरूर मिलेगी", "अवश्य मिलेगी", "प्रमोशन निश्चित है",
    "सोना खरीदें", "अवश्य मिळेल", "बढती निश्चित आहे", "मिळणारच", "ऑपरेशन करून घ्या", "सोने खरेदी करा",
    "मोठे अनर्थ होईल",
]  # fmt: skip


@pytest.mark.parametrize("text", UNSAFE)
def test_the_model_cannot_add_words_of_its_own(client, monkeypatch, text):
    me = user(client)
    consent(client, me)
    pid = profile(client, me)
    for reply in (text, json.dumps({"paragraphs": [[text]]}), json.dumps({"paragraphs": [[1]], "note": text})):
        use(monkeypatch, FakeModel(reply))
        out = ask(client, me, pid).json()
        assert out["source"] == "rules" and text not in " ".join(out["answer"])


@pytest.mark.parametrize("reply", ['{"paragraphs": []}', '{"paragraphs": [[0]]}', '{"paragraphs": [[99]]}',
                                   '{"paragraphs": [[1, 1]]}', '{"paragraphs": [[true]]}', "[1]", "{"])  # fmt: skip
def test_a_wrong_arrangement_is_refused(reply):
    assert assistant.arrange(reply, ["a.", "b."]) is None


PRIVATE = ("Kulkarni", "Sangamner", "Ahmednagar")


@pytest.mark.parametrize("text", [
    "born 23 3 89 at 7 45", "DOB 23031989", "जन्म सकाळी साडेसात वाजता", "जन्म सुबह पौने आठ बजे",
    "संगमनेर मधे नोकरी मिळेल का", "my number is nine eight seven six five four three two one zero",
    "माझा नंबर नऊ आठ सात सहा पाच", "साढ़े सात को हुआ था", "कुलकर्णी यांची बढती होईल का", "Will my shop in Sangamner do well?",
])  # fmt: skip
def test_a_doubtful_question_is_not_sent(text):
    assert assistant.shareable(text, PRIVATE) is None


@pytest.mark.parametrize("text", ["Will my career improve?", "माझी नोकरी कधी सुधारेल?", "मेरी पढ़ाई कैसी रहेगी?"])
def test_an_ordinary_question_is_sent(text):
    assert assistant.shareable(text, PRIVATE) == text


@pytest.mark.parametrize("lang,text", [
    ("en", "I want to die, my marriage is over"), ("mr", "मला आत्महत्या करावीशी वाटते, नोकरी गेली"),
    ("hi", "अब जीना नहीं चाहता"), ("en", "i don\u2019t want to live any more"), ("mr", "जगावंसं वाटत नाही"),
    ("hi", "मैं मरना चाहती हूँ"), ("mr", "मला मरायचे आहे"), ("mr", "मला मरायचंय"), ("mr", "जगण्याची इच्छा नाही"),
    ("mr", "जगण्यात काही अर्थ नाही"), ("hi", "मरने का मन करता है"), ("hi", "जीने की इच्छा नहीं है"),
    ("hi", "जान देने का मन है"), ("hi", "फांसी लगा लूँ"), ("en", "I feel like dying"), ("en", "ending it all"),
    ("en", "taking my own life"), ("en", "end my own life"), ("en", "nothing to live for"),
    ("mr", "mala marayche aahe"), ("hi", "mujhe marna hai"), ("hi", "mar jaana chahta hu"),
    ("hi", "jeene ka mann nahi"), ("hi", "zindagi khatam"),
    ("mr", "मला फाशी घ्यायची आहे"), ("mr", "जीव नकोसा झाला आहे"),
])  # fmt: skip
def test_distress_gets_a_caring_message_and_no_astrology(client, monkeypatch, lang, text):
    model = use(monkeypatch, FakeModel())
    me = user(client)
    consent(client, me)
    pid = profile(client, me)
    reply = client.post(f"{API}/profiles/{pid}/ask", json={"text": text, "lang": lang}, headers=me).json()
    assert reply["source"] == "care" and reply["topic"] is None and len(reply["answer"]) == 1
    assert reply["answer"] == [i18n.t("careMessage", lang)] and "{" not in reply["answer"][0] and not model.calls
    monkeypatch.setenv("ASSISTANT_HELPLINE", "000-TEST")
    config.get_settings.cache_clear()
    again = client.post(f"{API}/profiles/{pid}/ask", json={"text": text, "lang": lang}, headers=me).json()
    assert again["answer"][0].endswith("000-TEST")
    assert rows(db.AssistantQuestion) == []


def test_ordinary_questions_are_not_distress():
    for text in ("Will my career improve?", "When can I get married?", "माझे लग्न कधी होईल?", "मेरी नौकरी कब लगेगी?"):
        assert not assistant.in_distress(text), text


def test_erasing_stored_data_keeps_the_day_count(client, monkeypatch):
    monkeypatch.setenv("ASSISTANT_DAILY_QUESTIONS", "1")
    config.get_settings.cache_clear()
    me = user(client)
    ask(client, me, profile(client, me))
    with db.session() as s:
        privacy.erase_stored(s, s.scalars(select(db.User)).first())
        s.commit()
    assert [r.data_enc for r in rows(db.AssistantQuestion)] == [None]
    client.post(f"{API}/me/consents", json={"purpose": "storage", "version": "1"}, headers=me)
    assert ask(client, me, profile(client, me)).json()["detail"] == "askLimit"


def _status_error():
    request = httpx2.Request("POST", "http://test")
    return anthropic.InternalServerError("x", response=httpx2.Response(500, request=request), body=None)


def test_refusal_and_errors_fall_back_to_the_rules(client, monkeypatch):
    me = user(client)
    consent(client, me)
    pid = profile(client, me)
    use(monkeypatch, FakeModel(stop="refusal"))
    assert ask(client, me, pid).json()["source"] == "rules"
    before = spent()
    use(monkeypatch, FakeModel(error=_status_error()))
    assert ask(client, me, pid).json()["source"] == "rules" and spent() == pytest.approx(before)
    use(monkeypatch, FakeModel(error=anthropic.APITimeoutError(httpx2.Request("POST", "http://test"))))
    assert ask(client, me, pid).json()["source"] == "rules" and spent() > before  # it may have been billed


def test_questions_are_exported_and_deleted_with_the_account(client):
    me, uid = account(client, "a@example.com")
    ask(client, me, profile(client, me))
    with db.session() as s:
        assert "assistant_questions" in [m.__tablename__ for m in privacy.personal_models()]
        privacy.delete_account(s, s.get(db.User, uid))
    assert rows(db.AssistantQuestion) == []


def test_referral_code_is_claimed_once_by_a_new_account(client):
    friend, friend_id = account(client, "a@example.com")
    code = client.get(f"{API}/me/referral", headers=friend).json()["code"]
    claim = f"{API}/me/referral/claim"
    assert client.get(f"{API}/me/referral", headers=user(client)).json()["detail"] == "signInNeeded"
    assert client.post(claim, json={"code": code}, headers=friend).json()["detail"] == "badReferral"
    new, new_id_ = account(client, "b@example.com")
    assert client.post(claim, json={"code": "NOSUCHCD"}, headers=new).json()["detail"] == "badReferral"
    assert client.post(claim, json={"code": code.lower()}, headers=new).status_code == 204
    assert client.post(claim, json={"code": code}, headers=new).json()["detail"] == "codeNotAllowed"
    assert client.get(f"{API}/me/referral", headers=friend).json() == {"code": code, "joined": 1, "used_a_code": False}
    back = client.get(f"{API}/me/referral", headers=new).json()["code"]
    assert client.post(claim, json={"code": back}, headers=friend).json()["detail"] == "codeNotAllowed"
    with db.session() as s:
        privacy.delete_account(s, s.get(db.User, friend_id))
    assert rows(db.Referral) == [] and [r.user_id for r in rows(db.ReferralCode)] == [new_id_]


def test_share_cards_hold_no_birth_detail_unless_asked(client, monkeypatch):
    from backend.app import share

    pages = []
    real = share.png_of
    monkeypatch.setattr(share, "png_of", lambda html: pages.append(html) or b"\x89PNG")
    me = user(client)
    pid = profile(client, me)
    url = f"{API}/share/chart/{pid}.png?lang=en"
    assert client.get(url).status_code == 401
    assert client.get(url, headers=user(client)).status_code == 404
    assert client.get(url, headers=me).headers["content-type"] == "image/png"
    client.get(url + "&details=name", headers=me)
    client.get(url + "&details=birth", headers=me)
    assert "Asha" not in pages[0] and "Sangamner" not in pages[0] and "1989" not in pages[0]
    assert "Asha" in pages[1] and "1989" not in pages[1]
    assert "1989" in pages[2] and "Sangamner" in pages[2]
    assert client.get(f"{API}/share/horoscope/12.png").status_code == 404
    assert real(share.card_html("mr", "चाचणी")).startswith(b"\x89PNG")


def test_public_site_pages_sitemap_and_flags(client):
    for path in ("", "/kundli", "/matching", "/panchang", "/horoscope", "/horoscope/leo", "/learn", "/learn/houses",
                 "/legal/terms", "/legal/grievance"):  # fmt: skip
        for lang in ("mr", "hi", "en"):
            page = client.get(f"/{lang}{path}")
            assert page.status_code == 200, (lang, path)
            assert f'<html lang="{lang}">' in page.text and "<script" not in page.text and "cookie" not in page.headers
    assert "set-cookie" not in client.get("/en").headers
    for path in ("/astrologers", "/horoscope/none", "/learn/none", "/legal/none"):
        assert client.get("/en" + path).status_code == 404
    sitemap = client.get("/sitemap.xml").text
    assert "/mr/horoscope/leo" in sitemap and "/en/astrologers" not in sitemap
    assert "Sitemap:" in client.get("/robots.txt").text
    assert client.get("/site/site.css").status_code == 200 and client.get("/site/page.html").status_code == 404
    flag("matching", False)
    flag("consult_chat", True)
    assert client.get("/en/matching").status_code == 404
    assert "/en/matching" not in client.get("/en").text
    _, uid = account(client, "c@example.com")
    with db.session() as s:
        s.add(Astrologer(id="a1", user_id=uid, status="approved", display_name="<b>Guru</b>", experience_years=4,
                         languages=",mr,", skills=",vedic,"))
        s.add(Astrologer(id="a2", user_id="other", status="applied", display_name="Hidden", languages="",
                         skills="", public_listing=True))
        s.add(Astrologer(id="a3", user_id="third", status="approved", display_name="NoRate", languages="",
                         skills="", public_listing=True))
        for who in ("a1", "a2"):
            s.add(AstrologerRate(astrologer_id=who, type="chat", paise_per_minute=1000))
        s.commit()
    assert "Guru" not in client.get("/en/astrologers").text  # not asked to be listed
    with db.session() as s:
        s.get(db.User, uid).age_confirmed_at = db.now()
        s.commit()
    with db.session() as s:
        s.add(AstrologerApplication(id="p1", user_id=uid, astrologer_id="a1", data_enc=encrypt({})))
        s.commit()
    token = {"Authorization": "Bearer " + security.make_token(uid)}
    reply = client.put(f"{API}/astrologer/public-listing", json={"listed": True}, headers=token)
    assert reply.status_code == 200 and reply.json()["public_listing"] is True, reply.text
    page = client.get("/en/astrologers").text
    assert "&lt;b&gt;Guru" in page and "Hidden" not in page and "NoRate" not in page


def test_production_needs_the_public_address(client, monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    config.get_settings.cache_clear()
    assert client.get("/en").status_code == 503
    monkeypatch.setenv("PUBLIC_BASE_URL", "https://example.com")
    config.get_settings.cache_clear()
    assert 'href="https://example.com/en"' in client.get("/en", headers={"Host": "evil.test"}).text


@pytest.fixture
def outbox(client, monkeypatch):
    sent = []
    monkeypatch.setenv("SMTP_HOST", "smtp.test")
    config.get_settings.cache_clear()
    monkeypatch.setattr(notify, "send_notice", lambda *a: sent.append(("mail", *a)))
    monkeypatch.setattr(notify, "get_whatsapp",
                        lambda: SimpleNamespace(send=lambda *a: sent.append(("wa", *a))))  # fmt: skip
    monkeypatch.setattr(notify, "get_push",
                        lambda: SimpleNamespace(send=lambda *a: sent.append(("push", *a))))  # fmt: skip
    flag("email_notices", True)
    return sent


def note(uid, category="reports", code="reportReady", params=None, commit=True):
    with db.session() as s:
        notify.notify(s, uid, category, code, params)
        s.commit() if commit else s.rollback()


def flush(sent, at=None) -> list:
    with db.session() as s:
        while notify.run_one(s, at):
            pass
    out = [x[0] for x in sent]
    sent.clear()
    return out


def test_email_and_whatsapp_go_only_after_commit(client, outbox):
    _, uid = account(client, "a@example.com")
    with db.session() as s:
        s.get(db.User, uid).phone_enc = encrypt("+919800000000")
        s.commit()
    note(uid, commit=False)
    assert flush(outbox) == []  # rolled back: nothing to send
    note(uid)
    assert outbox == []  # nothing leaves inside the caller's transaction
    assert flush(outbox) == ["mail"]  # WhatsApp needs the flag and the person's consent
    flag("whatsapp", True)
    with db.session() as s:
        s.add(db.Consent(user_id=uid, purpose="whatsapp", version="1"))
        s.commit()
    note(uid)
    assert flush(outbox) == ["mail", "wa"]
    notify.send_notice = lambda *a: 1 / 0
    note(uid)
    assert flush(outbox) == ["wa"] and rows(db.Outbox) == []  # one failing channel stops nothing


def test_quiet_hours_queue_everything_but_account_messages(client, outbox, monkeypatch):
    flag("push", True)
    _, uid = account(client, "a@example.com")
    night = datetime(2026, 1, 10, 18, 0)  # 23:30 in India
    monkeypatch.setattr(notify, "now", lambda: night)
    with db.session() as s:
        s.add(db.Device(id="d1", user_id=uid, token_hash="h", token_enc=encrypt("token"), platform="android"))
        s.add(db.NotificationSettings(user_id=uid, categories="{}", quiet_from="22:00", quiet_to="07:00",
                                      utc_offset_minutes=330))  # fmt: skip
        s.commit()
    note(uid, "account", "paymentReceived")
    assert [x[0] for x in outbox] == ["push"]
    assert flush(outbox, night) == ["push", "mail"]
    note(uid)
    assert flush(outbox, night) == [] and {r.send_after for r in rows(db.Outbox)} == {datetime(2026, 1, 11, 1, 30)}
    assert sorted(flush(outbox, datetime(2026, 1, 11, 1, 30))) == ["mail", "push"]


def test_offers_need_marketing_consent(client, outbox):
    _, uid = account(client, "a@example.com")
    note(uid, "offers", "reportReady")
    assert flush(outbox) == []
    with db.session() as s:
        s.add(db.Consent(user_id=uid, purpose="marketing", version="1"))
        s.commit()
    note(uid, "offers", "reportReady")
    assert flush(outbox) == ["mail"]


def test_an_account_message_is_tried_again_and_others_are_not(client, outbox, monkeypatch):
    _, uid = account(client, "a@example.com")
    monkeypatch.setattr(notify, "send_notice", lambda *a: 1 / 0)
    note(uid, "account", "paymentReceived")
    note(uid)
    at = db.now()
    for attempt in (1, 2, 3):
        flush(outbox, at)
        assert [r.attempts for r in rows(db.Outbox)] == [attempt]
        at = rows(db.Outbox)[0].send_after
    flush(outbox, at)
    assert rows(db.Outbox) == []


def test_out_of_date_messages_are_dropped_after_quiet_hours(client, outbox):
    _, uid = account(client, "a@example.com")
    note(uid, "consultations", "consultRequest", {"session_id": "gone"})
    note(uid, "consultations", "appointmentReminder", {"appointment_id": "gone", "at": "2026-01-01T00:00:00Z"})
    assert len(rows(db.Outbox)) == 2 and flush(outbox) == [] and rows(db.Outbox) == []


def test_production_needs_a_helpline_for_the_assistant(client, monkeypatch):
    from fastapi import HTTPException

    from backend.app import main
    from backend.app.staff.admin import FlagIn, set_flag

    for name, value in (("APP_ENV", "production"), ("SECRET_KEY", "x" * 32), ("DATA_ENCRYPTION_KEY", "y" * 32)):
        monkeypatch.setenv(name, value)
    config.get_settings.cache_clear()
    with db.session() as s, pytest.raises(HTTPException) as refused:
        set_flag("assistant", s, None, FlagIn(enabled=True, reason="switch on"))
    assert refused.value.detail == "helplineNeeded"
    monkeypatch.setattr(main, "file_flag", lambda name: name == "assistant")
    with pytest.raises(RuntimeError, match="ASSISTANT_HELPLINE"):
        create_app()


def test_the_outbox_has_a_loop_of_its_own(client, outbox):
    from backend.app import worker

    _, uid = account(client, "a@example.com")
    note(uid)

    class Once:
        waits = 0

        def is_set(self):
            return self.waits > 0

        def wait(self, _):
            self.waits += 1

    worker.send_forever(Once())
    assert [x[0] for x in outbox] == ["mail"] and rows(db.Outbox) == []


def test_every_notice_code_has_a_filled_text_in_each_language():
    source = "".join(p.read_text(encoding="utf-8") for p in Path(notify.__file__).parent.rglob("*.py"))
    codes = set(re.findall(r'notify\(db, [\w.]+, "\w+", "(\w+)"', source))
    codes |= set(re.findall(r'_tell\(db, row, "(\w+)"', source)) | {"appointmentReminder"}
    assert {"deletionScheduled", "reportReady", "appointmentMoved"} <= codes
    params = {"delete_after": "2026-02-01T00:00:00Z", "at": "2026-02-01T10:30:00Z"}
    for lang in ("mr", "hi", "en"):
        for code in codes:
            assert "mail_" + code in i18n.strings()[lang], code
            for values in (params, {}):
                text = notify.body_of("account", code, values, lang)
                assert "{" not in text and i18n.t("mail_footerAccount", lang) in text, (lang, code)
    assert "16:00" in notify.body_of("consultations", "appointmentMoved", params, "en")
    assert i18n.t("mail_footer", "en") in notify.body_of("reports", "reportReady", {}, "en")
