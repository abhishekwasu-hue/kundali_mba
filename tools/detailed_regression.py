"""Change order 14, D4.3: the PROMPT 08 dummies and 300 random births build and pass the checks of the detailed
patrika in all three languages; a small sample is printed to PDF and the page counts are written down.

    python tools/detailed_regression.py                 # everything, writes docs/review/samples/detailed/page_counts.md
    python tools/detailed_regression.py --random 6 --pdf 0   # a quick look; writes nothing unless --pdf is above 0

All people are fictional (tests/regression_set.py).
"""

import argparse
import io
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pypdf import PdfReader  # noqa: E402

from backend.app import pdf  # noqa: E402, F401 - the import order of the app
from backend.app.detailed import builder, render  # noqa: E402
from backend.app.detailed.contract import dump  # noqa: E402
from backend.app.detailed.validator import validate  # noqa: E402
from engine import compute_chart  # noqa: E402
from engine.models import BirthInput  # noqa: E402
from tests.regression_set import SEED, cases  # noqa: E402

OUT = ROOT / "docs" / "review" / "samples" / "detailed" / "page_counts.md"
LANGS = ("mr", "hi", "en")
RANDOM = 300
PDF_RANDOM = 7  # random births printed besides the dummies
LOW, HIGH = 50, 80  # D3.6: a full-life report outside this is worth a look


def people(random_count: int = RANDOM) -> list[dict]:
    """The dummies and a fixed choice of the random births of the regression set."""
    all_cases = cases()
    dummies = [c for c in all_cases if c["group"] == "dummy"]
    others = [c for c in all_cases if c["group"] not in ("dummy", "golden")]
    return dummies + random.Random(SEED).sample(others, min(random_count, len(others)))


def document(case: dict, lang: str) -> dict:
    birth = BirthInput(**case["birth"])
    ctx = builder.Ctx(chart=compute_chart(birth), birth=birth, name=case["name"], lang=lang, as_of=case["as_of"])
    return dump(builder.build(ctx))


def section_pages(data: bytes) -> tuple[int, list[tuple[str, int]]]:
    """(pages, [(section title, pages)]) from the PDF bookmarks; the second level holds the sections."""
    reader = PdfReader(io.BytesIO(data))

    def walk(items, depth=0):
        for item in items:
            if isinstance(item, list):
                yield from walk(item, depth + 1)
            elif depth == 1:
                yield item.title, reader.get_destination_page_number(item)

    starts = list(walk(reader.outline))
    ends = [p for _, p in starts[1:]] + [len(reader.pages)]
    return len(reader.pages), [(title, end - start) for (title, start), end in zip(starts, ends, strict=True)]


def _run(job: tuple[dict, str, bool]) -> dict:
    case, lang, printed = job
    out = {"id": case["id"], "lang": lang, "group": case["group"], "problems": [], "pages": None, "sections": []}
    try:
        data = document(case, lang)
        out["problems"] = validate(data, private=(case["name"], case["birth"]["place_name"]))
        if printed:
            out["pages"], out["sections"] = section_pages(render.render_pdf(data))
    except Exception as error:  # noqa: BLE001 - one bad birth must not hide the others
        out["problems"] = [f"{type(error).__name__}: {error}"]
    return out


def report(results: list[dict]) -> str:
    printed = [r for r in results if r["pages"]]
    lines = [
        "# Detailed patrika: regression and page counts",
        "",
        "Written by `python tools/detailed_regression.py`. All people are fictional (`tests/regression_set.py`).",
        "",
        f"- Births: {len({r['id'] for r in results})}, documents built and checked (3 languages): {len(results)}.",
        f"- Documents with a problem: {sum(bool(r['problems']) for r in results)}.",
        f"- Printed to PDF: {len(printed)}. A4 pages: {min(r['pages'] for r in printed)} to "
        f"{max(r['pages'] for r in printed)}. A warning is raised under {LOW} or over {HIGH}.",
        "",
        "| Birth | mr | hi | en |",
        "|---|---|---|---|",
    ]
    for i in dict.fromkeys(r["id"] for r in printed):
        by_lang = {r["lang"]: r["pages"] for r in printed if r["id"] == i}
        cells = [f"{by_lang[x]}{'' if LOW <= by_lang[x] <= HIGH else ' (warning)'}" for x in LANGS]
        lines.append(f"| {i} | {' | '.join(cells)} |")
    first = printed[0]["id"]
    one = {r["lang"]: r["sections"] for r in printed if r["id"] == first}
    lines += ["", f"## Pages per section, `{first}`", "", "| Section | mr | hi | en |", "|---|---|---|---|"]
    for k, (title, _) in enumerate(one["en"]):
        lines.append(f"| {title if k else '1. Cover and contents'} | {' | '.join(str(one[x][k][1]) for x in LANGS)} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--random", type=int, default=RANDOM, help="random births besides the dummies")
    parser.add_argument("--pdf", type=int, default=PDF_RANDOM, help="random births printed (dummies are printed too)")
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    args = parser.parse_args(argv)
    chosen = people(args.random)
    dummies = sum(c["group"] == "dummy" for c in chosen)
    printed = {c["id"] for c in chosen[: dummies + args.pdf]} if args.pdf else set()
    jobs = [(c, lang, c["id"] in printed) for c in chosen for lang in LANGS]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(_run, jobs, chunksize=1))
    bad = [r for r in results if r["problems"]]
    for r in bad[:30]:
        print(f"{r['id']} {r['lang']}: {r['problems'][:5]}")
    for r in results:
        if r["pages"] and not LOW <= r["pages"] <= HIGH:
            print(f"warning: {r['id']} {r['lang']}: {r['pages']} pages")
    print(f"{len(results)} documents, {len(bad)} with problems, {sum(bool(r['pages']) for r in results)} printed")
    if printed and not bad:
        OUT.write_text(report(results), encoding="utf-8")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
