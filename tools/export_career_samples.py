"""Change order 13 (C5): ten career and trade sample reports per language for the astrologer, in
docs/review/career_samples/.

    python tools/export_career_samples.py [--check]      # --check fails when the Markdown is out of date

Each file is one random (fictional) birth: the career blocks of the report and the answers to the comparison
question, a market-trading question and a business question, with the rule ids behind each sentence in an appendix.
"""

import sys
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.app.part1 import build_part1  # noqa: E402
from backend.app.schemas import KundliRequest  # noqa: E402
from backend.app.service import compute, person_of  # noqa: E402
from backend.narrator.composer import RulesNarrator  # noqa: E402
from backend.narrator.karma_cards import as_markdown, compact_document  # noqa: E402
from backend.narrator.trace import Trace, sentences  # noqa: E402
from tools import interchangeability as ic  # noqa: E402

OUT = ROOT / "docs" / "review" / "career_samples"
COUNT, SEED = 10, 13
QUESTIONS = {
    "mr": [("career", "नोकरी, व्यवसाय, शेती की व्यापार: कुठे लक्ष द्यावे?"),
           ("money", "मी हेज करून ऑप्शन ट्रेडिंग करतो; यात वाढ कधी करावी?"),
           ("business", "मी स्वतःचा व्यवसाय सुरू करावा का, आणि कधी?")],
    "hi": [("career", "नौकरी, व्यवसाय, खेती या व्यापार: कहाँ ध्यान दूँ?"),
           ("money", "मैं हेज करके ऑप्शन ट्रेडिंग करता हूँ; इसे कब बढ़ाऊँ?"),
           ("business", "क्या मुझे अपना व्यवसाय शुरू करना चाहिए, और कब?")],
    "en": [("career", "Job, business, farming or trade: where should I focus?"),
           ("money", "I sell options with a hedge. When should I scale my trading?"),
           ("business", "Should I start a business, and when?")],
}  # fmt: skip


def request(birth: dict, lang: str) -> KundliRequest:
    data = ic.request(birth, lang).model_dump()
    data["questions"] = [{"category": c, "text": t} for c, t in QUESTIONS[lang]]
    return KundliRequest(**data)


@cache
def _computed(key: tuple):
    return compute(request(dict(key), "en").birth, ic.AS_OF)


def computed(birth: dict, lang: str):
    return (request(birth, lang), *_computed(tuple(sorted(birth.items()))))


def markdown(number: int, birth: dict, lang: str) -> str:
    data, chart, transits, report = computed(birth, lang)
    trace = Trace()
    part1 = build_part1(chart, transits, report, lang, person=person_of(data), trace=trace)
    analysis = RulesNarrator().narrate(chart, report, person_of(data), lang)
    compact_document(part1, analysis.sections, lang)
    appendix: list[str] = []

    def line(text: str) -> str:
        out = []
        for one in sentences(text):
            if found := trace.find(one):
                conditions, ids = found
                appendix.append(f"{len(appendix) + 1}. {' '.join(conditions)}" + (f" | {' '.join(ids)}" if ids else ""))
                one = f"{one} [{len(appendix)}]"
            out.append(one)
        return " ".join(out)

    def table(t: dict) -> list[str]:
        head = ["", f"*{t['caption']}*" if t["caption"] else "", "", "| " + " | ".join(t["head"]) + " |"]
        note = ["", t["note"]] if t.get("note") else []
        return [*head, "|" + " --- |" * len(t["head"]), *("| " + " | ".join(row) + " |" for row in t["rows"]), *note]

    out = [f"# {number:02d} ({lang}) - {data.birth.birth_date} {data.birth.birth_time:%H:%M}, "
           f"{data.birth.latitude}, {data.birth.longitude}"]  # fmt: skip
    for block in part1["partb"]["blocks"]:
        if not block["id"].startswith("career_"):
            continue
        out += ["", f"## {block['title']}", ""] + [f"- {line(x)}" for x in block["lines"]]
        out += as_markdown(block.get("cards", []), block.get("notes", []), lang)
        for group in block["groups"]:
            out += ["", f"### {group['heading']}", ""] + [f"- {line(x)}" for x in group["lines"]]
            out += as_markdown(group.get("cards", []), group.get("notes", []), lang)
        for t in block["tables"]:
            out += table(t)
    for section in analysis.sections:
        if not section.id.startswith("question_"):
            continue
        out += ["", f"## {section.title}", ""]
        for p in section.paragraphs:
            out += [line(p.text), ""]
            out += as_markdown(p.cards, p.notes, lang)
        for t in section.tables:
            out += table(t.model_dump())
    return "\n".join([*out, "", "## Appendix: condition ids | rule ids", "", *appendix]) + "\n"


def main(argv: list[str]) -> int:
    check, stale = "--check" in argv, []
    OUT.mkdir(parents=True, exist_ok=True)
    for lang in ic.LANGS:
        for i, birth in enumerate(ic.births(COUNT, SEED), 1):
            path, text = OUT / f"{lang}_{i:02d}.md", markdown(i, birth, lang)
            if not check:
                path.write_text(text, encoding="utf-8")
            elif not path.exists() or path.read_text(encoding="utf-8") != text:
                stale.append(path.name)
        print(f"{lang}: {COUNT}")
    if stale:
        print(f"out of date: {', '.join(stale)} (run python tools/export_career_samples.py)")
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
