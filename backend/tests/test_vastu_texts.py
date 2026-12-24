import re
from pathlib import Path

import pytest
import yaml

from tools.lint_free import LEARN, vastu_texts, word_problems

ROOT = Path(__file__).resolve().parents[2] / "content"
LANGS = ("mr", "hi", "en")
# Change order section 4, as stems at the start of a word (so निरोगी, समाधानाशी and नेहमी pass).
FORBIDDEN = {
    "mr": r"मृत्यू|मरण|आजार|रोग|अपघात|गरिबी|दारिद्र्य|(?:वि)?नाश|शाप|हमी|हमखास|बरे हो|दोष",
    "hi": r"मृत्यु|मौत|बीमार|रोग|दुर्घटना|गरीबी|ग़रीबी|दरिद्र|(?:वि)?नाश|श्राप|गारंटी|इलाज|दोष",
    "en": r"\bdeath|\bdie[sd]?\b|\bdisease|\bill(ness)?\b|\baccident|\bpoverty|\bcure|\bguarante|\bdestr[ou]|\bdosha",
}
STRUCTURE = {"mr": r"भिंती", "hi": r"दीवारों|दीवार में", "en": r"\bwalls\b|moving anything"}
PROFESSIONAL = {
    "mr": r"पात्र (वास्तुविशारद|अभियंत)",
    "hi": r"योग्य (वास्तुकार|इंजीनियर)",
    "en": r"qualified (architect|engineer)",
}


def ids(node):
    """Every vastu.* text id used in a rule or data file."""
    if isinstance(node, dict):
        for value in node.values():
            yield from ids(value)
    elif isinstance(node, list):
        for value in node:
            yield from ids(value)
    elif isinstance(node, str) and re.fullmatch(r"vastu\.[a-z0-9_.]+", node):
        yield node


def test_the_three_files_have_identical_keys():
    mr, hi, en = (vastu_texts(lang) for lang in LANGS)
    assert list(mr) == list(hi) == list(en)


def test_every_id_used_by_the_library_has_a_text():
    used = {i for f in (ROOT / "vastu").glob("**/*.yaml") if f.parent.name != "text"
            for i in ids(yaml.safe_load(f.read_text(encoding="utf-8")))}  # fmt: skip
    assert used and used <= set(vastu_texts("en"))


@pytest.mark.parametrize("lang", LANGS)
def test_vastu_wording(lang):
    texts = vastu_texts(lang)
    slugs = [s for s in LEARN if s.startswith("vastu-")]
    bodies = {s: (ROOT / "learn" / lang / f"{s}.md").read_text(encoding="utf-8") for s in slugs}
    for key, text in {**texts, **bodies}.items():
        assert text.strip(), key
        assert not re.search(rf"(?<![\w\u0900-\u097F])(?:{FORBIDDEN[lang]})", text, re.I), key
    for key, text in texts.items():
        assert word_problems(text, lang) == [], key
        if key.startswith("vastu.rule.") or key.startswith("vastu.fix."):
            assert text.endswith("।" if lang == "hi" else "."), key
        if key.startswith("vastu.fix.") and re.search(STRUCTURE[lang], text):
            assert re.search(PROFESSIONAL[lang], text), key
