# ruff: noqa: F811 - fixtures imported from the other test files are parameter names here
"""Minor defects of the independent review (docs/review/INDEPENDENT_REVIEW.md): UI-12, UI-14, UI-17, GEN-5."""

import re
from pathlib import Path

import yaml

from backend.app import db
from backend.app.part1 import _source
from backend.tests.test_consult import API, ok, refused
from backend.tests.test_money import admin, client, sign_in  # noqa: F401 - fixtures

ROOT = Path(__file__).resolve().parents[2]


def test_ui12_a_reference_is_written_in_the_readers_language():
    assert _source("BPHS ch. 36 v. 3-4", "en") == "BPHS ch. 36 v. 3-4"
    for source in ("BPHS ch. 34 and 39", "Saravali ch. 15", "Phaladeepika ch. 7 v. 26-30"):
        for lang in ("mr", "hi"):
            assert not re.search(r"[A-Za-z0-9]", _source(source, lang)), _source(source, lang)


def test_ui14_admin_table_columns_have_names():
    strings = yaml.safe_load((ROOT / "backend" / "i18n" / "strings.yaml").read_text(encoding="utf-8"))
    columns = ("lines", "address", "return_reason", "price_paise", "state", "booked", "created_at")
    assert [c for c in columns if f"adm_f_{c}" not in strings] == []


def test_ui17_a_missing_page_of_the_site_is_a_page(client):
    with db.session() as s:
        s.merge(db.FeatureFlag(name="public_site", enabled=True))
        s.commit()
    for path in ("/mr/nothing", "/en/legal/nothing", "/hi/horoscope/nothing"):
        reply = client.get(path, headers={"accept": "text/html"})
        lang = path.split("/")[1]
        assert reply.status_code == 404 and reply.headers["content-type"].startswith("text/html"), path
        assert f'<html lang="{lang}">' in reply.text and f'href="/{lang}"' in reply.text
    assert client.get(f"{API}/nothing").json() == {"detail": "Not Found"}
    assert client.get("/nothing").json() == {"detail": "Not Found"}  # not a browser


def test_gen5_the_apply_screen_can_ask_without_an_error(client, monkeypatch, admin):
    me = sign_in(client, monkeypatch, "new@example.com")
    assert ok(client.get(f"{API}/astrologer/status?probe=1", headers=me)) == {"applied": False}
    refused(client.get(f"{API}/astrologer/status", headers=me), 404, "notAstrologer")
