"""Change order 15: the guidance library, its coverage and the text rules."""

import subprocess
import sys
from datetime import date, time, timedelta
from pathlib import Path

import pytest

from backend.karma import library, textcheck
from backend.karma.chapter import chapter
from backend.karma.contract import card
from engine.chart import compute_chart
from engine.models import BirthInput

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import check_karma  # noqa: E402
import list_factor_ids  # noqa: E402


def test_every_factor_is_covered_once():
    assert check_karma.coverage_problems(library.entries(), list_factor_ids.groups()) == []


def test_coverage_reports_a_missing_factor():
    found = check_karma.coverage_problems(library.entries(), {"rules": ["no.such.rule"]})
    assert "no guidance entry for no.such.rule" in found


def test_entries_follow_the_text_rules():
    assert [p for e in library.entries() for p in check_karma.entry_problems(e)] == []


@pytest.mark.parametrize("text, lang, kind", [
    ("retention weak", "en", "short"),
    ("बुध अस्त आहे", "mr", "short"),
    ("Mercury combust Saturn mrita SAV house", "en", "jargon"),
    ("You can write down the figures before you decide.", "en", None),
])  # fmt: skip
def test_short_text_rule(text, lang, kind):
    assert textcheck.too_short(text, lang) == kind


@pytest.mark.parametrize("text, lang", [
    ("Avoid a big lot until you have more experience.", "en"),
    ("अनुभव येईपर्यंत मोठी रक्कम गुंतवू नका बरं.", "mr"),
    ("अनुभव होने तक बड़ा निवेश करने से पहले रुकें।", "hi"),
])  # fmt: skip
def test_scale_words_are_flagged(text, lang):
    assert any(p.startswith("scale word") for p in textcheck.problems(text, lang))


def test_card_checks_catch_fear_and_purchases():
    built = card(["c.mercury.combust"], "en").model_dump()
    assert textcheck.card_problems(built, "en") == []
    built["reduces"] = "This placement will destroy all of your savings."
    built["practice"] = {"text": "Buy a gold ring for this planet.", "source": ""}
    found = " ".join(textcheck.card_problems(built, "en"))
    assert "fear wording" in found and "practice: no source" in found and "practice: wording" in found


def test_the_older_libraries_carry_no_scale_words():
    """Their texts are printed in the same reports and quoted on cards (K2.4)."""
    bad = [(i, field, lang) for i in list_factor_ids.rule_factor_ids() for field in ("text", "action")
           for lang in textcheck.LANGS
           if textcheck.scale_words((library.record(i).get(field) or {}).get(lang, ""), lang)]  # fmt: skip
    assert not bad


def test_an_older_text_with_a_scale_word_is_not_quoted(monkeypatch):
    """Cards stay universal even if such a library slips."""
    rule = next(i for i in list_factor_ids.rule_factor_ids() if library.record(i).get("text"))
    said = {"mr": "तुम्ही मोठी रक्कम सांभाळताना थोडे सावध राहावे.", "hi": "आप बड़ी रकम सँभालते समय थोड़े सावधान रहें।",
            "en": "You may take extra care while handling a large sum."}  # fmt: skip
    record = {**library.record(rule), "text": said, "action": said}
    real = library.record
    monkeypatch.setattr(library, "record", lambda i: record if i == rule else real(i))
    for lang in textcheck.LANGS:
        assert textcheck.scale_words(said[lang], lang)
        built = card([rule], lang)
        assert textcheck.card_problems(built, lang) == []
        assert said[lang] not in [built.what, *built.actions]


def test_the_tool_passes():
    done = subprocess.run([sys.executable, "tools/check_karma.py"], cwd=ROOT, capture_output=True, text=True)
    assert done.returncode == 0, done.stdout[-2000:]


def test_the_chapter_finds_guidance_for_every_card():
    """K3A: the real library behind the personality chapter. card() raises MissingGuidance for an uncovered factor."""
    cards = 0
    for k in range(16):
        birth = BirthInput(birth_date=date(1950, 1, 1) + timedelta(days=1511 * k), birth_time=time((5 * k) % 24, 40),
                           latitude=18.52, longitude=73.86, utc_offset_minutes=330,
                           time_accuracy="unknown" if k == 0 else "exact")  # fmt: skip
        born = compute_chart(birth)
        for lang in textcheck.LANGS:
            for section in chapter(born, lang, date(2026, 6, 1))["sections"]:
                for block in section["blocks"]:
                    if block["type"] == "factor":
                        cards += 1
                        assert textcheck.card_problems(block, lang) == [], block["factor_id"]
    assert cards


def test_a_sign_name_is_not_the_banned_illness():
    assert textcheck.problems("The Moon sits in the sign Cancer at birth.", "en") == []
    assert textcheck.problems("This may bring cancer to your family members.", "en")
