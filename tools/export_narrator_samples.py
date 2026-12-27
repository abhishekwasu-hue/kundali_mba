#!/usr/bin/env python3
"""Sample reports for a person to read (change order 10): 20 random births of the regression set per language as
Markdown in docs/review/samples/<lang>/, and the first few of them as PDF. All births are fictional.

    python tools/export_narrator_samples.py [--count 20] [--pdfs 20] [--out docs/review/samples]
"""

import argparse
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.app import pdf  # noqa: E402
from backend.narrator.karma_cards import as_markdown  # noqa: E402
from tests.regression_set import cases  # noqa: E402
from tools.report_audit import LANGS, build_docs, computed  # noqa: E402

SEED = 10  # the same births every run
MAX_PDFS = 20  # change order 10 asks for 20 per language; more would only grow the repository


def markdown(case: dict, full) -> str:
    birth = full.chart.birth
    known = "birth time unknown" if full.chart.time_dependent else f"{birth.birth_time:%H:%M}"
    out = [f"# {case['name']} ({full.lang})", "",
           f"Fictional birth ({case['group']}): {birth.birth_date}, {known}, latitude {birth.latitude}, "
           f"longitude {birth.longitude}. Report date {full.report.as_of}.", ""]  # fmt: skip
    for block in full.part1["partb"]["blocks"]:  # the chart section's own text (change order 10, Part B)
        out += [f"## {block['title']}", ""]
        for line in block["lines"]:
            out += [line, ""]
        out += as_markdown(block.get("cards", []), block.get("notes", []), full.lang)
        for group in block["groups"]:
            out += [f"### {group['heading']}", ""]
            for line in group["lines"]:
                out += [line, ""]
            out += as_markdown(group.get("cards", []), group.get("notes", []), full.lang)
        for table in block["tables"]:
            if table["caption"]:
                out += [f"### {table['caption']}", ""]
            out += ["| " + " | ".join(table["head"]) + " |", "|" + "---|" * len(table["head"])]
            out += ["| " + " | ".join(row) + " |" for row in table["rows"]]
            out.append("")
    for section in full.sections:
        out += [f"## {section['title']}", ""]
        for paragraph in section["paragraphs"]:
            if paragraph.get("heading"):
                out += [f"### {paragraph['heading']}", ""]
            out += [paragraph["text"], ""]
            out += as_markdown(paragraph.get("cards", []), paragraph.get("notes", []), full.lang)
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=20)
    parser.add_argument("--pdfs", type=int, default=3)
    parser.add_argument("--out", type=Path, default=ROOT / "docs" / "review" / "samples")
    args = parser.parse_args(argv)
    everything = cases()
    order = list(range(len(everything)))
    random.Random(SEED).shuffle(order)
    for lang in LANGS:
        folder = args.out / lang
        folder.mkdir(parents=True, exist_ok=True)
        done = 0
        for index in order:
            if done == args.count:
                break
            case = everything[index]
            try:
                made = computed(case)
                full, _ = build_docs(case, lang, index, made)
            except Exception as error:  # a birth outside the ephemeris; the audit lists it
                print(f"skipped {case['id']}: {type(error).__name__}")
                continue
            done += 1
            name = f"{done:02d}_{case['id']}"
            (folder / f"{name}.md").write_text(markdown(case, full), encoding="utf-8")
            if done <= min(args.pdfs, MAX_PDFS):
                document = {
                    "name": case["name"], "lang": lang, "status": "ready", "part1": full.part1,
                    "sections": full.sections, "birth": made[0].model_dump(mode="json"),
                }  # fmt: skip
                (folder / f"{name}.pdf").write_bytes(pdf.render_pdf(document, lang))
        print(lang, done)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
