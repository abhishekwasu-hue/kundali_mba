"""Change order 15: the guidance library, its coverage and the text rules."""

import subprocess
import sys
from pathlib import Path

import pytest

from backend.karma import library, textcheck
from backend.karma.contract import card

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


def test_an_older_text_with_a_scale_word_is_not_quoted():
    """Cards stay universal even where a library of an earlier change order is not."""
    bad = [(i, field, lang) for i in list_factor_ids.rule_factor_ids() for field in ("text", "action")
           for lang in textcheck.LANGS
           if textcheck.scale_words((library.record(i).get(field) or {}).get(lang, ""), lang)]  # fmt: skip
    assert bad  # if the older libraries are cleaned, this test can go
    for i, _, lang in bad:
        built = card([i], lang)
        assert textcheck.card_problems(built, lang) == []
        assert built.what != built.why


def test_the_tool_passes():
    done = subprocess.run([sys.executable, "tools/check_karma.py"], cwd=ROOT, capture_output=True, text=True)
    assert done.returncode == 0, done.stdout[-2000:]
