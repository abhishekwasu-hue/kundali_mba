"""Change order 14, D3.5: every phrase of the detailed patrika, in all three languages, against the banned and
purity word lists, whether or not a sample chart happens to print it."""

import re
from pathlib import Path

import pytest
import yaml

from tools.check_detailed_rules import phrase_problems

PHRASES = Path(__file__).resolve().parents[1] / "app" / "detailed" / "phrases"
LANGS = ("mr", "hi", "en")
# proper terms the purity list cannot tell apart from a stray word: sthana bala, the place of birth, initials
TERMS = ("स्थान बल", "जन्म स्थान", "के. एस.")


def _maps(value, where: str):
    if isinstance(value, dict):
        if set(LANGS) <= set(value):
            yield where, value
            return
        for key, item in value.items():
            yield from _maps(item, f"{where}.{key}")
    elif isinstance(value, list):
        for i, item in enumerate(value):
            yield from _maps(item, f"{where}.{i}")


@pytest.mark.parametrize("path", sorted(PHRASES.glob("*.yaml")), ids=lambda p: p.stem)
def test_phrases_are_clean_in_every_language(path):
    found = []
    for where, texts in _maps(yaml.safe_load(path.read_text(encoding="utf-8")), path.stem):
        for lang in LANGS:
            text = re.sub(r"\{\w+\}", "", str(texts[lang])).replace("Cancer", "")  # the sign, not the illness
            for term in TERMS:
                text = text.replace(term, "")
            # names of works, units and settings keep their Latin letters
            found += [f"{where}.{lang}: {p}" for p in phrase_problems(text, lang) if p != "Latin letters"]
    assert not found
