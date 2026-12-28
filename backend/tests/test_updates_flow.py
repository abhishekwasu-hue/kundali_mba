# ruff: noqa: F811 - fixtures imported from test_money are parameter names here
"""Change order 16 end to end, with nothing of the pipeline replaced: event -> message -> the owner's review gate ->
delivery by inbox, email and WhatsApp (fake providers) -> the app page."""

from datetime import timedelta

from sqlalchemy import select

from backend.app import db
from backend.app.config import get_settings
from backend.app.money.models import Entitlement
from backend.app.security import decrypt, encrypt, keyed_hash
from backend.tests.test_money import admin, client, sign_in, uid, user  # noqa: F401 - fixtures
from backend.tools import gen_openapi
from backend.updates import compose, delivery, email_providers, whatsapp
from backend.updates.contract import config
from backend.updates.models import UpdateMessage, UpdateSend

BIRTH = {"birth_date": "1988-11-02", "birth_time": "07:45:00", "latitude": 18.52, "longitude": 73.85,
         "place_name": "Pune", "utc_offset_minutes": 330, "time_accuracy": "exact"}  # fmt: skip
GRANTS = ("updates", "digest", "updates_whatsapp", "birthday")


def plan_until_done(at) -> None:
    with db.session() as s:
        for _ in range(20):
            if not compose.run_one(s, at):
                return
    raise AssertionError("the planner does not come to an end")


def test_from_an_event_to_the_app_page(client, user, admin, monkeypatch):
    settings = {"EMAIL_PROVIDER": "fake", "WHATSAPP_PROVIDER": "fake", "PUBLIC_BASE_URL": "https://example.com",
                "APP_URL": "https://app.example.com"}  # fmt: skip
    for name, value in settings.items():
        monkeypatch.setenv(name, value)
    get_settings.cache_clear()
    email_providers.FAKE.sent.clear()
    whatsapp.FAKE.posted.clear()
    email_providers.FAKE.fail = whatsapp.FAKE.fail = None
    owner = uid(client, user)
    start = (db.now() + timedelta(days=40)).replace(day=1, hour=6, minute=0, second=0, microsecond=0)
    with db.session() as s:
        for name in ("subscriptions", "email_notices", "whatsapp"):
            flag = s.get(db.FeatureFlag, name)
            if flag:
                flag.enabled = True
            else:
                s.add(db.FeatureFlag(name=name, enabled=True))
        person = s.get(db.User, owner)
        person.phone_enc, person.phone_hash = encrypt("+910000000000"), keyed_hash("phone:+910000000000")
        person.lang = "en"
        s.add(db.Profile(id="pflow", user_id=owner, relation="self",
                         data_enc=encrypt({"name": "Sample", "birth": BIRTH})))  # fmt: skip
        for purpose in ("storage", "email_updates", "whatsapp_updates"):
            s.add(db.Consent(user_id=owner, purpose=purpose, version="1"))
        for grant in GRANTS:
            s.add(Entitlement(id=f"flow-{grant}", user_id=owner, key=grant, subscription_id="flow",
                              expires_at=start + timedelta(days=400)))  # fmt: skip
        s.commit()
    settings = {"topics": ["career"], "channels": ["app", "email", "whatsapp"], "lang": "en", "max_per_month": 4}
    assert client.put("/api/v1/updates/settings", json=settings, headers=user).status_code == 200

    # nothing leaves before the owner has approved the texts
    plan_until_done(start)
    with db.session() as s:
        assert [r.status for r in s.scalars(select(UpdateMessage))] == ["held"]
        assert delivery.run_one(s, start) is False
    assert client.get("/api/v1/updates/messages", headers=user).json()["items"] == []
    items = client.get("/api/v1/admin/updates/templates", headers=admin).json()["items"]
    for row in items:
        body = {"template_id": row["template_id"], "lang": row["lang"], "status": "approved", "hash": row["hash"]}
        assert client.post("/api/v1/admin/updates/templates/review", json=body, headers=admin).status_code == 200

    # two months of worker days: the digest, then the changes of the chart
    for day in range(62):
        at = start + timedelta(days=day)
        plan_until_done(at)
        with db.session() as s:
            while delivery.run_one(s, at):
                pass
    with db.session() as s:
        stored = {r.id: decrypt(r.data_enc) for r in s.scalars(select(UpdateMessage))}
        sends = list(s.scalars(select(UpdateSend).where(UpdateSend.message_id.is_not(None))))
    assert {m["kind"] for m in stored.values()} > {"monthly_digest"}
    by_channel = {c: {r.message_id for r in sends if r.channel == c and r.status == "sent"}
                  for c in ("app", "email", "whatsapp")}  # fmt: skip
    assert by_channel["app"] == by_channel["email"] == set(stored)
    with_change = {i for i, m in stored.items() if m["whatsapp_template"]}
    # WhatsApp holds to its own limit of two a day per person; a month never brings more than that here
    assert by_channel["whatsapp"] == with_change and with_change
    assert all(sum(m["send_on"][:7] == month for m in stored.values()) <= config()["messages"]["max_per_month"]
               for month in {m["send_on"][:7] for m in stored.values()})  # fmt: skip
    templates = [p for p in whatsapp.FAKE.posted if p["type"] == "template"]
    link = templates[0]["template"]["components"][0]["parameters"][6]["text"]
    assert link.startswith("https://app.example.com/#/updates/") and link.rsplit("/", 1)[1] in stored
    assert "https://app.example.com/#/updates/" in email_providers.FAKE.sent[0]["text"]

    listed = client.get("/api/v1/updates/messages", headers=user).json()["items"]
    assert {m["id"] for m in listed} == set(stored)
    page = client.get(f"/api/v1/updates/messages/{listed[0]['id']}", headers=user).json()
    assert page["blocks"][-1]["part"] == "disclaimer" and page["title"]
    codes = [n["code"] for n in client.get("/api/v1/notifications", headers=user).json()["items"]]
    assert "updateMessage" in codes


def test_the_openapi_file_is_current():
    assert gen_openapi.PATH_UPDATES.read_text(encoding="utf-8") == gen_openapi.document_updates(), (
        "run python -m backend.tools.gen_openapi"
    )
