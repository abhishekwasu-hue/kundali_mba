"""Check the interpretation library.

python tools/lint_content.py                      # everything, all languages
python tools/lint_content.py en transit yoga      # some files of one language
python tools/lint_content.py --keys dasha         # print the keys a file must hold
"""

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.narrator.library import BANDS, LANGS, VARIANTS, expected_keys  # noqa: E402
from backend.narrator.library import ROOT as CONTENT  # noqa: E402
from backend.narrator.validator import contains, signs_in, word_list  # noqa: E402
from tools.lint_free import lint as lint_free  # noqa: E402

WORDS = (6, 30)


def sentence_problems(text: str, lang: str) -> list[str]:
    problems = [f"banned phrase: {p}" for p in word_list("banned", lang) if contains(text, p)]
    problems += [f"wrong-language word: {p}" for p in word_list("purity", lang) if contains(text, p)]
    problems += [f"names a sign: {label}" for label, _ in signs_in(text, lang)]
    if re.search(r"[0-9०-९%]", text):
        problems.append("holds a number")
    if re.search(r"[()\[\]{}<>]", text):
        problems.append("holds a bracket or placeholder (the reason in brackets is added by the program)")
    if lang == "en" and re.search(r"[\u0900-\u097F]", text):
        problems.append("Devanagari in English")
    if lang != "en" and re.search(r"[A-Za-z]", text):
        problems.append("Latin letters")
    if not text.endswith("।" if lang == "hi" else "."):
        problems.append("does not end with " + ("।" if lang == "hi" else "a full stop"))
    if len(re.findall(r"[.।!?](?=\s|$)", text)) != 1:
        problems.append("not exactly one sentence")
    if not WORDS[0] <= len(text.split()) <= WORDS[1]:
        problems.append(f"{len(text.split())} words (allowed {WORDS[0]}-{WORDS[1]})")
    return problems


# a number, or a chapter or verse word followed by a roman numeral
CITATION_NUMBER = re.compile(r"[0-9०-९]|\b(?:ch\.?|chapter|verse|sloka|adhyaya)\s+[ivxlc]+\b", re.IGNORECASE)


def basis_problems(entry: dict) -> list[str]:
    """A citation nobody has checked against the text must not read as a fact: no chapter or verse number."""
    basis = str(entry.get("basis", "")).strip()
    if not basis:
        return ["no basis"]
    if not isinstance(entry.get("verified"), bool):
        return ["no verified: true/false"]
    if not entry["verified"] and CITATION_NUMBER.search(basis):
        return ["chapter or verse number in an unverified basis"]
    return []


def lint(lang: str, names: list[str], seen: dict[str, str]) -> list[str]:
    out = []
    for name in names:
        path = CONTENT / lang / f"{name}.yaml"
        if not path.exists():
            out.append(f"{lang}/{name}: file is missing")
            continue
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        keys = expected_keys()[name]
        out += [f"{lang}/{name}: missing entry {k}" for k in keys if k not in data]
        out += [f"{lang}/{name}: unknown entry {k}" for k in data if k not in keys]
        for key, entry in data.items():
            at = f"{lang}/{name}:{key}"
            out += [f"{at}: {p}" for p in basis_problems(entry)]
            for band in BANDS:
                variants = entry.get(band) or []
                if not VARIANTS[0] <= len(variants) <= VARIANTS[1]:
                    out.append(f"{at}.{band}: {len(variants)} variants")
                for i, text in enumerate(variants):
                    where = f"{at}.{band}[{i}]"
                    out += [f"{where}: {p}" for p in sentence_problems(text, lang)]
                    if text in seen:
                        out.append(f"{where}: same sentence as {seen[text]}")
                    seen[text] = where
    return out


def main(argv: list[str]) -> int:
    if argv[:1] == ["--keys"]:
        print("\n".join(expected_keys()[argv[1]]))
        return 0
    langs = argv[:1] or list(LANGS)
    names = argv[1:] or list(expected_keys())
    problems = []
    for lang in langs:
        problems += lint(lang, names, {})
    if not argv[1:]:  # a full run of one or all languages also covers the free-feature texts
        problems += lint_free(langs)
    print("\n".join(problems[:60]))
    print(f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
