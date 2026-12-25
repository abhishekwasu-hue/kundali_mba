# ruff: noqa: F811 - fixtures imported from the other test files are parameter names here
"""Module upload: the person's own kundli. Shares the database and helpers of test_money.py. All people here are
made up."""

import io
import json
import random
import zipfile
import zlib
from datetime import timedelta

import pytest
from pypdf import PdfReader, PdfWriter
from sqlalchemy import select

from backend import i18n
from backend.app import db, heavy, main, privacy
from backend.app.pdf import html_to_pdf
from backend.app.security import decrypt_bytes
from backend.app.upload import files, prefill, report, routes
from backend.app.upload.models import KundliUpload
from backend.narrator import signs
from backend.narrator.validator import validate_signs
from backend.tests.test_money import admin, client, count, sign_in, uid, user  # noqa: F401 - fixtures
from backend.tools import gen_openapi
from engine.constants import PLANETS

API = "/api/v1"
U = f"{API}/uploads"
# signs of a made-up chart (0 = Aries)
PLANET_SIGNS = {"sun": 4, "moon": 9, "mars": 0, "mercury": 4, "jupiter": 2, "venus": 5, "saturn": 9, "rahu": 9,
                "ketu": 3}  # fmt: skip
POSITIONS = {"lagna": 6, "planets": PLANET_SIGNS}


def picture(kind: str = "PNG", size=(40, 30)) -> bytes:
    """A small picture built by hand: the server only reads the size from the header."""
    width, height = size
    if kind == "PNG":
        header = b"IHDR" + width.to_bytes(4, "big") + height.to_bytes(4, "big") + bytes([8, 2, 0, 0, 0])
        ihdr = (13).to_bytes(4, "big") + header + zlib.crc32(header).to_bytes(4, "big")
        return b"\x89PNG\r\n\x1a\n" + ihdr + bytes(4) + b"IEND" + zlib.crc32(b"IEND").to_bytes(4, "big")
    if kind == "JPEG":
        frame = b"\xff\xc0\x00\x0b\x08" + height.to_bytes(2, "big") + width.to_bytes(2, "big") + b"\x01\x01\x11\x00"
        return b"\xff\xd8" + frame + b"\xff\xda\x00\x02\xff\xd9"
    body = bytes(4) + (width - 1).to_bytes(3, "little") + (height - 1).to_bytes(3, "little")
    chunk = b"VP8X" + len(body).to_bytes(4, "little") + body
    return b"RIFF" + (4 + len(chunk)).to_bytes(4, "little") + b"WEBP" + chunk


def blank_pdf(pages: int = 1, password: str = "") -> bytes:
    writer, out = PdfWriter(), io.BytesIO()
    for _ in range(pages):
        writer.add_blank_page(200, 300)
    if password:
        writer.encrypt(password, algorithm="RC4-128")
    writer.write(out)
    return out.getvalue()


def consent(client, headers):
    for purpose in ("age", "storage"):
        assert client.post(f"{API}/me/consents", json={"purpose": purpose, "version": "1"},
                           headers=headers).status_code == 201  # fmt: skip


def send(client, headers, data: bytes, kind: str):
    return client.post(U, content=data, headers=(headers or {}) | {"Content-Type": kind})


def reading(client, headers, **changes):
    body = {"name": "Asha Test", "positions": POSITIONS, "lang": "mr", "consent_age": True, "consent_storage": True}
    return client.post(f"{U}/reading", json=body | changes, headers=headers)


@pytest.fixture
def person(client, user):
    consent(client, user)
    return user


def test_files_are_checked_by_content_and_stored_encrypted(client, user):
    assert send(client, user, picture(), "image/png").json()["detail"] == "needConsent"
    consent(client, user)
    for kind, mime in (("PNG", "image/png"), ("JPEG", "image/jpeg"), ("WEBP", "image/webp")):
        reply = send(client, user, picture(kind), mime)
        assert reply.status_code == 201, reply.text
        assert reply.json()["type"] == mime and reply.json()["prefill"] == {}
    for data, mime in (
        (b"GIF89a....", "image/gif"), (picture(), "image/jpeg"), (b"<html></html>", "image/png"),
        (b"%PDF-1.7 broken", "application/pdf"), (b"\x89PNG\r\n\x1a\nnot really", "image/png"),
        (blank_pdf(11), "application/pdf"), (blank_pdf(1, "x"), "application/pdf"),
        (picture(size=(7000, 7000)), "image/png"),
    ):  # fmt: skip
        reply = send(client, user, data, mime)
        assert reply.status_code == 415 and reply.json()["detail"] == "uploadBadFile", (mime, reply.text)
    big = picture() + b"\x00" * files.MAX_FILE
    assert send(client, user, big, "image/png").status_code == 413
    assert send(client, None, picture() + b"\x00" * 100_000, "image/png").status_code == 413  # no token: 32 KB
    with db.session() as s:
        row = s.scalars(select(KundliUpload)).first()
        assert b"PNG" not in row.file[:40] and decrypt_bytes(row.file)[:1] in (b"\x89", b"\xff", b"R")


def test_pages_are_pictures_and_only_the_owner_sees_them(client, person, monkeypatch):
    made = send(client, person, blank_pdf(2), "application/pdf").json()
    assert made["pages"] == 2
    page = client.get(f"{U}/{made['id']}/page/2", headers=person)
    assert page.status_code == 200 and page.headers["content-type"] == "image/png"
    assert page.content.startswith(b"\x89PNG") and page.headers["content-security-policy"] == "sandbox"
    assert client.get(f"{U}/{made['id']}/page/3", headers=person).status_code == 404
    other = sign_in(client, monkeypatch, "other-upload@example.com")
    for path in ("", "/page/1", "/pdf-key", "/pdf"):
        assert client.get(f"{U}/{made['id']}{path}", headers=other).status_code == 404
    assert client.delete(f"{U}/{made['id']}", headers=other).status_code == 404
    assert client.delete(f"{U}/{made['id']}", headers=person).status_code == 204
    assert count(KundliUpload) == 0


def test_the_limit_per_account(client, person):
    for _ in range(10):
        assert send(client, person, picture(), "image/png").status_code == 201
    assert send(client, person, picture(), "image/png").json()["detail"] == "uploadLimit"
    assert reading(client, person).json()["detail"] == "uploadLimit"


ROWS = ("<p>नाव: चाचणी</p><p>अहवाल दिनांक: ०१/०१/२०२०</p><p>जन्म तारीख: १५/०८/१९९०</p><p>जन्म वेळ: सकाळी १०:३०</p>"
        "<p>जन्म ठिकाण: पुणे</p>")  # fmt: skip


@pytest.mark.parametrize(("rows", "expected"), [
    (ROWS, {"birth_date": "1990-08-15", "birth_time": "10:30"}),
    ("<p>जन्म तिथि: 15 अगस्त 1990</p><p>जन्म समय: शाम 6.30</p><p>जन्म स्थान: नागपुर</p>",
     {"birth_date": "1990-08-15", "birth_time": "18:30", "place_name": "नागपुर"}),
    ("<p>Date of Birth: 15 August 1990</p><p>Time of Birth: 06:30 PM</p><p>Place of Birth: Nagpur</p>",
     {"birth_date": "1990-08-15", "birth_time": "18:30", "place_name": "Nagpur"}),
])  # fmt: skip
def test_birth_details_are_read_from_a_text_layer(client, person, rows, expected):
    made = send(client, person, html_to_pdf(f"<meta charset=utf-8>{rows}"), "application/pdf")
    assert made.status_code == 201, made.text
    found = made.json()["prefill"]
    assert {k: found.get(k) for k in expected} == expected


def test_the_parser():
    assert prefill.prefill(["DOB : 1990-08-15\nBirth Time: 23:05"]) == {
        "birth_date": "1990-08-15", "birth_time": "23:05"}  # fmt: skip
    assert prefill.prefill(["जन्मवेळ\nरात्री १२:१५"]) == {"birth_time": "00:15"}
    assert prefill.prefill(["दिनांक: ०१/०१/२०२०", "Doberman 01/01/2001", "DOB: 31/02/1990"]) == {}


def test_day_part_words_are_whole_words():
    for text, time in (("10:30 (भारतीय प्रमाण वेळ)", "10:30"), ("१०:३० रात्री", "22:30"), ("रात्री१२:१५", "00:15")):
        assert prefill.parse_time(text) == time, text


def test_a_damaged_text_layer_gives_nothing_that_cannot_be_sent():
    found = prefill.prefill(["Place of Birth: Pu\ud800ne\x07"])
    assert found == {"place_name": "Pune"}


@pytest.mark.parametrize("name", ["sign", "house", "of", "Cancer", "रास", "{first}", "death"])
def test_a_name_that_is_also_a_word_of_the_text(client, person, name):
    made = reading(client, person, name=name, lang="en")
    assert made.status_code == 201, made.text
    text = json.dumps(made.json()["reading"]["sections"], ensure_ascii=False)
    assert name in text and (name == "{first}" or "{first}" not in text)


def test_files_have_their_own_slots(client, person):
    with heavy.slot(), heavy.slot():
        assert send(client, person, picture(), "image/png").status_code == 201
    with heavy.file_slot(), heavy.file_slot():
        assert send(client, person, picture(), "image/png").json()["detail"] == "busy"


def test_guests_of_one_address_may_store_only_so_much_a_day(client, monkeypatch):
    monkeypatch.setattr(routes, "GUEST_MB_A_DAY", 1)
    token = client.post(f"{API}/auth/guest").json()["token"]
    guest = {"Authorization": f"Bearer {token}"}
    consent(client, guest)
    assert send(client, guest, picture(), "image/png").status_code == 201
    assert send(client, guest, picture(), "image/png").json()["detail"] == "rateLimited"


def test_an_expired_reading_has_no_pdf(client, person):
    made = reading(client, person).json()
    key = client.get(f"{U}/{made['id']}/pdf-key", headers=person).json()["key"]
    with db.session() as s:
        s.get(KundliUpload, made["id"]).expires_at = db.now() - timedelta(minutes=1)
        s.commit()
    assert client.get(f"{U}/{made['id']}/pdf?key={key}").status_code == 404


def test_the_reader_can_write_no_file_and_the_notice_names_uploads(client):
    source = files.WORKER.read_text(encoding="utf-8")
    assert "RLIMIT_FSIZE" in source and "RLIMIT_CORE" in source
    for lang, word in (("mr", "अपलोड"), ("hi", "अपलोड"), ("en", "upload")):
        assert word in client.get(f"{API}/privacy", params={"lang": lang}).json()["body"]
        assert word in client.get(f"{API}/legal/privacy", params={"lang": lang}).text


def test_reading_explains_only_what_signs_support(client, person):
    made = reading(client, person)
    assert made.status_code == 201, made.text
    body = made.json()["reading"]
    assert [s["id"] for s in body["sections"]] == [
        "given", "personality", "career", "money", "learning", "family", "partnership", "health_mind", "together",
        "closing"]  # fmt: skip
    assert body["chart"]["lagna_sign"] == 6
    text = " ".join(p["text"] for s in body["sections"][1:] for p in s["paragraphs"])
    for word in ("दशा", "प्रत्यंतर", "गोचर", "नवमांश", "अंश", "चरण"):
        assert word not in text, word
    with db.session() as s:
        assert "Asha" not in s.scalars(select(KundliUpload)).one().data_enc
    listed = client.get(U, headers=person).json()["items"]
    assert listed[0]["has_reading"] and listed[0]["name"] == "Asha Test"


def test_reading_goes_with_the_uploaded_file(client, person):
    upload_id = send(client, person, picture(), "image/png").json()["id"]
    assert reading(client, person, upload_id=upload_id).json()["id"] == upload_id
    assert count(KundliUpload) == 1


@pytest.mark.parametrize(("change", "code"), [
    ({"ketu": 4}, "uploadNodes"), ({"mercury": 8}, "uploadMercury"), ({"venus": 9}, "uploadVenus"),
])  # fmt: skip
def test_impossible_positions_are_refused(client, person, change, code):
    reply = reading(client, person, positions={"lagna": 0, "planets": PLANET_SIGNS | change})
    assert reply.status_code == 422 and reply.json()["detail"] == code
    assert i18n.t(code, "mr")


def test_readings_pass_the_checks_for_many_charts():
    chance = random.Random(7)
    for number in range(150):
        sun = chance.randrange(12)
        rahu = chance.randrange(12)
        planets = {p: chance.randrange(12) for p in PLANETS} | {
            "sun": sun, "mercury": (sun + chance.choice((-1, 0, 1))) % 12,
            "venus": (sun + chance.randrange(-2, 3)) % 12, "rahu": rahu, "ketu": (rahu + 6) % 12}  # fmt: skip
        assert signs.impossible(planets) is None
        lagna, lang = chance.randrange(12), ("mr", "hi", "en")[number % 3]
        analysis = signs.reading(lagna, planets, "Asha Test", lang)
        assert validate_signs(analysis, lang, {lagna, *planets.values()}, "Asha") == {}, (lagna, planets, lang)


def test_the_pdf(client, person):
    for lang in ("mr", "hi", "en"):
        made = reading(client, person, lang=lang).json()
        key = client.get(f"{U}/{made['id']}/pdf-key", headers=person).json()["key"]
        reply = client.get(f"{U}/{made['id']}/pdf?key={key}")
        assert reply.status_code == 200 and reply.headers["content-type"] == "application/pdf"
        assert len(PdfReader(io.BytesIO(reply.content)).pages) >= 2
    assert client.get(f"{U}/{made['id']}/pdf?key=1.bad").status_code == 401
    assert "<script>" not in report.render_reading_html(
        made["reading"] | {"name": "<script>x</script>"})  # fmt: skip


def test_compare_shows_differences_without_calling_either_wrong(client, person):
    birth = {"birth_date": "1990-08-15", "birth_time": "10:30", "latitude": 18.5204, "longitude": 73.8567,
             "place_name": "X"}  # fmt: skip
    reply = client.post(f"{U}/compare", json={"birth": birth, "positions": POSITIONS}, headers=person).json()
    ours = {d["point"]: d["ours"] for d in reply["differences"]}
    mine = {"lagna": ours.get("lagna", POSITIONS["lagna"]),
            "planets": {p: ours.get(p, s) for p, s in PLANET_SIGNS.items()}}  # fmt: skip
    same = client.post(f"{U}/compare", json={"birth": birth, "positions": mine}, headers=person).json()
    assert same == {"differences": [], "reasons": []}
    other = mine | {"lagna": (mine["lagna"] + 1) % 12}
    reply = client.post(f"{U}/compare", json={"birth": birth, "positions": other}, headers=person).json()
    assert [d["point"] for d in reply["differences"]] == ["lagna"] and reply["reasons"] == ["time", "place"]
    unknown = client.post(f"{U}/compare", json={"birth": birth | {"time_accuracy": "unknown"}, "positions": other},
                          headers=person).json()  # fmt: skip
    assert "lagna" not in [d["point"] for d in unknown["differences"]]
    assert count(KundliUpload) == 0


def test_export_erasure_and_deletion(client, person):
    original = picture()
    send(client, person, original, "image/png")
    reading(client, person)
    with db.session() as s:
        archive = zipfile.ZipFile(io.BytesIO(privacy.build_zip(s, uid(client, person))))
        assert archive.read("uploads/kundli-1.png") == original
        rows = json.loads(archive.read("data.json"))["kundli_uploads"]
        assert any(r["data"] and r["data"]["name"] == "Asha Test" for r in rows)
    assert client.delete(f"{API}/me/consents/storage?erase=true", headers=person).status_code in (200, 204)
    assert count(KundliUpload) == 0
    consent(client, person)
    send(client, person, original, "image/png")
    with db.session() as s:
        privacy.delete_account(s, s.get(db.User, uid(client, person)))
    assert count(KundliUpload) == 0


def test_a_guests_upload_expires_and_follows_the_account(client):
    token = client.post(f"{API}/auth/guest").json()["token"]
    guest = {"Authorization": f"Bearer {token}"}
    consent(client, guest)
    send(client, guest, picture(), "image/png")
    with db.session() as s:
        row = s.scalars(select(KundliUpload)).one()
        assert row.expires_at > db.now() + timedelta(days=1)
        privacy.purge(s)
        assert count(KundliUpload) == 1
        privacy.purge(s, db.now() + timedelta(days=400))
    assert count(KundliUpload) == 0


def test_the_flag_turns_the_module_off(client, person):
    with db.session() as s:
        s.add(db.FeatureFlag(name="kundli_upload", enabled=False))
        s.commit()
    assert client.get(U, headers=person).status_code == 404
    assert "kundli_upload" not in client.get(f"{API}/meta").json()["features"]


def test_the_route_is_known_to_the_body_limit_and_nginx():
    assert main.UPLOAD_PATH.fullmatch(U) and not main.UPLOAD_PATH.fullmatch(f"{U}/reading")


def test_openapi_upload_is_current():
    assert gen_openapi.PATH_UPLOAD.read_text(encoding="utf-8") == gen_openapi.document_upload()
