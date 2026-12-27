import pytest

from backend.karma import library
from backend.karma.contract import MissingGuidance, card


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_card(lang):
    for entry in library.entries():
        ids = [*entry.applies_to.rule_ids, *entry.applies_to.conditions]
        out = card(ids, lang)
        assert out.type == "factor" and 2 <= len(out.actions) <= 4 and out.what and out.why
        assert bool(out.practice) == bool(entry.practice_ref)
        short = card(ids, lang, {"compact": True})
        assert len(short.actions) == 1 and short.practice is None


def test_rule_text_and_action_lead():
    out = card(["bl.02.12"], "en")
    rule = library.record("bl.02.12")
    assert out.what == rule["text"]["en"] and out.actions[0] == rule["action"]["en"]
    assert out.source.startswith("BPHS 24")


def test_missing():
    with pytest.raises(MissingGuidance):
        card(["no.such.id"], "en")
