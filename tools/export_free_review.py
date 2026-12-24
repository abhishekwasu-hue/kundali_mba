"""Write the Marathi and Hindi free-feature, learn and Vastu texts as Markdown for a reader, in docs/review/.

python tools/export_free_review.py [--check]     # --check fails when the files are out of date
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.narrator.free_texts import CONTENT, texts  # noqa: E402
from tools.lint_free import LEARN, leaves, vastu_texts  # noqa: E402

OUT = ROOT / "docs" / "review"
HEADER = {
    "mr": "# मराठी मोफत सेवांचा मजकूर तपासणी\n\nकसे तपासायचे: `HOW_TO_REVIEW.md`.",
    "hi": "# हिंदी निःशुल्क सेवाओं के पाठ की जाँच\n\nजाँच कैसे करें: `HOW_TO_REVIEW.md`.",
}


def markdown(lang: str) -> str:
    lines, group = [HEADER[lang]], None
    for path, text in leaves(texts(lang)):
        if path[0] != group:
            group = path[0]
            lines += ["", f"## {group}", ""]
        lines.append(f"- [{'.'.join(map(str, path))}] {text}")
    for slug in LEARN:
        article = (CONTENT / "learn" / lang / f"{slug}.md").read_text(encoding="utf-8").strip()
        lines += ["", f"## learn/{slug}", "", "#" + article.replace("\n# ", "\n## ")]
    lines += ["", "## vastu", ""]
    lines += [f"- [{key}] {text}" for key, text in vastu_texts(lang).items()]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    stale = []
    for lang in ("mr", "hi"):
        path, text = OUT / f"free_{lang}.md", markdown(lang)
        if "--check" in argv:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                stale.append(path.name)
        else:
            path.write_text(text, encoding="utf-8")
            print(f"wrote {path.name}")
    if stale:
        print(f"out of date: {', '.join(stale)} (run python tools/export_free_review.py)")
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
