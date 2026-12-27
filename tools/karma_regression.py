"""Change order 15, K5.3: the PROMPT 08 dummies and 300 random births in all three languages, in the existing report
(with its question answers) and in the detailed patrika. Counts the short interpretive items, the factor cards and
the tempered verdicts; on a checkout with the karma code it also fails on a factor without guidance, on a card that
breaks the text rules and on a guidance card printed twice in full.

    python tools/karma_regression.py --write                          # docs/review/samples/karma_guidance/counts.md
    python tools/karma_regression.py --root /path/to/main --json before.json   # the same counts of another checkout
    python tools/karma_regression.py --write --before before.json     # with the before/after table

All people are fictional (tests/regression_set.py). No LLM and no network.
"""

import argparse
import ast
import json
import logging
import os
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "docs" / "review" / "samples" / "karma_guidance" / "counts.md"
LANGS = ("mr", "hi", "en")
MIN_WORDS = 6


def _jargon() -> dict[str, str]:
    """textcheck.JARGON, read from the source so that a checkout without that module is counted by the same rule."""
    tree = ast.parse((HERE / "backend" / "karma" / "textcheck.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and node.targets[0].id == "JARGON":
            return ast.literal_eval(node.value)
    raise LookupError("textcheck.JARGON")


JARGON = {k: set(v.split()) for k, v in _jargon().items()}


def short(text: str, lang: str) -> bool:
    found = [w for w in (t.strip(".,;:!?।()[]{}\"'“”‘’-–—") for t in text.split()) if w]
    plain = [w for w in found if w.lower() not in JARGON[lang] and not w.isdigit()]
    return len(found) < MIN_WORDS or len(plain) < 2


class _Missing(logging.Handler):
    def __init__(self) -> None:
        super().__init__()
        self.found: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        if "no guidance" in record.getMessage():
            self.found.append(record.getMessage())


def walk(node, items: list[str], cells: list[str], cards: list[dict]) -> None:
    """Interpretive items, table cells and factor cards of a report or a patrika (both as plain data)."""
    if isinstance(node, list):
        for x in node:
            walk(x, items, cells, cards)
        return
    if not isinstance(node, dict):
        return
    if node.get("type") == "factor":
        cards.append(node)
        return
    if "rows" in node:  # a table: its cells are labels that may be explained below it
        cells.extend(c for row in node["rows"] for c in row if isinstance(c, str) and any(x.isalpha() for x in c))
        return
    if node.get("kind") == "basis" or node.get("id") == "glossary":  # reasons listed again, and definitions
        return
    for key, value in node.items():
        if key in ("lines", "intro"):
            items.extend(x for x in value if isinstance(x, str))
        elif key in ("text", "net", "line") and isinstance(value, str) and node.get("type") != "heading":
            items.append(value)
        else:
            walk(value, items, cells, cards)


def sections_of(name: str, data: dict) -> list[tuple[str, object]]:
    """(section id, its part of the document), for the counts per section (K1.4)."""
    if name == "patrika":
        return [(s["id"], s) for s in data["sections"]]
    part1 = data["part1"]
    blocks = [(b["id"], b) for b in (part1.get("partb") or {}).get("blocks", [])]
    rest = ("first_part", {k: v for k, v in part1.items() if k != "partb"})
    return [rest, *blocks, *((s["id"].rstrip("0123456789").rstrip("_"), s) for s in data["sections"])]


def report_of(case: dict, lang: str) -> dict:
    from backend.app.part1 import build_part1
    from backend.app.schemas import KundliRequest
    from backend.app.service import compute, person_of
    from backend.narrator.composer import RulesNarrator

    past = case["birth"] | {"birth_date": "2000-01-01"}  # the regression set has births after today
    data = KundliRequest(
        name=case["name"], birth=past, lang=lang, consent_age=True, consent_storage=True,
        karma={"activity": "job_private", "job_title": "Accountant", "goals": ["goal_business"]},
        questions=[{"category": "career", "text": {"mr": "माझ्या करिअरची दिशा काय असावी?",
                                                   "hi": "मेरे करियर की दिशा क्या होनी चाहिए?",
                                                   "en": "What direction should my career take?"}[lang]}],
    )  # fmt: skip
    data.birth = data.birth.model_copy(update=case["birth"])
    chart, transits, report = compute(data.birth, case["as_of"])
    person = person_of(data)
    part1 = build_part1(chart, transits, report, lang, person=person)
    sections = RulesNarrator().narrate(chart, report, person, lang).model_dump()["sections"]
    try:
        from backend.narrator.karma_cards import compact_document  # as the service does

        compact_document(part1, sections, lang)
    except ImportError:  # a checkout before change order 15
        pass
    return {"part1": part1, "sections": sections}


def measure(job: tuple[dict, str]) -> dict:
    case, lang = job
    import detailed_regression

    from backend import i18n

    handler = _Missing()
    logging.getLogger().addHandler(handler)
    out: Counter = Counter()
    problems: list[str] = []
    try:
        try:
            from backend.karma import textcheck
            from backend.narrator import karma_cards

            karma_cards.MISSING.clear()  # logged once a process: clear it so that each birth is reported
        except ImportError:
            textcheck = None
        for name, build in (("report", report_of), ("patrika", detailed_regression.document)):
            data = build(case, lang)
            items, cells, cards = [], [], []
            walk(data, items, cells, cards)
            out[f"{name} items"] = len(items)
            out[f"{name} short items"] = sum(short(x, lang) for x in items)
            out[f"{name} short table cells"] = sum(short(x, lang) for x in cells)
            for section, part in sections_of(name, data):
                inside: list[str] = []
                walk(part, inside, [], [])
                out[f"section|{name}|{section}"] += sum(short(x, lang) for x in inside)
            out[f"{name} factor cards, full"] = sum(not c["compact"] for c in cards)
            out[f"{name} factor cards, short repeat"] = sum(c["compact"] for c in cards)
            text = json.dumps(data, ensure_ascii=False, default=str)
            try:  # a checkout before the change has no such label, so it tempers nothing
                out[f"{name} tempered verdicts"] = text.count(i18n.t("karmaConsolidate", lang))
            except KeyError:
                out[f"{name} tempered verdicts"] = 0
            if textcheck:
                full = Counter(c["factor_id"] for c in cards if not c["compact"])
                problems += [f"{name}: {i} printed {n} times in full" for i, n in full.items() if n > 1]
                problems += [f"{name}: {i} never printed in full" for i in {c["factor_id"] for c in cards} - set(full)]
                problems += [f"{name}: card {c['factor_id']} {p}" for c in cards
                             for p in textcheck.card_problems(c, lang)]  # fmt: skip
        problems += handler.found
    except Exception as error:  # noqa: BLE001 - one bad birth must not hide the others
        problems.append(f"{type(error).__name__}: {error}")
    finally:
        logging.getLogger().removeHandler(handler)
    return {"id": case["id"], "lang": lang, "counts": dict(out), "problems": problems}


def table(results: dict, before: dict | None) -> str:
    lines = [
        "# Karma-centred guidance: regression counts",
        "",
        "Written by `python tools/karma_regression.py`. All people are fictional (`tests/regression_set.py`).",
        f"Births: {results['births']} (PROMPT 08 dummies and random births), in mr, hi and en, without a track record.",
        f"Totals over all births. A short item is an interpretive line, bullet or paragraph under {MIN_WORDS} words",
        "or of technical terms only (the glossary is not counted); table cells are labels and are counted apart.",
        "",
    ]
    names = [n for n in results["totals"]["en"] if not n.startswith("section|")]
    head = ["Count"] + [f"{x} before | {x} after" if before else x for x in LANGS]
    lines += ["| " + " | ".join(head) + " |", "|" + "---|" * (1 + len(LANGS) * (2 if before else 1))]
    for name in names:
        row = [name]
        for x in LANGS:
            if before:
                row.append(str(before["totals"][x].get(name, 0)))
            row.append(str(results["totals"][x].get(name, 0)))
        lines.append("| " + " | ".join(row) + " |")
    lines += ["", "Births with a missing guidance entry, a card breaking the text rules, a card twice in full or short",
              f"with no full one: {results['bad']}."]
    sections: dict[str, None] = {}
    for x in LANGS:
        for totals in ([before["totals"][x]] if before else []) + [results["totals"][x]]:
            sections.update(dict.fromkeys(n for n in totals if n.startswith("section|")))
    lines += ["", "## Short items per section", ""]
    lines += ["| Document | Section | " + " | ".join(head[1:]) + " |", "|" + "---|" * (len(head) + 1)]
    for key in sections:
        _, document, section = key.split("|")
        row = []
        for x in LANGS:
            if before:
                row.append(str(before["totals"][x].get(key, 0)))
            row.append(str(results["totals"][x].get(key, 0)))
        if any(v != "0" for v in row):
            lines.append(f"| {document} | {section} | " + " | ".join(row) + " |")
    lines += ["", "Sections not listed have none."]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=HERE, help="the checkout to measure")
    parser.add_argument("--random", type=int, default=300)
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    parser.add_argument("--json", type=Path, help="write the totals here")
    parser.add_argument("--before", type=Path, help="totals of the checkout before the change")
    parser.add_argument("--write", action="store_true", help=f"write {OUT.name}")
    args = parser.parse_args()
    sys.path[:0] = [str(args.root), str(args.root / "tools")]
    import detailed_regression

    people = detailed_regression.people(args.random)
    jobs = [(case, lang) for case in people for lang in LANGS]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        found = list(pool.map(measure, jobs, chunksize=3))
    totals = {x: Counter() for x in LANGS}
    for r in found:
        totals[r["lang"]].update({k: v for k, v in r["counts"].items()})
        for k, v in r["counts"].items():
            totals[r["lang"]].setdefault(k, v)
    bad = [r for r in found if r["problems"]]
    for r in bad[:20]:
        print(f"{r['id']} {r['lang']}: {r['problems'][:4]}")
    seen = Counter(p for r in bad for p in set(r["problems"]))
    for p, n in seen.most_common(30):
        print(f"{n} x {p[:200]}")
    order = list(dict.fromkeys(k for r in found for k in r["counts"]))
    results = {"births": len(people), "bad": len(bad), "totals": {x: {k: totals[x][k] for k in order} for x in LANGS}}
    print(f"{len(found)} documents pairs, {len(bad)} with problems")
    print(json.dumps(results["totals"]["en"], indent=1))
    if args.json:
        args.json.write_text(json.dumps(results), encoding="utf-8")
    if args.write and not bad:
        before = json.loads(args.before.read_text(encoding="utf-8")) if args.before else None
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(table(results, before), encoding="utf-8")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
