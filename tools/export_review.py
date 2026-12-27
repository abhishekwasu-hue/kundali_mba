"""Write the narrated text of the 9 samples, and of one reading made from signs alone (module upload), as Markdown in
docs/review/, for a native speaker to comment on.

    python tools/export_review.py [--check]     # --check fails when the files are out of date
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.narrator import signs  # noqa: E402
from backend.narrator.karma_cards import as_markdown  # noqa: E402
from tools.make_samples import AS_OF, sample_cases  # noqa: E402

OUT = ROOT / "docs" / "review"
LANGUAGE = {"mr": "Marathi", "hi": "Hindi", "en": "English"}
# signs of a made-up chart (0 = Aries), for the reading of module upload
SIGNS_SAMPLE = (0, {"sun": 4, "moon": 9, "mars": 0, "mercury": 4, "jupiter": 2, "venus": 5, "saturn": 9, "rahu": 9,
                    "ketu": 3})  # fmt: skip


def markdown(lang: str, number: int, data, analysis) -> str:
    lines = [
        f"# {LANGUAGE[lang]} sample {number}: {data.name}",
        "",
        f"Fictional person; birth {data.birth.birth_date}, {data.birth.birth_time:%H:%M}, {data.birth.place_name}. "
        f"Written as of {AS_OF} by the rules narrator (no AI).",
        "",
        "To comment: add a line starting with `>` under the sentence, saying what to change.",
    ]
    for section in analysis.sections:
        lines += ["", f"## {section.title}", "", f"<!-- section: {section.id} -->"]
        for paragraph in section.paragraphs:
            if paragraph.heading:
                lines += ["", f"### {paragraph.heading}"]
            lines += ["", paragraph.text]
            lines += as_markdown(paragraph.cards, paragraph.notes, lang)
        for table in section.tables:
            rule = "|" + " --- |" * len(table.head)
            lines += ["", f"### {table.caption}", "", "| " + " | ".join(table.head) + " |", rule]
            lines += ["| " + " | ".join(row) + " |" for row in table.rows]
            lines += ["", table.note] if table.note else []
    return "\n".join(lines) + "\n"


def signs_markdown(lang: str) -> str:
    lines = [
        f"# {LANGUAGE[lang]} reading from signs alone (module upload)",
        "",
        "Fictional chart. Written by backend/narrator/signs.py from the signs a person typed in (no AI).",
        "",
        "To comment: add a line starting with `>` under the sentence, saying what to change.",
    ]
    for section in signs.reading(*SIGNS_SAMPLE, "Asha", lang).sections:
        lines += ["", f"## {section.title}", "", f"<!-- section: {section.id} -->"]
        for paragraph in section.paragraphs:
            lines += ["", paragraph.text]
    return "\n".join(lines) + "\n"


def main() -> int:
    check, stale = "--check" in sys.argv, []
    OUT.mkdir(parents=True, exist_ok=True)
    pages = [(OUT / f"{lang}_sample_{number}.md", markdown(lang, number, data, analysis))
             for lang, number, data, _, _, _, analysis, _ in sample_cases()]  # fmt: skip
    pages += [(OUT / f"upload_reading_{lang}.md", signs_markdown(lang)) for lang in LANGUAGE]
    for path, text in pages:
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            stale.append(path.name)
            if not check:
                path.write_text(text, encoding="utf-8")
    if stale:
        print(("out of date: " if check else "wrote ") + ", ".join(stale))
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(main())
