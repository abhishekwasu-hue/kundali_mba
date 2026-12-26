"""Change order 11, S10: the interchangeability test.

    python tools/interchangeability.py [--lang mr hi en] [--show 30] [--check]

Reports are built for random adult births with one fictional person (same name, work, goal and questions, so that only
the chart differs). A reading sentence printed, word for word, in more than `max_share` of them could fit anyone.

Not counted, because they are not readings of a chart: headings, table cells, the basis lines, the sign-off, the
request for more detail, and the reference blocks (house legend, glossary, Vastu note, traditional practices,
panchang notes). `bare` repeats the count with the chart placement that leads a sentence ("With Saturn in the ...:")
taken off, to show how much of the specificity is the lead.
"""

import argparse
import random
import re
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import date, time, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))  # appended, so that PYTHONPATH can point the same script at another checkout

from backend.app.part1 import build_part1  # noqa: E402
from backend.app.schemas import KundliRequest  # noqa: E402
from backend.app.service import compute, person_of  # noqa: E402
from backend.narrator.composer import RulesNarrator  # noqa: E402
from engine.depth import load_settings  # noqa: E402

LANGS = ("mr", "hi", "en")
AS_OF = date(2026, 12, 24)
REFERENCE_BLOCKS = ("houses", "glossary", "vastu", "remedies", "panchang")
SENTENCE = re.compile(r"(?<=[.।!?])(?:\s+|$)")
QUESTIONS = {
    "mr": [("career", "माझ्या करिअरची दिशा काय असावी?"), ("marriage", "लग्नासाठी चांगली वेळ कधी आहे?")],
    "hi": [("career", "मेरे करियर की दिशा क्या होनी चाहिए?"), ("marriage", "शादी के लिए अच्छा समय कब है?")],
    "en": [("career", "What direction should my career take?"), ("marriage", "When is a good time for marriage?")],
}


def config() -> dict:
    return load_settings().get("interchangeability", {"max_share": 0.2, "charts": 50, "seed": 11})


def births(n: int, seed: int) -> list[dict]:
    rng = random.Random(seed)
    return [
        {
            "birth_date": date(1950, 1, 1) + timedelta(days=rng.randrange(20000)),
            "birth_time": time(rng.randrange(24), rng.randrange(60)), "place_name": "Pune",
            "latitude": round(rng.uniform(8, 34), 4), "longitude": round(rng.uniform(69, 92), 4),
            "utc_offset_minutes": 330, "time_accuracy": "exact",
        }  # fmt: skip
        for _ in range(n)
    ]


def request(birth: dict, lang: str) -> KundliRequest:
    return KundliRequest(
        name="Asha", birth=birth, lang=lang, consent_age=True, consent_storage=True, activity="job_private",
        job_title="Accountant", goals=["goal_business"],
        questions=[{"category": c, "text": t} for c, t in QUESTIONS[lang]],
    )  # fmt: skip


def texts(part1: dict, sections: list[dict]):
    """(place, sentence) of every reading sentence of one report."""
    for block in (part1.get("partb") or {}).get("blocks", []):
        if block["id"] in REFERENCE_BLOCKS:
            continue
        for line in [*block["lines"], *(x for g in block["groups"] for x in g["lines"])]:
            yield from ((block["id"], s) for s in SENTENCE.split(line) if s)
    for place, key in (("yogas", "yogas"), ("house_scores", "house_scores")):
        for row in part1.get(key, []):
            yield from ((place, s) for s in SENTENCE.split(row["line"]) if s)
    for section in sections:
        if section["id"] == "closing":
            continue
        place = "question" if section["id"].startswith("question_") else section["id"]
        for p in section["paragraphs"]:
            if p.get("kind") != "basis":
                yield from ((place, s) for s in SENTENCE.split(p["text"]) if s)


def fixed_lines() -> set[str]:
    """Notes printed whatever the chart says."""
    try:
        from backend.narrator.depth_section import phrases
    except ImportError:  # a checkout before change order 11
        return set()
    return {v for key in ("need_detail", "transit_legend") for v in phrases()["report"][key].values()}


def disclaimers(lang: str) -> set[str]:
    """Fixed cautions and source notes, printed for every chart they concern."""
    from backend.narrator import partb_section

    say = partb_section.phrases()
    return {say["doshas"]["later"][lang], say["doshas"]["rule_source"][lang], say["summary"]["confirm"][lang]}


def from_form(lang: str) -> set[str]:
    """Library sentences chosen by what the person wrote in the form (work, hours, habits), not by the chart. With
    one person in all reports they are the same by construction; they are listed apart, never silently dropped."""
    from backend.narrator.library import library

    entries = library(lang)
    return {
        s for key, bands in entries.items() if key.startswith(("work_", "hours_", "exercise_", "meditation_"))
        for variants in bands.values() if isinstance(variants, list) for s in variants
    }  # fmt: skip


def one(birth: dict, langs: tuple[str, ...]) -> dict[str, list[tuple[str, str]]]:
    out = {}
    computed = None
    for lang in langs:
        data = request(birth, lang)
        computed = computed or compute(data.birth, AS_OF)
        chart, transits, report = computed
        person = person_of(data)
        try:
            part1 = build_part1(chart, transits, report, lang, person=person)
        except TypeError:  # a checkout before change order 11
            part1 = build_part1(chart, transits, report, lang)
        sections = RulesNarrator().narrate(chart, report, person, lang).model_dump()["sections"]
        notes = disclaimers(lang)
        out[lang] = [(place, s) for place, s in texts(part1, sections)
                     if s not in notes and place != "birth_time"]  # fmt: skip
    return out


def _bare(sentence: str) -> str:
    return sentence.split(": ", 1)[1] if ": " in sentence else sentence


def measure(reports: list[list[tuple[str, str]]], max_share: float, key=lambda s: s, skip=frozenset()) -> dict:
    """Over the reports of one language: the sentences above the limit and the share of a report they make up."""
    skip = fixed_lines() | skip
    seen: dict[str, set[int]] = defaultdict(set)
    where: dict[str, str] = {}
    for i, rows in enumerate(reports):
        for place, sentence in rows:
            if sentence not in skip and not any(x in sentence for x in skip if len(x) > 40):
                seen[key(sentence)].add(i)
                where.setdefault(key(sentence), place)
    n = len(reports)
    common = {s: len(found) / n for s, found in seen.items() if len(found) > max_share * n}
    shares = []
    for rows in reports:
        counted = [key(s) for _, s in rows if key(s) in seen]
        shares.append(sum(s in common for s in counted) / max(1, len(counted)))
    by_place: dict[str, int] = defaultdict(int)
    for s in common:
        by_place[where[s]] += 1
    return {
        "score": round(100 * sum(shares) / n, 2), "distinct": len(seen), "common": len(common),
        "by_place": dict(sorted(by_place.items())),
        "examples": sorted(((round(v, 2), where[s], s) for s, v in common.items()), reverse=True),
    }  # fmt: skip


def run(langs=LANGS, charts: int | None = None, jobs: int = 0) -> dict:
    cfg = config()
    people = births(charts or cfg["charts"], cfg["seed"])
    with ProcessPoolExecutor(max_workers=jobs or None) as pool:
        results = list(pool.map(one, people, [tuple(langs)] * len(people)))
    out = {}
    for lang in langs:
        reports = [r[lang] for r in results]
        form = from_form(lang)
        every = measure(reports, cfg["max_share"])
        charted = measure(reports, cfg["max_share"], skip=frozenset(form))
        out[lang] = {**charted, "with_form": every["common"],
                     "bare": measure(reports, cfg["max_share"], _bare, frozenset(form))}
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lang", nargs="+", default=list(LANGS))
    parser.add_argument("--show", type=int, default=0)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    found = run(tuple(args.lang))
    for lang, r in found.items():
        b = r["bare"]
        print(f"{lang}: {r['common']} of {r['distinct']} sentences above the limit; share per report {r['score']}% "
              f"(bare: {b['common']}, {b['score']}%; with form-input: {r['with_form']}); {r['by_place']}")
        for share, place, sentence in r["examples"][: args.show]:
            print(f"   {share:.2f} {place}: {sentence[:200]}")
    if args.check and any(r["common"] for r in found.values()):
        sys.exit(1)


if __name__ == "__main__":
    main()
