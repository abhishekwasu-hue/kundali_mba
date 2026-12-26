"""Change order 12, D: reads the reviewers' comments back from the language pack CSVs.

    python tools/import_language_review.py FILE.csv [FILE.csv ...] [--into docs/review/language_pack/comments.yaml]

Every filled "reviewer comment" is kept in one file, by language and rule ID, with the text it was made on. For a
library row the tool says whether that text has changed since. Nothing in the library is edited by itself.
"""

import argparse
import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.export_language_pack import HEAD, LANGS, OUT, library_rows  # noqa: E402


def comments_of(path: Path) -> list[dict]:
    """The commented rows of one CSV; its language is the end of its name (library_mr.csv)."""
    lang = path.stem.rsplit("_", 1)[-1]
    if lang not in LANGS:
        raise SystemExit(f"{path.name}: the file name must end with _{' or _'.join(LANGS)}")
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if missing := set(HEAD) - set(reader.fieldnames or []):
            raise SystemExit(f"{path.name}: missing columns {sorted(missing)}")
        return [{"lang": lang, "id": row[HEAD[0]], "text": row[HEAD[3]], "comment": row[HEAD[4]].strip()}
                for row in reader if (row[HEAD[4]] or "").strip()]  # fmt: skip


def merge(found: list[dict], into: Path) -> list[dict]:
    """The comments of the file and the new ones; the same id, language, text and comment is kept once."""
    old = yaml.safe_load(into.read_text(encoding="utf-8")) if into.is_file() else []
    current = {lang: {r[0]: r[3] for r in library_rows(lang)} for lang in {x["lang"] for x in found}}
    out = {(x["lang"], x["id"], x["text"], x["comment"]): x for x in old or []}
    for x in found:
        if not x["id"].startswith("sample"):
            x["status"] = "open" if current[x["lang"]].get(x["id"]) == x["text"] else "text changed since export"
        out.setdefault((x["lang"], x["id"], x["text"], x["comment"]), x)
    return list(out.values())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--into", type=Path, default=OUT / "comments.yaml")
    args = parser.parse_args()
    found = [x for path in args.files for x in comments_of(path)]
    merged = merge(found, args.into)
    args.into.parent.mkdir(parents=True, exist_ok=True)
    args.into.write_text(yaml.safe_dump(merged, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")
    print(f"{len(found)} comments read, {len(merged)} in {args.into}")


if __name__ == "__main__":
    main()
