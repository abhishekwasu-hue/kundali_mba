"""Write the narrated text of the 9 samples as Markdown in docs/review/, for a native speaker to comment on.

    python tools/export_review.py [--check]     # --check fails when the files are out of date
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.make_samples import AS_OF, sample_cases  # noqa: E402

OUT = ROOT / "docs" / "review"
LANGUAGE = {"mr": "Marathi", "hi": "Hindi", "en": "English"}


def markdown(lang: str, number: int, data, analysis) -> str:
    lines = [
        f"# {LANGUAGE[lang]} sample {number}: {data.name}",
        "",
        f"Fictional person; birth {data.birth.birth_date}, {data.birth.birth_time:%H:%M}, {data.birth.place_name}. "
        f"Written as of {AS_OF} from the fixed templates (no AI).",
        "",
        "To comment: add a line starting with `>` under the sentence, saying what to change.",
    ]
    for section in analysis.sections:
        lines += ["", f"## {section.title}", "", f"<!-- section: {section.id} -->"]
        for paragraph in section.paragraphs:
            if paragraph.heading:
                lines += ["", f"### {paragraph.heading}"]
            lines += ["", paragraph.text]
    return "\n".join(lines) + "\n"


def main() -> int:
    check, stale = "--check" in sys.argv, []
    OUT.mkdir(parents=True, exist_ok=True)
    for lang, number, data, _, _, _, analysis, _ in sample_cases():
        path, text = OUT / f"{lang}_sample_{number}.md", markdown(lang, number, data, analysis)
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            stale.append(path.name)
            if not check:
                path.write_text(text, encoding="utf-8")
    if stale:
        print(("out of date: " if check else "wrote ") + ", ".join(stale))
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(main())
