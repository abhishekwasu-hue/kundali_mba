"""Findings of the change order 15 review (docs/review/PROMPT_15_REVIEW.md). All births are fictional."""

import sys
from functools import lru_cache
from pathlib import Path

import pytest

from backend import i18n
from backend.karma import textcheck
from backend.karma.contract import card
from backend.narrator import karma_cards

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import detailed_regression  # noqa: E402
import karma_regression  # noqa: E402

LANGS = ("mr", "hi", "en")
PEOPLE = 6


@lru_cache
def _report(k: int, lang: str) -> dict:
    return karma_regression.report_of(detailed_regression.people(PEOPLE)[k], lang)


def _cards(node) -> list[dict]:
    if isinstance(node, list):
        return [c for x in node for c in _cards(x)]
    if isinstance(node, dict):
        return [node] if node.get("type") == "factor" else [c for x in node.values() for c in _cards(x)]
    return []


@pytest.mark.parametrize("lang", LANGS)
def test_every_short_card_has_its_full_card_and_no_section_is_empty(lang):
    for k in range(PEOPLE):
        data = _report(k, lang)
        cards = _cards(data)
        full = {c["factor_id"] for c in cards if not c["compact"]}
        assert {c["factor_id"] for c in cards} <= full, f"birth {k}: only short cards"
        nature = next(b for b in data["part1"]["partb"]["blocks"] if b["id"] == "nature")
        assert all(g["lines"] or g["cards"] for g in nature["groups"]), f"birth {k}: an empty heading"


@pytest.mark.parametrize("case_id", ["r_unknown_time_01", "r_unknown_time_03", "r_unknown_time_20"])
def test_without_a_birth_time_every_short_card_has_its_full_card(case_id):
    case = next(c for c in detailed_regression.people(300) if c["id"] == case_id)
    cards = _cards(karma_regression.report_of(case, "en"))
    assert {c["factor_id"] for c in cards} <= {c["factor_id"] for c in cards if not c["compact"]}


def test_a_short_card_never_takes_the_place_of_the_full_one():
    full = {"factor_id": "g.x", "what": "w", "compact": False, "actions": ["a", "b"], "practice": None}
    groups = [[full | {"compact": True, "actions": ["a"]}], [dict(full)]]
    karma_cards.compact(groups, "en")
    assert [c["compact"] for g in groups for c in g] == [True, False]


@pytest.mark.parametrize("lang", LANGS)
def test_no_interpretive_item_of_a_report_is_short(lang):
    """K1.4 on what is printed, not only on the library."""
    for k in range(PEOPLE):
        data = _report(k, lang)
        items: list[str] = []
        sections = [*data["part1"]["partb"]["blocks"], *data["sections"]]
        karma_regression.walk(sections, items, [], [])
        assert not [x for x in items if karma_regression.short(x, lang)]


@pytest.mark.parametrize("lang", LANGS)
def test_card_stands_alone_names_the_chart_fact_and_its_source_is_in_the_language(lang):
    made = card(["ps.sun.cancer.2"], lang)
    assert not made.what.startswith(textcheck._CONTINUES[lang][0])
    assert i18n.sign(3, lang) in made.why
    lord = card(["ph.sun.01.2"], lang)
    assert i18n.planet("sun", lang) in lord.why
    if lang != "en":
        assert textcheck.problems(made.source.replace(".", " "), lang).count("Latin letters") == 0


@pytest.mark.parametrize(
    ("text", "lang", "wanted"),
    # ordinals are written as words everywhere (Opus audit), no longer as a digit with a suffix
    [("१व्या भावाचा", "mr", "पहिल्या भावाचा"), ("२व्या चरणात", "mr", "दुसऱ्या चरणात"),
     ("१२व्या भावात", "mr", "बाराव्या भावात"), ("२वें चरण", "hi", "दूसरे चरण"),
     ("११वें भाव", "hi", "ग्यारहवें भाव")],  # fmt: skip
)
def test_ordinals(text, lang, wanted):
    assert textcheck.ordinals(text, lang) == wanted


def test_the_offset_note_claims_experience_only_when_a_record_was_given():
    assert karma_cards.offset_key(["moon"]) == "karmaOffsetResilience"
    assert karma_cards.offset_key(["track.years_in_field"]) == "karmaOffsetTrack"
    assert karma_cards.offset_key(["moon", "track.systems"]) == "karmaOffsetNote"
    for lang in LANGS:
        assert not textcheck.problems(i18n.t("karmaOffsetResilience", lang), lang)
        for key in ("karmaCondCurrentLevel", "karmaCondOwnRules", "karmaCondRest"):
            assert not textcheck.problems(i18n.t(key, lang), lang)


def test_tempered_reading_in_a_table_leaves_past_periods_alone():
    table = {"rows": [["A", "needs care"], ["B", "needs care"], ["C - D: go carefully", "mixed"]]}
    assert karma_cards.relabel(table, ("needs care", "go carefully"), "Challenging", skip={0})
    assert table["rows"] == [["A", "needs care"], ["B", "Challenging"], ["C - D: Challenging", "mixed"]]


def test_a_relabelled_answer_table_carries_the_conditions_in_every_language():
    from backend.app.schemas import KundliRequest
    from backend.app.service import compute, person_of
    from backend.narrator.composer import RulesNarrator

    case = next(c for c in detailed_regression.people(40) if c["id"] == "r_uniform_17")
    data = KundliRequest(
        name=case["name"], birth=case["birth"] | {"birth_date": "2000-01-01"}, lang="en", consent_age=True,
        consent_storage=True, karma={"track": {"years_in_field": 12, "past_results": "good"}},
        questions=[{"category": "career", "text": "What direction should my career take?"}],
    )  # fmt: skip
    data.birth = data.birth.model_copy(update=case["birth"])
    chart, _, report = compute(data.birth, case["as_of"])
    for lang in LANGS:
        sections = RulesNarrator().narrate(chart, report, person_of(data), lang, only=["question_1"]).sections
        label = i18n.t("karmaConsolidate", lang)
        relabelled = [t for s in sections for t in s.tables if any(label in c for r in t.rows for c in r)]
        assert relabelled and all(label in t.note for t in relabelled)


@pytest.mark.parametrize("lang", LANGS)
def test_the_note_under_a_career_table_uses_the_words_of_that_table(lang):
    from backend.narrator import career_section

    note = karma_cards.note("career_tone", lang)
    assert all(word[lang] in note for word in career_section.phrases()["tone"].values())
    for block in _report(0, lang)["part1"]["partb"]["blocks"]:
        if block["id"] in ("career_timing", "career_advice"):
            assert all(t["note"] == note for t in block["tables"])


def test_a_card_names_the_level_of_the_period_lord():
    """B1217: two lords of two levels are not both "lord of this period"; one planet at two levels is said once."""
    deck = karma_cards.Deck.__new__(karma_cards.Deck)
    deck.lang = "en"
    two = deck.chart_why(["c.md.saturn.house_from_lagna.4", "c.ad.mercury.house_from_lagna.7"])
    assert "Saturn, the mahadasha lord, sits in house 4" in two and "Mercury, the antardasha lord" in two
    one = deck.chart_why(["c.md.saturn", "c.ad.saturn"])
    assert one.count("Saturn") == 1 and "mahadasha and antardasha lord" in one
    assert "sits in house 4 and rules house 9" in deck.chart_why(
        ["c.ad.saturn.house_from_lagna.4", "c.ad.saturn.rules_house.9"])  # fmt: skip
