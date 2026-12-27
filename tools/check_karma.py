"""Change order 15: the guidance library covers every weakening factor (K2.2), its texts and every factor card are
full sentences (K1.4) with universal, safe wording (K2.4), and practices come only from cited records.

python tools/check_karma.py              # fails on any problem; prints the counts
python tools/check_karma.py --existing   # also report (never fails) short items in older libraries
"""

import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import list_factor_ids  # noqa: E402
import yaml  # noqa: E402

from backend.karma import library, textcheck  # noqa: E402
from backend.karma.contract import MissingGuidance, card  # noqa: E402

LANGS = textcheck.LANGS
FIELDS = ("term", "daily", "reduces", "improves", "closing")


def entry_texts(entry, lang: str):
    for f in FIELDS:
        yield f, getattr(getattr(entry, f), lang)
    for i, a in enumerate(entry.actions):
        yield f"actions.{i}", getattr(a, lang)


def coverage_problems(entries, groups: dict[str, list[str]]) -> list[str]:
    out = []
    owners = {"rule_ids": Counter(), "conditions": Counter()}
    for e in entries:
        for kind, count in owners.items():
            count.update(getattr(e.applies_to, kind))
    rules = set(groups["rules"])
    conditions = {i for name, ids in groups.items() if name != "rules" for i in ids}
    for kind, wanted in (("rule_ids", rules), ("conditions", conditions)):
        have = set(owners[kind])
        out += [f"no guidance entry for {i}" for i in sorted(wanted - have)]
        out += [f"{kind}: unknown id {i}" for i in sorted(have - wanted)]
        out += [f"{kind}: {i} is in {n} entries" for i, n in sorted(owners[kind].items()) if n > 1]
    return out


def entry_problems(entry) -> list[str]:
    out = []
    if len(entry.actions) < 2:  # engine factors and some rules have no action of their own
        out.append("fewer than 2 actions")
    if not (entry.applies_to.rule_ids or entry.applies_to.conditions):
        out.append("applies to nothing")
    if entry.practice_ref:
        r = library.record(entry.practice_ref)
        if not entry.practice_ref.startswith("rm.") or not r or r["source"].get("status") != "read":
            out.append(f"practice_ref {entry.practice_ref} is not a read practice record")
    for lang in LANGS:
        for name, text in entry_texts(entry, lang):
            out += [f"{name}.{lang}: {p}" for p in textcheck.problems(text, lang)]
    return [f"{entry.id}: {p}" for p in out]


def card_checks(groups: dict[str, list[str]]) -> tuple[list[str], Counter]:
    out, counts = [], Counter()
    for name, ids in groups.items():
        for i in ids:
            for lang in LANGS:
                try:
                    built = card([i], lang)
                except MissingGuidance:
                    continue  # already a coverage problem
                except ValueError as error:
                    out.append(f"card {i} {lang}: {error}")
                    continue
                counts[name, lang] += 1
                out += [f"card {i} {lang} {p}" for p in textcheck.card_problems(built, lang)]
    return out, counts


def existing() -> tuple[list[str], list[str]]:
    """(scale words, short items) in the libraries that older change orders wrote. Their texts are printed in the same
    reports, so a scale word fails the build (K2.4); the short items are labels too and are only reported."""
    scale, short = Counter(), Counter()
    examples: dict[str, str] = {}

    def walk(node, where: str) -> None:
        if isinstance(node, dict):
            for lang in LANGS:
                value = node.get(lang)
                for text in value if isinstance(value, list) else [value]:
                    if isinstance(text, str):
                        if found := textcheck.scale_words(text, lang):
                            scale[where, lang] += 1
                            examples.setdefault(f"{where} {node.get('id', '')} {lang}", ", ".join(found))
                        if textcheck.too_short(text, lang):
                            short[where, lang] += 1
            for v in node.values():
                walk(v, where)
        elif isinstance(node, list):
            for v in node:
                walk(v, where)

    for path in sorted((ROOT / "content").rglob("*.yaml")):
        if "karma" not in path.parts:
            walk(yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader), str(path.relative_to(ROOT)))
    for lang in LANGS:  # files with one language each, and the word lists of the narrator are not text
        for path in sorted((ROOT / "content" / "interpretations" / lang).rglob("*")):
            if path.is_file():
                text = path.read_text(encoding="utf-8")
                for p in textcheck.scale_words(text, lang):
                    scale[str(path.relative_to(ROOT)), lang] += 1
                    examples.setdefault(str(path.relative_to(ROOT)), p)
    found = [f"scale word in {k}: {v}" for k, v in sorted(examples.items())]
    return found, [f"existing items under {textcheck.MIN_WORDS} words or jargon only, labels too: {where} {lang}: {n}"
              for (where, lang), n in sorted(short.items())]  # fmt: skip


def main() -> int:
    entries = library.entries()
    groups = list_factor_ids.groups()
    found = coverage_problems(entries, groups)
    for e in entries:
        found += entry_problems(e)
    cards, counts = card_checks(groups)
    found += cards
    scale, short = existing()
    found += scale
    if "--existing" in sys.argv:
        print("\n".join(short))
    texts = sum(len(list(entry_texts(e, "en"))) for e in entries)
    print(f"guidance entries: {len(entries)}; texts per language: {texts}")
    for name, ids in groups.items():
        print(f"{name}: {len(ids)} factor ids, cards " + " ".join(f"{x} {counts[name, x]}" for x in LANGS))
    for path in sorted(library.GUIDANCE.glob("*.yaml")):
        items = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
        print(f"section {path.stem}: {len(items)} entries")
    print("\n".join(found[:200]) or "ok: no problems")
    if found:
        print(f"{len(found)} problems")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
