"""Change order 15, K5.4: the review pack of the karma-centred guidance. Ten made-up births in each of mr, hi and en;
for each, one domain section of the report before and after the change, as a desktop and as a phone show it.

    git worktree add --detach /tmp/before <commit before the change>     # its engine/ephe file must be there too
    CHROMIUM_PATH=... python tools/export_karma_samples.py --before /tmp/before

All people are fictional (tests/regression_set.py). No LLM and no network.
"""

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "docs" / "review" / "samples" / "karma_guidance"
LANGS = ("mr", "hi", "en")
DOMAINS = ("career", "money", "family", "partnership", "learning", "health_mind")
SCREENS = {"desktop": (1000, 1100), "phone": (390, 1500)}  # width, height kept of the section
QUALITY = 40
SAMPLES = 5  # random births besides the five dummies


def dump(root: Path, folder: Path) -> None:
    """The report of every sample, as HTML, by the code of the checkout at `root`."""
    sys.path[:0] = [str(root), str(root / "tools")]
    import detailed_regression
    from karma_regression import report_of

    from backend.app.pdf import render_html

    for lang in LANGS:
        for k, case in enumerate(detailed_regression.people(SAMPLES), 1):
            data = report_of(case, lang)
            document = {"name": case["name"], "birth": case["birth"], **data}
            (folder / f"{lang}_{k:02d}.html").write_text(render_html(document, lang), encoding="utf-8")


def pick(page, number: int) -> str:
    """A domain section of the new report that carries a factor card; the samples take turns."""
    carded = [d for d in DOMAINS if page.query_selector(f"div.partb.{d} .factor")]
    return carded[number % len(carded)] if carded else DOMAINS[0]


def shoot(page, domain: str, width: int, height: int, path: Path) -> bool:
    box = page.evaluate(
        "d => { const e = document.querySelector('div.partb.' + d); if (!e) return null;"
        " const r = e.getBoundingClientRect(); return [r.top + scrollY, r.height]; }", domain)  # fmt: skip
    if box is None:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=path, type="jpeg", quality=QUALITY, full_page=True,
                    clip={"x": 0, "y": box[0], "width": width, "height": max(1, min(box[1], height))})  # fmt: skip
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--before", type=Path, help="a checkout of the code before the change")
    parser.add_argument("--dump", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--root", type=Path, default=HERE, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.dump:
        dump(args.root, args.dump)
        return 0
    if not args.before:
        parser.error("--before is needed")
    from playwright.sync_api import sync_playwright

    options = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
    rows = []
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        folders = {}
        for when, root in (("before", args.before), ("after", HERE)):
            folders[when] = Path(tmp) / when
            folders[when].mkdir()
            env = os.environ | {"PYTHONPATH": str(root)}
            subprocess.run([sys.executable, __file__, "--dump", str(folders[when]), "--root", str(root)],
                           check=True, env=env)  # fmt: skip
        browser = p.chromium.launch(**options)
        for lang in LANGS:
            for k in range(1, SAMPLES + 6):
                name = f"{lang}_{k:02d}"
                domain = ""
                for when in ("after", "before"):
                    for screen, (width, height) in SCREENS.items():
                        page = browser.new_page(viewport={"width": width, "height": 800})
                        page.goto((folders[when] / f"{name}.html").as_uri(), wait_until="load")
                        domain = domain or pick(page, k)
                        target = OUT / lang / f"{k:02d}_{domain}_{when}_{screen}.jpg"
                        if not shoot(page, domain, width, height, target):
                            print(f"{name} {when}: no section {domain}")
                        page.close()
                rows.append(f"| {lang} | {k:02d} | {domain} |")
                print(name, domain)
        browser.close()
    (OUT / "README.md").write_text("\n".join([
        "# Karma-centred guidance: review samples",
        "",
        "Written by `python tools/export_karma_samples.py`. All people are fictional (`tests/regression_set.py`):",
        "samples 01-05 are the PROMPT 08 dummies, 06-10 random births. Each row is one domain section of the report,",
        "before and after change order 15, on a desktop and on a phone (the top of the section):",
        "`<lang>/<sample>_<section>_<before|after>_<desktop|phone>.jpg`. Regression counts: [counts.md](counts.md).",
        "",
        "For the owner and astrologer: is every item a full plain sentence, does each weak point say what to do, and is",
        "any of it frightening, tied to a scale of money, or wrong for the chart?",
        "",
        "| Language | Sample | Section |",
        "|---|---|---|",
        *rows,
        "",
    ]), encoding="utf-8")  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
