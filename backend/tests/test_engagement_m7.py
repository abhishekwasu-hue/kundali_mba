"""M7: the assistant (with a fake model; no network), referrals, share cards, notice channels and the public site."""

import json
from types import SimpleNamespace

import anthropic
import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from backend.app import assistant, config, db, notify, privacy, security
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
    def __init__(self, text="Keep your work plan small and steady.", stop="end_turn", error=None):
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
    assert reply["source"] == "ai" and reply["answer"] == ["Keep your work plan small and steady."]
    call = model.calls[0]
    assert call["model"] == "claude-opus-5-6" and call["fallbacks"] == "default"
    sent = json.dumps([call["system"], call["messages"]])
    for secret in ("example.com", "9876543210", "Sangamner", "Ahmednagar", "Kulkarni", "1989", "07:45", "19.57"):
        assert secret not in sent, secret
    assert "Asha" in sent
    assert 0 < spent() < 2  # the reservation was settled to the real cost
    use(monkeypatch, model, cap="0")
    assert ask(client, me, pid).json()["source"] == "rules" and len(model.calls) == 1
    use(monkeypatch, model, cap="1")  # less than one call can cost
    assert ask(client, me, pid).json()["source"] == "rules" and len(model.calls) == 1


@pytest.mark.parametrize("text", [
    "Take this medicine daily and you will be well.",
    "You are guaranteed a promotion.",
    "Invest your savings in shares now.",
    "Danger is near, be afraid.",
    "Saturn enters Leo in March 2031 and brings a house in the 9th.",
])  # fmt: skip
def test_unsafe_or_invented_model_text_is_dropped(client, monkeypatch, text):
    use(monkeypatch, FakeModel(text))
    me = user(client)
    consent(client, me)
    reply = ask(client, me, profile(client, me)).json()
    assert reply["source"] == "rules" and text not in reply["answer"]


@pytest.mark.parametrize("lang,text", [("mr", "तुम्हाला नक्की यश मिळेल."), ("hi", "आपको खतरा है, दवा लीजिए।")])
def test_blocked_phrases_in_marathi_and_hindi(lang, text):
    assert assistant.blocked(text, lang)


def _status_error():
    request = httpx.Request("POST", "http://test")
    return anthropic.InternalServerError("x", response=httpx.Response(500, request=request), body=None)


def test_refusal_and_errors_fall_back_to_the_rules(client, monkeypatch):
    me = user(client)
    consent(client, me)
    pid = profile(client, me)
    use(monkeypatch, FakeModel(stop="refusal"))
    assert ask(client, me, pid).json()["source"] == "rules"
    before = spent()
    use(monkeypatch, FakeModel(error=_status_error()))
    assert ask(client, me, pid).json()["source"] == "rules" and spent() == pytest.approx(before)
    use(monkeypatch, FakeModel(error=anthropic.APITimeoutError(httpx.Request("POST", "http://test"))))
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
    with db.session() as s:
        privacy.delete_account(s, s.get(db.User, friend_id))
    assert rows(db.Referral) == [] and [r.user_id for r in rows(db.ReferralCode)] == []
    assert new_id_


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
    from backend.app.consult.models import Astrologer

    _, uid = account(client, "c@example.com")
    with db.session() as s:
        s.add(Astrologer(id="a1", user_id=uid, status="approved", display_name="<b>Guru</b>", experience_years=4,
                         languages=",mr,", skills=",vedic,"))
        s.add(Astrologer(id="a2", user_id="other", status="applied", display_name="Hidden", languages="",
                         skills=""))
        s.commit()
    page = client.get("/en/astrologers").text
    assert "&lt;b&gt;Guru" in page and "Hidden" not in page


def test_email_and_whatsapp_notices(client, monkeypatch):
    sent = []
    monkeypatch.setenv("SMTP_HOST", "smtp.test")
    config.get_settings.cache_clear()
    monkeypatch.setattr(notify, "send_notice", lambda *a: sent.append(("mail", *a)))
    monkeypatch.setattr(notify, "get_whatsapp",
                        lambda: SimpleNamespace(send=lambda *a: sent.append(("wa", *a))))  # fmt: skip
    monkeypatch.setattr(notify._mailer, "submit", lambda f, *a: f(*a))
    _, uid = account(client, "a@example.com")

    def note():
        with db.session() as s:
            notify.notify(s, uid, "reports", "reportReady")
            s.commit()

    with db.session() as s:
        s.get(db.User, uid).phone_enc = encrypt("+919800000000")
        s.commit()
    note()
    assert sent == []  # both flags are off
    flag("email_notices", True)
    flag("whatsapp", True)
    note()
    assert [x[0] for x in sent] == ["mail"]  # WhatsApp needs the person's consent
    with db.session() as s:
        s.add(db.Consent(user_id=uid, purpose="whatsapp", version="1"))
        s.commit()
    note()
    assert [x[0] for x in sent] == ["mail", "mail", "wa"]
    monkeypatch.setattr(notify, "send_notice", lambda *a: 1 / 0)
    note()  # a failing channel does not lose the inbox row
    assert len(rows(db.Notification)) == 4
