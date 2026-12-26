"""Change order 12, D: the pack a native reader and an astrologer review, in docs/review/language_pack/.

    python tools/export_language_pack.py [--out DIR] [--no-pdf]

Per language (mr, hi) two sets, each as CSV and PDF:

- library: every guidance entry (content/guidance) and every phrasing of backend/narrator/variants.yaml;
- samples: every reading sentence of ten reports of random (fictional) births.

Columns: rule ID, source, English meaning, Marathi/Hindi text, reviewer comment. The reviewer fills the last column
of the CSV; `tools/import_language_review.py` reads it back.
"""

import argparse
import csv
import html
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.app.pdf import _font_css, html_to_pdf  # noqa: E402
from backend.narrator import guidance  # noqa: E402
from backend.narrator.wording import variants  # noqa: E402
from engine.depth import rules  # noqa: E402
from tools import interchangeability as ic  # noqa: E402
from tools.export_specific_samples import report  # noqa: E402

OUT = ROOT / "docs" / "review" / "language_pack"
LANGS, SAMPLES = ("mr", "hi"), 10
HEAD = ["rule ID", "source", "English meaning", "Marathi/Hindi text", "reviewer comment"]


def _classical() -> dict[str, dict]:
    return {r["id"]: r for name in rules.FILES for r in rules.load(name)}


def source_of(rule_ids, classical: dict) -> str:
    """The text, chapter and verses of the first classical rules named."""
    found = []
    for rule in filter(None, map(classical.get, rule_ids)):
        s = rule.get("source") or {}
        where = [str(s.get("work") or "")]
        where += [f"ch. {s['chapter']}"] if s.get("chapter") else []
        where += [f"v. {s['verses']}"] if s.get("verses") else []
        found.append(", ".join(x for x in where if x) + (f" ({s['status']})" if s.get("status") else ""))
    return "; ".join(list(dict.fromkeys(found))[:3])


def library_rows(lang: str) -> list[list[str]]:
    classical, rows = _classical(), []
    for key, record in guidance.records().items():
        ids = record.get("rule_ids") or []
        source = source_of(ids, classical) or "written for the app"
        for i, text in enumerate((record.get("alt") or {}).get(lang) or [], 1):
            rows.append([f"{key}:alt:{i}", source, record.get("meaning_en", ""), text, ""])
        english = (record.get("actions") or {}).get("en") or []
        for i, text in enumerate((record.get("actions") or {}).get(lang) or [], 1):
            meaning = english[i - 1] if i <= len(english) else ""
            rows.append([f"{key}:action:{i}", source, meaning, text, ""])
    for key, by_lang in variants().items():
        for i, text in enumerate(by_lang[lang], 1):
            rows.append([f"variants.{key}:{i}", "narrator phrasing", by_lang["en"][i - 1], text, ""])
    return rows


def sentences_of(birth: dict, lang: str) -> list[tuple[str, tuple, str]]:
    """(rule IDs, what it rests on, sentence) of every reading sentence of one report, in printing order."""
    _, document, analysis, trace = report(birth, lang)
    links = {s: (c, r) for x in analysis.sections for p in x.paragraphs for s, c, r in p.links}
    notes = ic.disclaimers(lang) | ic.fixed_lines()
    out = []
    for place, sentence in ic.texts(document["part1"], document["sections"], lang):
        if sentence in notes or place == "birth_time":
            continue
        conditions, ids = links.get(sentence) or trace.find(sentence) or ([], [])
        out.append((" ".join(ids), (place, tuple(conditions), tuple(ids)), sentence))
    return out


def sample_rows(lang: str, people: list[dict]) -> list[list[str]]:
    """The English column is the sentence of the English report that rests on the same conditions and rules."""
    classical, rows = _classical(), []
    for number, birth in enumerate(people, 1):
        english = defaultdict(list)
        for _, basis, sentence in sentences_of(birth, "en"):
            english[basis].append(sentence)
        for i, (ids, basis, sentence) in enumerate(sentences_of(birth, lang), 1):
            meaning = english[basis].pop(0) if english[basis] else ""
            source = source_of(ids.split(), classical) or " ".join(basis[1]) or basis[0]
            rows.append([f"sample{number:02d}.{i:03d}" + (f" {ids}" if ids else ""), source, meaning, sentence, ""])
    return rows


def write_csv(path: Path, rows: list[list[str]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:  # the mark lets spreadsheets read Devanagari
        writer = csv.writer(f)
        writer.writerow(HEAD)
        writer.writerows(rows)


def write_pdf(path: Path, title: str, lang: str, rows: list[list[str]]) -> None:
    def cells(tag: str, row: list[str]) -> str:
        return "<tr>" + "".join(f"<{tag}>{html.escape(x)}</{tag}>" for x in row) + "</tr>"

    style = (
        f"{_font_css()} @page{{size:A4 landscape;margin:10mm}} body{{font-family:'Inter','Tiro {lang}';font-size:8px}}"
        "table{border-collapse:collapse;width:100%;table-layout:fixed} td,th{border:1px solid #999;padding:2px 4px;"
        "vertical-align:top;overflow-wrap:anywhere;text-align:left} thead{display:table-header-group}"
        "col.a{width:14%} col.b{width:14%} col.c{width:26%} col.d{width:28%} col.e{width:18%}"
    )
    columns = "".join(f"<col class={x}>" for x in "abcde")
    body = "".join(cells("td", r) for r in rows)
    page = (
        f"<!doctype html><meta charset=utf-8><style>{style}</style><h3>{html.escape(title)}</h3><table>"
        f"<colgroup>{columns}</colgroup><thead>{cells('th', HEAD)}</thead><tbody>{body}</tbody></table>"
    )
    path.write_bytes(html_to_pdf(page))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--no-pdf", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    people = ic.births(SAMPLES, ic.config()["seed"])
    for lang in LANGS:
        for kind, rows in (("library", library_rows(lang)), ("samples", sample_rows(lang, people))):
            write_csv(args.out / f"{kind}_{lang}.csv", rows)
            if not args.no_pdf:
                write_pdf(args.out / f"{kind}_{lang}.pdf", f"{kind} ({lang})", lang, rows)
            print(f"{kind} {lang}: {len(rows)} rows")


if __name__ == "__main__":
    main()
