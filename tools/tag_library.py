"""Give every library sentence its topic tags (change order 10, A9).

    python tools/tag_library.py            # write content/interpretations/sentence_tags.yaml
    python tools/tag_library.py --check    # fail when the file does not match the library

The three languages translate one another sentence for sentence, so a sentence has one set of tags: a subject is
taken when at least two languages speak of it (content/questions/subjects.yaml), else the sentence is "general".
A lifestyle tip in an entry that has nothing to do with health has no link to its factor: it is "removed" and no
report uses it. Corrections by hand go in OVERRIDES, never in the written file.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.narrator import questions  # noqa: E402
from backend.narrator.library import BANDS, LANGS, expected_keys, library  # noqa: E402
from backend.narrator.rules import tips_in  # noqa: E402

OUT = ROOT / "content" / "interpretations" / "sentence_tags.yaml"
SUBJECTS = ("career", "money", "education", "marriage", "children", "home", "health", "travel", "spiritual")
# entries whose factor speaks of body, mind or daily routine, where a lifestyle tip follows from the factor
HEALTH_KEYS = re.compile(
    r"(_house_(1|6)$)|(^lord_(1|6)_in_)|(^sav_house_(1|6)$)|(^topic_health$)|^(exercise|meditation)_"
)
# "key/band/index": tags, where the word rule reads a sentence wrongly
OVERRIDES: dict[str, list[str]] = {}
# a sentence about the reader's customers is about work, whatever words the subject lists know
WORK_ONLY = re.compile(r"\b(clients?|customers?)\b", re.I)


def tags_of(key: str, band: str, i: int) -> list[str]:
    if f"{key}/{band}/{i}" in OVERRIDES:
        return OVERRIDES[f"{key}/{band}/{i}"]
    texts = {lang: library(lang)[key][band][i] for lang in LANGS}
    if not HEALTH_KEYS.search(key) and any(tips_in(t, lang) for lang, t in texts.items()):
        return ["removed"]
    data = questions._data("subjects.yaml")
    found = []
    for subject in SUBJECTS:
        spoken = sum(
            any(questions._speaks(w, texts[lang].lower(), lang) for w in data[lang][subject]) for lang in LANGS
        )
        if spoken >= 2:
            found.append(subject)
    if WORK_ONLY.search(texts["en"]):
        found.append("career")
    return list(dict.fromkeys(found)) or ["general"]


def build() -> str:
    out = ["# Topic tags of every library sentence (A9). Written by tools/tag_library.py; do not edit by hand."]
    for name in expected_keys():
        for key in expected_keys()[name]:
            rows = ", ".join(
                f"{band}: [" + ", ".join("[" + ", ".join(tags_of(key, band, i)) + "]"
                                         for i in range(len(library("en")[key][band]))) + "]"
                for band in BANDS
            )  # fmt: skip
            out.append(f"{key}: {{{rows}}}")
    return "\n".join(out) + "\n"


def main(argv: list[str]) -> int:
    text = build()
    if argv[:1] == ["--check"]:
        if OUT.read_text(encoding="utf-8") != text:
            print("sentence_tags.yaml is out of date: run python tools/tag_library.py")
            return 1
        return 0
    OUT.write_text(text, encoding="utf-8")
    removed = [line.split(":")[0] for line in text.splitlines() if "removed" in line and not line.startswith("#")]
    print(f"{text.count('removed') } sentences removed in {len(removed)} entries")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
