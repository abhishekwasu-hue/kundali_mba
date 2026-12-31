# ruff: noqa: F811 - fixtures imported from the other test files are parameter names here
"""Defects found by the audit of 2026-12-31 (docs/review/OPUS_AUDIT.md) outside the money tests."""

import asyncio
import json
import shutil
import smtplib
import subprocess
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import httpx2
import pytest
from pydantic import ValidationError
from sqlalchemy import select

from backend.app import config, db, main, routes
from backend.app.schemas import BirthData
from backend.app.vastu import models as v
from backend.tests.test_money import admin, client, needs_pg, user  # noqa: F401 - fixtures
from backend.tests.test_review2_security import nginx  # noqa: F401 - fixture
from backend.tests.test_vastu import PNG, V, new_property
from backend.tools import check_mail

ROOT = Path(__file__).resolve().parents[2]
API = "/api/v1"


@needs_pg
def test_an_image_upload_that_waits_for_a_lock_does_not_stop_the_server(client, user):
    pid = new_property(client, user)

    async def run():
        transport = httpx2.ASGITransport(app=main.app)
        async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as web:
            with db.session() as holder:
                holder.scalars(select(v.VastuProperty).where(v.VastuProperty.id == pid).with_for_update()).one()
                upload = asyncio.create_task(web.post(f"{V}/properties/{pid}/plans/0/image", content=PNG,
                                                      headers={**user, "content-type": "image/png"}))  # fmt: skip
                await asyncio.sleep(1)
                assert not upload.done()
                assert (await asyncio.wait_for(web.get("/api/health"), 5)).status_code == 200
                holder.rollback()
            assert (await asyncio.wait_for(upload, 10)).status_code == 201

    with db.session() as s:  # without the fix the loop would hang here for ever: the lock wait is bounded
        assert s.connection().exec_driver_sql("show lock_timeout").scalar() == "30s"
    asyncio.run(run())


def test_a_mail_failure_is_a_clean_answer(client, monkeypatch):
    class Broken:
        def send(self, address, code):
            raise smtplib.SMTPAuthenticationError(535, b"no")

    monkeypatch.setattr(routes, "get_sender", Broken)
    reply = client.post(f"{API}/auth/otp/request", json={"email": "someone@example.com"})
    assert reply.status_code == 503 and reply.json()["detail"] == "somethingWrong"


def test_the_setup_mail_check_says_what_is_wrong(monkeypatch, capsys):
    settings = config.get_settings().model_copy(update={"smtp_host": "mail.example", "admin_emails": "a@example.com"})
    monkeypatch.setattr(check_mail, "get_settings", lambda: settings)
    sent = []
    monkeypatch.setattr(check_mail, "send_notice", lambda *a: sent.append(a[0]))
    assert check_mail.main() == 0 and sent == ["a@example.com"]

    def refuse(*_):
        raise smtplib.SMTPAuthenticationError(535, b"no")

    monkeypatch.setattr(check_mail, "send_notice", refuse)
    assert check_mail.main() == 1 and "password" in capsys.readouterr().out


AWKWARD = ["simple", "pa$sword1", "a #b", '"lead', "o'clock", "o'c$x\"y\\z", "back\\slash$1", "K <no-reply@x.example>",
           "#start", "'quoted'"]  # fmt: skip


def test_env_values_survive_the_setup_script_and_compose(tmp_path):
    (tmp_path / "cases").write_text("\n".join(AWKWARD) + "\n", encoding="utf-8")
    script = f"""set -euo pipefail; source {ROOT}/deploy/dotenv.sh; : >.env; n=0
while IFS= read -r v; do n=$((n+1)); put "V$n" "$v"; put "V$n" "$v"; value "V$n"; echo; done <cases"""
    out = subprocess.run(["bash", "-c", script], cwd=tmp_path, capture_output=True, text=True, check=True)
    assert out.stdout.splitlines() == AWKWARD
    if shutil.which("docker") is None:
        return
    (tmp_path / "docker-compose.yml").write_text("services: {x: {image: a, env_file: .env}}\n", encoding="utf-8")
    shown = subprocess.run(["docker", "compose", "config", "--format", "json"], cwd=tmp_path, capture_output=True,
                           text=True)  # fmt: skip
    if shown.returncode:  # no compose plugin here
        return
    seen = json.loads(shown.stdout)["services"]["x"]["environment"]
    assert [seen[f"V{i}"].replace("$$", "$") for i in range(1, len(AWKWARD) + 1)] == AWKWARD


def test_every_upload_route_passes_the_proxy(nginx):
    send, _ = nginx
    for path in ("/uploads", "/partners/me/temple-authorisations", "/bookings/abc/proof"):
        assert main.UPLOAD_PATH.fullmatch(API + path)
        assert send("POST", API + path, 300_000) == 201
        assert send("POST", API + path, 7 * 1024 * 1024) == 413


def test_the_image_holds_every_data_file_the_api_reads():
    assert "COPY data data" in (ROOT / "deploy/Dockerfile.api").read_text(encoding="utf-8")


def test_a_baby_born_today_in_india_is_accepted():
    place = {"latitude": 18.52, "longitude": 73.85}
    furthest = (datetime.now(UTC) + timedelta(hours=14)).date()
    assert BirthData(birth_date=furthest, **place).birth_date == furthest
    with pytest.raises(ValidationError):
        BirthData(birth_date=furthest + timedelta(days=1), **place)
    assert BirthData(birth_date=date(1990, 1, 1), country="IN", **place).country == "IN"
