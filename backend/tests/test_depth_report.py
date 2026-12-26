"""Change order 11: the depth sections, the sentence links (S10) and the interchangeability test."""

import re

import pytest
import yaml

from backend.app.part1 import build_part1
from backend.app.service import compute, person_of
from backend.narrator.composer import RulesNarrator
from backend.narrator.depth_section import PLACES, agreed
from backend.narrator.trace import Trace
from engine.career import rules as career_rules
from engine.depth import compute_depth, rules
from tools import interchangeability as ic

LANGS = ic.LANGS
# concrete risks and body complaints a care text may not name as something that will happen
RISKS = re.compile(
    r"\b(theft|thie[fv]|snake|sugar|chest|injur|wound|poison|fever|stomach|heart checked|kidney|bleed)", re.I
)


def built(lang: str, **birth):
    data = ic.request({**ic.births(1, 5)[0], **birth}, lang)
    chart, transits, report = compute(data.birth, ic.AS_OF)
    trace = Trace()
    part1 = build_part1(chart, transits, report, lang, person=person_of(data), trace=trace)
    analysis = RulesNarrator().narrate(chart, report, person_of(data), lang)
    return chart, part1, analysis, trace


@pytest.fixture(scope="module", params=LANGS)
def one(request):
    return (request.param, *built(request.param))


def test_depth_blocks_are_printed_in_order(one):
    _, _, part1, _, _ = one
    found = [b["id"] for b in part1["partb"]["blocks"] if b["id"] in PLACES]
    assert found == list(PLACES)
    houses = next(b for b in part1["partb"]["blocks"] if b["id"] == "houses12")
    assert len(houses["tables"][0]["rows"]) == 12 and 1 <= len(houses["groups"]) <= 3


def test_every_reading_sentence_is_linked_to_the_chart(one):
    _, _, part1, analysis, trace = one
    unlinked = [(s.id, x) for s in analysis.sections for p in s.paragraphs for x, conds, _ in p.links if not conds]
    assert unlinked == []
    lines = list(ic.texts(part1, [], one[0]))
    assert [(where, x) for where, x in lines if not trace.find(x) and x not in ic.fixed_lines()
            and x not in ic.disclaimers(one[0])] == []  # fmt: skip
    cited = {r for s in analysis.sections for p in s.paragraphs for *_, ids in p.links for r in ids}
    cited |= {r for x in lines if (hit := trace.find(x[1])) for r in hit[1]}
    career = {r["id"] for r in career_rules.load() if career_rules.verified(r)}  # change order 13
    assert cited and all(rules.get(r) or r in career for r in cited)


def test_a_rule_text_is_printed_once(one):
    lang, _, part1, analysis, _ = one
    said = [x for _, x in ic.texts(part1, analysis.model_dump()["sections"], lang)]
    for name in rules.FILES:
        for rule in rules.load(name):
            for field in ("text", "action"):
                text = (rule.get(field) or {}).get(lang)
                if text:
                    assert sum(text.rstrip(".।") in x for x in said) <= 1, rule["id"]


@pytest.mark.parametrize("lang", LANGS)
def test_unknown_birth_time_leaves_out_what_needs_it(lang):
    _, part1, analysis, _ = built(lang, time_accuracy="unknown", birth_time="12:00")
    blocks = {b["id"] for b in part1["partb"]["blocks"]}
    assert "houses12" in blocks and not blocks & {"antardasha", "pratyantar"}
    assert all(conds for s in analysis.sections for p in s.paragraphs for _, conds, _ in p.links)


def test_classical_care_texts_name_no_concrete_risk():
    for path in sorted(rules.ROOT.glob("*.yaml")):
        for rule in yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader):
            assert not RISKS.search(rule["text"]["en"]), rule["id"]


def test_interchangeability_over_random_charts():
    """Change order 12: with reasons, condition clauses, names and numbers taken out, at most the set share of a
    report's sentences may fit more than one chart in five, in any of the three languages (config/depth.yaml)."""
    limit = ic.config()["max_stripped"]
    for lang, result in ic.run(LANGS).items():
        assert result["stripped"]["score"] <= limit, f"{lang}: {result['stripped']['examples'][:5]}"



@pytest.mark.parametrize("lang", LANGS)
def test_a_goal_code_the_app_does_not_know_is_left_out(lang):
    birth = ic.births(1, 5)[0]
    data = ic.request(birth, lang)
    person = person_of(data).model_copy(update={"goals": ["goal_no_such_code"], "goals_text": ""})
    chart, _, report = compute(data.birth, ic.AS_OF)
    text = str(RulesNarrator().narrate(chart, report, person, lang).model_dump())
    assert "goal_no_such_code" not in text


def test_a_period_is_not_read_as_favourable_and_its_opposite():
    """The Antardasha table, held against the tone the plan prints for the same dates."""
    for birth in ic.births(12, 7):
        data = ic.request(birth, "en")
        chart, _, report = compute(data.birth, ic.AS_OF)
        for row in compute_depth(chart, ic.AS_OF)["antardashas"]:
            seen = {t.tone for t in report.tones if t.start < row["end"] and t.end > row["start"]}
            verdict = agreed(chart, row, report.tones)["verdict"]
            assert not (verdict == "favourable" and "prepare" in seen)
            assert not (verdict == "care" and "support" in seen)
