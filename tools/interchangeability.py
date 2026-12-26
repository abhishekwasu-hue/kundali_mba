"""The interchangeability test (change order 11, S10; scores as change order 12 sets them).

    python tools/interchangeability.py [--lang mr hi en] [--show 30] [--check]

Reports are built for random adult births with one fictional person (same name, work, goal and questions, so that only
the chart differs). A sentence "fits anyone" when it is printed in more than `max_share` of them; the score is the
share of a report's sentences that do, averaged over the reports. Two scores are printed:

- raw: the sentence as printed;
- stripped: without the reason in brackets, the leading condition clause and other templated prefixes, and with
  numbers, months, names, planets, signs, nakshatras and houses replaced by a mark. `--check` fails when it is above
  `max_stripped` (config/depth.yaml). A third number, printed and not limited, counts each ";" part of a stripped
sentence on its own: it shows the repetition that joining fixed clauses hides.

Every reading sentence counts, table cells that say something (a full stop, or six words or more) included. Left out:
headings, fixed cautions and notes on how to read a table, the basis lines (the reasons of a section, listed again),
the sign-off and the reference blocks (house legend, glossary, Vastu note, traditional practices, panchang notes).
`--show` prints the most shared stripped sentences.
"""

import argparse
import random
import re
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import date, time, timedelta
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))  # appended, so that PYTHONPATH can point the same script at another checkout

from backend import i18n  # noqa: E402
from backend.app.part1 import build_part1  # noqa: E402
from backend.app.schemas import KundliRequest  # noqa: E402
from backend.app.service import compute, person_of  # noqa: E402
from backend.narrator import qa  # noqa: E402
from backend.narrator.composer import RulesNarrator, connectives  # noqa: E402
from engine.constants import PLANETS  # noqa: E402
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
    defaults = {"max_share": 0.2, "charts": 50, "seed": 11, "max_stripped": 15}
    return {**defaults, **load_settings().get("interchangeability", {})}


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
        name="Asha", birth=birth, lang=lang, consent_age=True, consent_storage=True,
        karma={"activity": "job_private", "job_title": "Accountant", "goals": ["goal_business"]},
        questions=[{"category": c, "text": t} for c, t in QUESTIONS[lang]],
    )  # fmt: skip


def _says(cell: str, lang: str) -> bool:
    """A table cell that is a reading and not a value: a sentence, or six words or more beside names and numbers."""
    plain = _names(lang).sub(" ", BRACKET.sub("", cell))
    return cell.rstrip().endswith((".", "।", "!", "?")) or len(re.findall(f"{WORD}+", plain)) >= 6


def texts(part1: dict, sections: list[dict], lang: str = "en", reference: bool = False):
    """(place, sentence) of every reading sentence of one report."""
    for block in (part1.get("partb") or {}).get("blocks", []):
        if block["id"] in REFERENCE_BLOCKS and not reference:
            continue
        cells = [c for t in block.get("tables", []) for row in t["rows"] for c in row if _says(c, lang)]
        for line in [*block["lines"], *(x for g in block["groups"] for x in g["lines"]), *cells]:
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
        for table in section.get("tables") or []:
            cells = [c for row in table["rows"] for c in row if _says(c, lang)]
            yield from ((place, s) for c in cells for s in SENTENCE.split(c) if s)


def fixed_lines() -> set[str]:
    """Notes printed whatever the chart says."""
    try:
        from backend.narrator.depth_section import fixed_notes
    except ImportError:  # a checkout before change order 11
        return set()
    return fixed_notes()


def disclaimers(lang: str) -> set[str]:
    """Fixed cautions and source notes, printed for every chart they concern."""
    from backend.narrator import career_section, partb_section

    say = partb_section.phrases()
    advice = career_section.phrases()["line"]["disclaimer"][lang]  # change order 13: the same for every chart
    return {say["doshas"]["later"][lang], say["doshas"]["rule_source"][lang], say["summary"]["confirm"][lang], advice}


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
        out[lang] = [(place, s) for place, s in texts(part1, sections, lang)
                     if s not in notes and place != "birth_time"]  # fmt: skip
    return out


WORD = "[A-Za-z\u0900-\u097f]"
BRACKET = re.compile(r"\s*\((?:[^()]|\([^()]*\))*\)")


@cache
def _names(lang: str) -> re.Pattern:
    """Numbers, months, planets, signs, nakshatras, houses and the person's name."""
    words = {"Asha"}
    words |= {i18n.planet(p, lang) for p in PLANETS} | {i18n.sign(x, lang) for x in range(12)}
    words |= {i18n.nakshatra(x, lang) for x in range(27)} | {i18n.name("months", m, lang) for m in range(1, 13)}
    for n in range(1, 13):
        house = i18n.house(n, lang)
        words.add(house)
        if lang != "en":  # the oblique forms a template builds on the name
            words |= {house + x for x in ("ात", "ाचा", "ाची", "ाच्या", "ासाठी", "ावर", "ाला")}
    ordered = sorted(words, key=len, reverse=True)
    names = "|".join(map(re.escape, ordered))
    return re.compile(rf"(?<!{WORD})(?:{names})(?!{WORD})|[0-9०-९]+(?:[.:][0-9०-९]+)?", re.IGNORECASE)


@cache
def _prefixes(lang: str) -> tuple[str, ...]:
    before = qa.phrases()["dasha_lead"][lang].split("{dasha}")[0]
    return tuple(x for x in (*connectives(lang)["links"], before) if x)


def stripped(sentence: str, lang: str) -> str:
    """The sentence without what only says which chart it is about."""
    out = BRACKET.sub("", sentence).strip()
    for prefix in _prefixes(lang):
        out = out.removeprefix(prefix)
    # a leading condition clause or other templated prefix, ended by a colon
    while ": " in out:
        head, rest = out.split(": ", 1)
        if len(rest.split()) < 3:
            break
        out = rest
    out = _names(lang).sub("N", out)
    out = re.sub(r"N(?:[\s,;/-]+(?:and |आणि |और )?N)+", "N", out)
    return " ".join(out.split()).strip(" .।,;").casefold()


def clauses(rows: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """The strict count: each part of a sentence joined with ";" stands on its own (brackets removed first)."""
    return [(place, part) for place, s in rows for part in BRACKET.sub("", s).split("; ") if part]


def measure(reports: list[list[tuple[str, str]]], max_share: float, key=lambda s: s, skip=frozenset()) -> dict:
    """Over the reports of one language: the sentences above the limit and the share of a report they make up."""
    seen: dict[str, set[int]] = defaultdict(set)
    where: dict[str, str] = {}
    for i, rows in enumerate(reports):
        for place, sentence in rows:
            if sentence not in skip:
                seen[key(sentence)].add(i)
                where.setdefault(key(sentence), place)
    n = len(reports)
    common = {s: len(found) / n for s, found in seen.items() if len(found) > max_share * n}
    shares, by_place = [], defaultdict(float)
    for rows in reports:
        counted = [(place, key(s)) for place, s in rows if s not in skip]
        shares.append(sum(s in common for _, s in counted) / max(1, len(counted)))
        for place, s in counted:
            if s in common:
                by_place[place] += 1 / n
    return {
        "score": round(100 * sum(shares) / n, 2), "distinct": len(seen), "common": len(common),
        "sentences": round(sum(len(r) for r in reports) / n),
        "by_place": {k: round(v, 1) for k, v in sorted(by_place.items(), key=lambda x: -x[1])},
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
        skip = frozenset(fixed_lines())
        out[lang] = {
            "raw": measure(reports, cfg["max_share"], skip=skip),
            "stripped": measure(reports, cfg["max_share"], lambda s, lang=lang: stripped(s, lang), skip),
            "clauses": measure([clauses(r) for r in reports], cfg["max_share"],
                               lambda s, lang=lang: stripped(s, lang), skip),
        }
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lang", nargs="+", default=list(LANGS))
    parser.add_argument("--show", type=int, default=0)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    cfg = config()
    found = run(tuple(args.lang))
    over = []
    for lang, r in found.items():
        raw, bare = r["raw"], r["stripped"]
        print(f"{lang}: raw {raw['score']}% ({raw['common']} sentences); stripped {bare['score']}% "
              f"({bare['common']} sentences, limit {cfg['max_stripped']}%); {bare['sentences']} sentences a report; "
              f"clause by clause {r['clauses']['score']}% (not limited, B383); "
              f"shared sentences per report by section: {bare['by_place']}")  # fmt: skip
        for share, place, sentence in bare["examples"][: args.show]:
            print(f"   {share:.2f} {place}: {sentence[:200]}")
        if bare["score"] > cfg["max_stripped"]:
            over.append(lang)
    if args.check and over:
        sys.exit(f"stripped score above {cfg['max_stripped']}%: {', '.join(over)}")


if __name__ == "__main__":
    main()
