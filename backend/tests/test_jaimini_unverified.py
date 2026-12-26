"""Change order 12, B: a Jaimini rule that could not be verified in the source text reaches the astrologer only."""

import json
import re

import pytest

from backend.app.part1 import build_part1
from backend.app.service import compute, person_of
from backend.narrator import depth_section
from backend.narrator.composer import RulesNarrator
from backend.narrator.trace import Trace
from engine.depth import compute_depth, rules
from tools import interchangeability as ic

UNVERIFIED = {r["id"]: r for r in rules.load("jaimini") if r["source"]["status"] != "read"}


def test_depth_rule_ids_hold_only_verified_jaimini_rules():
    assert UNVERIFIED
    for birth in ic.births(40, 5):
        chart = compute(ic.request(birth, "en").birth, ic.AS_OF)[0]
        layer = compute_depth(chart, ic.AS_OF)["jaimini"]
        for item in [*layer["karakas"], *layer["points"].values()]:
            assert not set(item["rule_ids"]) & set(UNVERIFIED)
            assert set(item["unverified_rule_ids"]) <= set(UNVERIFIED)


@pytest.mark.parametrize("lang", ic.LANGS)
def test_customer_report_and_answers_never_carry_an_unverified_rule(lang):
    """The report and the answers, which the web page, the app and the PDF all print; the astrologer's view does
    carry them, so the charts used here do match such rules."""
    for birth in ic.births(3, 5):
        data = ic.request(birth, lang)
        data.questions = [data.questions[0].model_copy(update={"category": c}) for c in ("career", "business")]
        data.questions += [data.questions[0].model_copy(update={"category": "marriage"})]
        chart, transits, report = compute(data.birth, ic.AS_OF)
        trace = Trace()
        part1 = build_part1(chart, transits, report, lang, person=person_of(data), trace=trace)
        answers = RulesNarrator().narrate(chart, report, person_of(data), lang).model_dump(mode="json")
        said = json.dumps([part1, answers], ensure_ascii=False, default=str)
        words = {i: [r[f][lang].rstrip(".।") for f in ("text", "action")] for i, r in UNVERIFIED.items()}
        assert not [i for i, texts in words.items() if any(x in said for x in texts)]
        assert not set(UNVERIFIED) & set(re.findall(r"jm\.[a-z0-9_]+\.[a-z0-9]+", said))
        assert depth_section.unverified_jaimini(chart, ic.AS_OF, lang)["lines"]
