"""Checks for the texts in content/free, content/learn and content/vastu/text.

Run through `python tools/lint_content.py`, or on its own: `python tools/lint_free.py [lang...]`.
"""

import re
import string
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.narrator.free_texts import CONTENT, texts  # noqa: E402
from backend.narrator.library import LANGS  # noqa: E402
from backend.narrator.validator import contains, signs_in, word_list  # noqa: E402
from engine.constants import PLANETS  # noqa: E402
from engine.dashas_other import YOGINIS  # noqa: E402
from engine.festivals import FESTIVALS, VRATS  # noqa: E402
from engine.lunar import MONTHS  # noqa: E402
from engine.manglik import CANCELLING_SIGNS  # noqa: E402
from engine.matching import NADIS, VARNAS, VASHYAS, YONIS  # noqa: E402
from engine.muhurta import BAD_TARA, RULES  # noqa: E402

LEARN = (
    "houses", "planets", "signs", "dasha", "transits", "yogas",
    "vastu-what", "vastu-texts", "vastu-mandala", "vastu-directions", "vastu-ayadi", "vastu-using-the-app",
    "vastu-limits",
)  # fmt: skip
KOOTAS = ("varna", "vashya", "tara", "yoni", "graha_maitri", "gana", "bhakoot", "nadi")
CANCEL = (
    "same_sign_lord", "sign_lords_friends", "same_sign_different_nakshatra", "same_nakshatra_different_sign",
    "same_nakshatra_different_pada", "house_sign_exception", "jupiter_conjunct", "jupiter_aspect", "moon_conjunct",
    *CANCELLING_SIGNS.values(),
)  # fmt: skip
REASONS = (
    "good_nakshatra", "good_weekday", "good_tithi", "abhijit", "good_choghadiya", "bad_choghadiya", "tara_bala",
    "chandra_bala", "chandra_ashtama", *(f"tara_{n}" for n in BAD_TARA.values()),
)  # fmt: skip
REJECTED = (
    "weekday", "guru_shukra_asta", "kharmas", "adhik_maas", "chaturmas", "nakshatra", "tithi", "yoga", "karana",
    "rahu_kalam", "yamaganda", "gulika",
)  # fmt: skip
HOUSES = range(1, 13)
# (path in the texts) -> ids the engine can produce
REQUIRED = {
    ("matching", "koota"): KOOTAS,
    ("matching", "group"): (*VARNAS, *VASHYAS, *YONIS, "deva", "manushya", "rakshasa", *NADIS),
    ("matching", "cancel"): CANCEL,
    ("matching", "band"): ("below_minimum", "acceptable", "good", "very_good"),
    ("panchang", "month"): MONTHS,
    ("panchang", "choghadiya"): ("udveg", "char", "labh", "amrit", "kaal", "shubh", "rog"),
    ("panchang", "timing"): ("sunrise", "sunset", "moonrise", "moonset", "rahu_kalam", "yamaganda", "gulika",
                             "abhijit", "hora"),
    ("muhurta", "kind"): tuple(RULES),
    ("muhurta", "reason"): REASONS,
    ("muhurta", "rejected"): REJECTED,
    ("festivals", "name"): (*(r.id for r in FESTIVALS + VRATS), "dhulivandan", "makar_sankranti"),
    ("festivals", "flag"): ("angarki", "tithi_missed_moment", "kshaya_month"),
    ("varshaphal", "muntha"): HOUSES,
    ("varshaphal", "planet"): PLANETS,
    ("alerts",): ("ingress", "retrograde", "direct", "crossing", "mahadasha", "antardasha", "sade_sati",
                  "ashtama_shani"),
    ("dasha", "yogini"): tuple(y[0] for y in YOGINIS),
    **{(f"h_{g}_house",): HOUSES for g in ("moon", "sun", "jupiter", "saturn")},
    ("h_support",): ("high", "medium", "low"),
    ("h_dasha",): PLANETS,
    ("h_pratyantar",): PLANETS,
}  # fmt: skip
# pools that give one sentence a day: enough for the no-repeat window
POOLS = {"h_day_work": 31, "h_day_people": 31, "h_day_care": 31, "h_day_open": 12,
         "h_long_work": 10, "h_long_people": 10, "h_long_care": 10}  # fmt: skip


def leaves(node, path=()):
    if isinstance(node, dict):
        for key, value in node.items():
            yield from leaves(value, (*path, key))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            yield from leaves(value, (*path, i))
    else:
        yield path, str(node)


def vastu_texts(lang: str) -> dict[str, str]:
    return yaml.safe_load((CONTENT / "vastu" / "text" / f"{lang}.yaml").read_text(encoding="utf-8"))


def _fields(text: str) -> set[str]:
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


def word_problems(text: str, lang: str) -> list[str]:
    problems = [f"banned phrase: {p}" for p in word_list("banned", lang) if contains(text, p)]
    problems += [f"wrong-language word: {p}" for p in word_list("purity", lang) if contains(text, p)]
    bare = re.sub(r"\{\w+\}", "", text)
    if lang != "en" and re.search(r"[A-Za-z0-9]", bare):
        problems.append("Latin letters or digits")
    if lang == "en" and re.search(r"[\u0900-\u097F]", bare):
        problems.append("Devanagari in English")
    return problems


def sentence_problems(text: str, lang: str) -> list[str]:
    problems = [f"names a sign: {label}" for label, _ in signs_in(text, lang)]
    if not text.endswith("।" if lang == "hi" else "."):
        problems.append("does not end with a full stop")
    if len(re.findall(r"[.।!?](?=\s|$)", text)) != 1:
        problems.append("not exactly one sentence")
    if not 5 <= len(text.split()) <= 30:
        problems.append(f"{len(text.split())} words")
    return problems


def _basis() -> list[str]:
    basis = yaml.safe_load((CONTENT / "free" / "basis.yaml").read_text(encoding="utf-8"))
    groups = {k for k in texts("en") if k != "horoscope"} | {f"learn_{s}" for s in LEARN}
    out = [f"free/basis: no entry {g}" for g in sorted(groups - set(basis))]
    for key, entry in basis.items():
        if not entry.get("basis") or not isinstance(entry.get("verified"), bool):
            out.append(f"free/basis:{key}: needs basis and verified")
        elif not entry["verified"] and re.search(r"[0-9]|\b(chapter|verse|sloka)\b", entry["basis"], re.I):
            out.append(f"free/basis:{key}: chapter or verse number in an unverified basis")
    return out


def lint(langs: list[str]) -> list[str]:
    out = _basis()
    english = dict(leaves(texts("en")))
    for lang in langs:
        data = texts(lang)
        own = dict(leaves(data))
        out += [f"{lang}: missing {p}" for p in english if p not in own]
        out += [f"{lang}: not in English {p}" for p in own if p not in english]
        for path, keys in REQUIRED.items():
            node = data
            for part in path:
                node = node[part]
            out += [f"{lang}: {'.'.join(path)} lacks {k}" for k in keys if k not in node]
        out += [f"{lang}: {g} needs {n} sentences" for g, n in POOLS.items() if len(data[g]) < n]
        seen: dict[str, str] = {}
        for path, text in own.items():
            at = f"{lang}:{'.'.join(map(str, path))}"
            out += [f"{at}: {p}" for p in word_problems(text, lang)]
            if path in english and _fields(text) != _fields(english[path]):
                out.append(f"{at}: placeholders differ from English")
            if str(path[0]).startswith("h_"):
                out += [f"{at}: {p}" for p in sentence_problems(text, lang)]
                if text in seen:
                    out.append(f"{at}: same sentence as {seen[text]}")
                seen[text] = at
        for key, text in vastu_texts(lang).items():
            out += [f"{lang}/vastu:{key}: {p}" for p in word_problems(text, lang)]
        for slug in LEARN:
            file = CONTENT / "learn" / lang / f"{slug}.md"
            if not file.exists():
                out.append(f"{lang}/learn/{slug}: file is missing")
                continue
            body = file.read_text(encoding="utf-8")
            if not body.startswith("# "):
                out.append(f"{lang}/learn/{slug}: no title")
            if lang == "en":  # numbered lists
                body = re.sub(r"(?m)^\d+\. ", "", body)
            out += [f"{lang}/learn/{slug}: {p}" for line in body.splitlines() for p in word_problems(line, lang)]
    return out


def main(argv: list[str]) -> int:
    problems = lint(argv or list(LANGS))
    print("\n".join(problems[:60]))
    print(f"{len(problems)} problem(s) in the free texts")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
