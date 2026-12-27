"""Change order 11: sample reports for the astrologer's review, in docs/review/samples_specific/.

    python tools/export_specific_samples.py [--check] [--no-pdf]     # --check fails when the Markdown is out of date

Ten reports of random (fictional) births per language: every reading sentence is numbered, and the appendix lists the
chart conditions and classical rules it rests on. The first two of each language are also printed as PDF.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.app.part1 import build_part1  # noqa: E402
from backend.app.pdf import render_pdf  # noqa: E402
from backend.app.service import compute, person_of  # noqa: E402
from backend.narrator.composer import RulesNarrator  # noqa: E402
from backend.narrator.depth_section import PLACES  # noqa: E402
from backend.narrator.karma_cards import as_markdown, compact_document  # noqa: E402
from backend.narrator.trace import Trace, sentences  # noqa: E402
from tools import interchangeability as ic  # noqa: E402

OUT = ROOT / "docs" / "review" / "samples_specific"
COUNT, PDFS = 10, 2


def report(birth: dict, lang: str):
    data = ic.request(birth, lang)
    chart, transits, found = compute(data.birth, ic.AS_OF)
    trace = Trace()
    part1 = build_part1(chart, transits, found, lang, person=person_of(data), trace=trace)
    analysis = RulesNarrator().narrate(chart, found, person_of(data), lang)
    compact_document(part1, analysis.sections, lang)
    document = {
        "name": data.name, "lang": lang, "status": "ready",
        "birth": data.birth.model_dump(mode="json", include={"birth_date", "birth_time", "time_accuracy",
                                                              "place_name"}),
        "part1": part1, "sections": analysis.model_dump()["sections"],
    }  # fmt: skip
    return data, document, analysis, trace


def markdown(number: int, data, document: dict, analysis, trace: Trace) -> str:
    out = [f"# {number:02d} ({data.lang}) - {data.birth.birth_date} {data.birth.birth_time:%H:%M}, "
           f"{data.birth.latitude}, {data.birth.longitude}"]  # fmt: skip
    appendix: list[str] = []

    def numbered(sentence: str, conditions, rules) -> str:
        n = len(appendix) + 1
        appendix.append(f"{n}. {' '.join(conditions)}" + (f" | {' '.join(rules)}" if rules else ""))
        return f"{sentence} [{n}]"

    def line(text: str) -> str:
        return " ".join(numbered(s, *found) if (found := trace.find(s)) else s for s in sentences(text))

    for block in document["part1"]["partb"]["blocks"]:
        if block["id"] not in PLACES:
            continue
        out += ["", f"## {block['title']}", ""]
        out += [f"- {line(x)}" for x in block["lines"]]
        out += as_markdown(block.get("cards", []), block.get("notes", []), data.lang)
        for table in block["tables"]:
            out += ["", "| " + " | ".join(table["head"]) + " |", "|" + " --- |" * len(table["head"])]
            out += ["| " + " | ".join(row) + " |" for row in table["rows"]]
        for group in block["groups"]:
            out += ["", f"### {group['heading']}", ""] + [f"- {line(x)}" for x in group["lines"]]
            out += as_markdown(group.get("cards", []), group.get("notes", []), data.lang)
    for section in analysis.sections:
        out += ["", f"## {section.title}", ""]
        for p in section.paragraphs:
            if p.links:
                out.append(" ".join(numbered(s, c, r) for s, c, r in p.links))
            else:
                out.append(p.text)
            out.append("")
            out += as_markdown(p.cards, p.notes, data.lang)
        for table in section.tables:
            out += [f"### {table.caption}", "", "| " + " | ".join(table.head) + " |", "|" + " --- |" * len(table.head)]
            out += ["| " + " | ".join(line(c) for c in row) + " |" for row in table.rows]
            out += ["", line(table.note)] if table.note else []
            out.append("")
    return "\n".join([*out, "## Appendix: condition ids | rule ids", "", *appendix]) + "\n"


def main(argv: list[str]) -> int:
    check, stale = "--check" in argv, []
    OUT.mkdir(parents=True, exist_ok=True)
    people = ic.births(COUNT, ic.config()["seed"])
    for lang in ic.LANGS:
        for i, birth in enumerate(people, 1):
            data, document, analysis, trace = report(birth, lang)
            path, text = OUT / f"{lang}_{i:02d}.md", markdown(i, data, document, analysis, trace)
            if check:
                if not path.exists() or path.read_text(encoding="utf-8") != text:
                    stale.append(path.name)
                continue
            path.write_text(text, encoding="utf-8")
            if i <= PDFS and "--no-pdf" not in argv:
                (OUT / f"{lang}_{i:02d}.pdf").write_bytes(render_pdf(document, lang))
        print(f"{lang}: {COUNT}")
    if stale:
        print(f"out of date: {', '.join(stale)} (run python tools/export_specific_samples.py)")
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
