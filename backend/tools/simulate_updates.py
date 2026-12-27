"""S8.2: twelve months of subscription messages for 50 fictional profiles, and the review pack of the templates.

    python backend/tools/simulate_updates.py [--profiles 50] [--out docs/review/subscription_templates]

Writes templates_<lang>.md (every template the owner approves), samples_<lang>.md (30 messages each) and
simulation.md. Nothing is stored or sent. Births are random; no real person."""

import argparse
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date, time, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT))

from backend.updates import contract, events  # noqa: E402
from backend.updates.compose import templates  # noqa: E402
from backend.updates.messages import INTERPRETIVE, Writer, validate  # noqa: E402
from backend.updates.planner import month_end, plan_month  # noqa: E402
from engine import BirthInput, compute_chart  # noqa: E402
from tools.interchangeability import SENTENCE, clauses, config, measure, stripped  # noqa: E402

PACK = ROOT / "docs" / "review" / "subscription_templates"
START = date(2027, 1, 1)
MONTHS = 12
SAMPLES = 30
TITLES = {"mr": "मराठी", "hi": "हिन्दी", "en": "English"}
ACCURACY = ("exact",) * 8 + ("approximate_15min", "unknown")


def births(n: int, seed: int = 16) -> list[dict]:
    rng = random.Random(seed)
    return [
        {
            "name": f"Sample {i + 1}",
            "birth_date": date(1960, 1, 1) + timedelta(days=rng.randrange(16000)),
            "birth_time": time(rng.randrange(24), rng.randrange(60)),
            "latitude": round(rng.uniform(9, 30), 4),
            "longitude": round(rng.uniform(70, 88), 4),
            "time_accuracy": rng.choice(ACCURACY),
            "topics": tuple(rng.sample(contract.TOPICS, rng.randrange(4))),
            "lang": contract.LANGS[i % 3],
        }
        for i in range(n)
    ]


def simulate(job: tuple[int, dict]) -> dict:
    """One profile's year, planned month by month as the worker does it."""
    number, person = job
    name, lang, topics = person["name"], person["lang"], person["topics"]
    chart = compute_chart(BirthInput(**{k: v for k, v in person.items() if k not in ("name", "lang", "topics")}))
    cap = contract.config()["messages"]["max_per_month"]
    writers = {x: Writer(chart, x, name, seed=name) for x in contract.LANGS}
    out = {"lang": lang, "counts": [], "messages": [], "problems": [], "pd": 0, "pd_all": 0, "sentences": {}}
    month = START
    seen: set[str] = set()
    for _ in range(MONTHS):
        found = events.detect(chart, month, contract.config()["messages"]["horizon_days"], topics)
        slots = plan_month(found, month, cap)
        out["counts"].append(len(slots))
        for k, slot in enumerate(slots):
            for x, writer in writers.items():
                message = writer.message(slot, found, f"sim{number:03d}{month:%m}{k}")
                out["problems"] += [f"{name} {message.send_on} {x}: {p}" for p in validate(message)]
                out["sentences"].setdefault(x, []).extend(
                    (b.part, s) for b in message.blocks if b.part in INTERPRETIVE for s in SENTENCE.split(b.text) if s
                )
                if x == lang:
                    out["messages"].append(message)
        inside = [e for e in found if month <= e.date <= month_end(month) and e.kind == "pd_change"]
        seen.update(e.key for e in inside)
        month = month_end(month) + timedelta(days=1)
    out["pd"] = len(seen)
    if not chart.time_dependent:
        last = month - timedelta(days=1)
        out["pd_all"] = sum(START <= p.start <= last and p.start != a.start
                            for m in chart.timeline for a in m.children for p in a.children)  # fmt: skip
    return out


def pick(messages: list, n: int = SAMPLES) -> list:
    """A spread: round-robin over the kinds."""
    by_kind: dict[str, list] = {}
    for m in messages:
        by_kind.setdefault(m.kind, []).append(m)
    out: list = []
    depth = 0
    while len(out) < n and any(depth < len(v) for v in by_kind.values()):
        out += [v[depth] for _, v in sorted(by_kind.items()) if depth < len(v)]
        depth += 1
    return out[:n]


def sample_text(message, number: int) -> str:
    lines = [f"## {number}. {message.title}", "",
             f"`{message.kind}` | {message.send_on} | templates: {', '.join(message.templates)}", "",
             f"**Short ({len(message.short)}):** {message.short}", ""]  # fmt: skip
    for b in message.blocks:
        if b.heading:
            lines += [f"### {b.heading}", ""]
        source = f" _({b.source})_" if b.source else ""
        lines += [f"{b.text}{source}{' [app page only]' if b.private else ''}", ""]
    return "\n".join(lines)


def template_pack(lang: str) -> str:
    out = [f"# Subscription message templates: {TITLES[lang]}", "",
           "Each template stays `review_pending`, and nothing made from it is sent, until the owner approves it in the "
           "admin panel. A changed text needs a new approval.", ""]  # fmt: skip
    for t in templates():
        if t["lang"] == lang:
            out += [f"## {t['id']}", "", f"hash `{t['hash'][:12]}`", "", "```text", t["body"], "```", ""]
    return "\n".join(out)


def specificity(results: list[dict]) -> dict[str, tuple[float, float, float]]:
    """{language: (raw, stripped, clause by clause)} scores of the profiles' sentences."""
    out, share = {}, config()["max_share"]
    for lang in contract.LANGS:
        rows = [r["sentences"].get(lang, []) for r in results]

        def key(s, lang=lang):
            return stripped(s, lang)

        out[lang] = (measure(rows, share)["score"], measure(rows, share, key)["score"],
                     measure([clauses(r) for r in rows], share, key)["score"])  # fmt: skip
    return out


def report(results: list[dict]) -> str:
    cap = contract.config()["messages"]["max_per_month"]
    counts = [c for r in results for c in r["counts"]]
    pd, pd_all = sum(r["pd"] for r in results), sum(r["pd_all"] for r in results)
    problems = [p for r in results for p in r["problems"]]
    lines = [
        "# Twelve-month simulation of the subscription messages (S8.2)", "",
        f"{len(results)} fictional profiles, {START} to {month_end(START.replace(month=12))}, cap {cap} a month.", "",
        "## Messages per profile per month", "",
        f"average {sum(counts) / len(counts):.2f}, minimum {min(counts)}, maximum {max(counts)}; "
        f"months over the cap: {sum(c > cap for c in counts)}.", "",
        "| messages in a month | profile-months |", "|---|---|",
        *(f"| {n} | {c} |" for n, c in sorted(Counter(counts).items())), "",
        "## Pratyantar changes filtered out (S1.3)", "",
        f"{pd_all} Pratyantar changes fell in the year (profiles with a birth time); {pd} passed the significance "
        f"threshold, so {100 * (1 - pd / pd_all):.1f}% were filtered out.", "",
        "## Validators (S8.4)", "",
        f"Messages checked in three languages: {3 * sum(counts)}; problems: {len(problems)}.",
        *(f"- {p}" for p in problems[:20]), "",
        "## Specificity (interchangeability of interpretive sentences)", "",
        "The validator of change orders 12 and 15 (tools/interchangeability.py): the share of a profile's sentences "
        "that more than 20% of the profiles also get, after names, dates, planets and houses are removed. The limit "
        f"is {config()['max_stripped']}% (config/depth.yaml). The last column counts each part of a sentence joined "
        'with ";" on its own: it shows the fixed wording that joining hides, and is not limited (B383).', "",
        "| language | raw % | stripped % | clause by clause % |", "|---|---|---|---|",
    ]  # fmt: skip
    for lang, (raw, bare, parts) in specificity(results).items():
        lines.append(f"| {lang} | {raw} | {bare} | {parts} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--profiles", type=int, default=50)
    parser.add_argument("--out", type=Path, default=PACK)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor() as pool:
        results = list(pool.map(simulate, enumerate(births(args.profiles))))
    for lang in contract.LANGS:
        (args.out / f"templates_{lang}.md").write_text(template_pack(lang), encoding="utf-8")
        found = [m for r in results for m in r["messages"] if m.lang == lang]
        body = [f"# Sample messages: {TITLES[lang]} (fictional profiles)", ""]
        body += [sample_text(m, i) for i, m in enumerate(pick(found), 1)]
        (args.out / f"samples_{lang}.md").write_text("\n".join(body), encoding="utf-8")
    text = report(results)
    (args.out / "simulation.md").write_text(text, encoding="utf-8")
    print(text)
    over = any(c > contract.config()["messages"]["max_per_month"] for r in results for c in r["counts"])
    alike = any(bare > config()["max_stripped"] for _, bare, _ in specificity(results).values())
    return 1 if over or alike or any(r["problems"] for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
