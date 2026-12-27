"""Checks content/rules_detailed: schema, ids, source, and the banned and purity word lists of the three languages.

python tools/check_detailed_rules.py
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.app.detailed import rules  # noqa: E402
from backend.narrator.validator import contains, word_list  # noqa: E402

LANGS = ("mr", "hi", "en")
KEYS = {"id", "when", "polarity", "themes", "part", "text", "action", "source"}
SOURCE_KEYS = ("work", "chapter", "verses", "url", "status")
# a practice never asks for a costly purchase and never promises a result
PRACTICE_BANNED = re.compile(
    r"\b(gemstones?|gold|silver|buy|purchase|guarantee\w*|will (remove|cure|solve))\b|रत्न|सोने|सोनं|चांदी|खरेदी|खरीद", re.I
)


def phrase_problems(text: str, lang: str) -> list[str]:
    found = [f"banned: {p}" for p in word_list("banned", lang) if contains(text, p)]
    found += [f"wrong-language word: {p}" for p in word_list("purity", lang) if contains(text, p)]
    if lang != "en" and re.search("[A-Za-z]{2,}", text):
        found.append("Latin letters")
    if lang != "en" and re.search(r"(?<![A-Za-z0-9])[0-9]{2,}", text):  # "D9", "DE440s" are names
        found.append("Latin digits")
    if lang == "en" and re.search("[ऀ-ॿ]", text):
        found.append("Devanagari in English")
    return found


def record_problems(name: str, record: dict) -> list[str]:
    out = []
    if set(record) != KEYS:
        out.append(f"keys differ: {sorted(set(record) ^ KEYS)}")
        return out
    if record["polarity"] not in ("good", "mixed", "care"):
        out.append("polarity")
    if not record["when"]:
        out.append("empty when")
    source = record["source"]
    out += [f"source.{k} missing" for k in SOURCE_KEYS if not str(source.get(k) or "").strip()]
    if source.get("status") not in ("read", "unverified"):
        out.append("source.status")
    if source.get("status") == "read" and not str(source.get("url", "")).startswith("https://"):
        out.append("source.url")
    for field in ("text", "action"):
        for lang in LANGS:
            text = str((record[field] or {}).get(lang) or "")
            if not text.strip():
                out.append(f"{field}.{lang} empty")
                continue
            out += [f"{field}.{lang} {p}" for p in phrase_problems(text, lang)]
            if name == "remedies" and (hit := PRACTICE_BANNED.search(text)):
                out.append(f"{field}.{lang} practice wording: {hit.group()}")
    return out


def problems() -> list[str]:
    out, seen = [], set()
    for name in rules.FILES:
        records = rules.load(name)
        if not records:
            out.append(f"{name}: no records")
        for record in records:
            if record.get("id") in seen:
                out.append(f"{name} {record['id']}: duplicate id")
            seen.add(record.get("id"))
            out += [f"{name} {record.get('id')}: {p}" for p in record_problems(name, record)]
    return out


def main() -> int:
    found = problems()
    print("\n".join(found) or f"ok: {sum(len(rules.load(n)) for n in rules.FILES)} records")
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
