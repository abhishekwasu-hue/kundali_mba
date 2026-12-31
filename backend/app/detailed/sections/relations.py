"""Section "relations": maitri chakras (BPHS ch. 3) and graha drishti (ch. 26). Fixed wording only."""

from functools import lru_cache
from pathlib import Path

import yaml

from backend import i18n
from backend.app.part1 import _source
from backend.i18n.inflect import fill
from engine.constants import PLANETS, SEVEN
from engine.detailed.drishti import drishti
from engine.detailed.maitri import maitri

from .. import cards
from ..contract import Heading, Note, Rule, Section, Table

_PHRASES = Path(__file__).resolve().parents[1] / "phrases"
_TONE = {2: "good", 1: "good", 0: "mid", -1: "low", -2: "low"}


@lru_cache(maxsize=8)
def phrases(name: str) -> dict:
    return yaml.safe_load((_PHRASES / f"{name}.yaml").read_text(encoding="utf-8"))


def words(name: str, lang: str):
    table = phrases(name)["words"]
    return lambda key: table[key][lang]


def rule(name: str, rule_id: str, lang: str, **values) -> Rule:
    """A rule record of the phrase file, filled with this chart's names."""
    record = next(r for r in phrases(name)["rules"] if r["id"] == rule_id)
    return Rule(
        id=rule_id, rule_ids=[rule_id], text=fill(record["text"][lang], lang, **values),
        source=_source(record["source"], lang), polarity=record["polarity"],
    )  # fmt: skip


def _matrix(rows: dict, w, lang: str, caption: str) -> Table:
    body = []
    for p in SEVEN:
        cells = [{"v": w(f"r{rows[p][q]}"), "tone": _TONE[rows[p][q]]} if q != p else "-" for q in SEVEN]
        body.append([i18n.planet(p, lang), *cells])
    return Table(caption=caption, head=[w("planet"), *(i18n.planet(p, lang) for p in SEVEN)], rows=body, wide=True)


def build(ctx) -> Section:
    lang, chart = ctx.lang, ctx.chart
    w = words("relations", lang)
    friends, aspects = maitri(chart), drishti(chart)
    value = lambda v: i18n.num(round(v), lang)  # noqa: E731
    blocks = [Heading(text=w("compound"))]
    blocks += [_matrix(friends[key], w, lang, w(key)) for key in ("natural", "temporary", "compound")]
    blocks.append(Note(text=w("maitri_note")))
    blocks += cards.words_note(("r2", "r1", "r0", "r-1", "r-2"), lang)
    blocks.append(Heading(text=w("to_planet")))
    blocks.append(Table(
        caption=w("to_planet"), head=[w("planet"), *(i18n.planet(q, lang) for q in PLANETS)], wide=True,
        rows=[[i18n.planet(p, lang), *(value(aspects["planets"][p][q]) if q != p else "-" for q in PLANETS)]
              for p in SEVEN],
    ))  # fmt: skip
    if chart.time_dependent:
        blocks.append(Note(text=w("no_time")))
    else:
        blocks.append(Heading(text=w("to_house")))
        blocks.append(Table(
            caption=w("to_house"), head=[w("planet"), *(i18n.num(n, lang) for n in range(1, 13))], wide=True,
            rows=[[i18n.planet(p, lang), *(value(v) for v in aspects["houses"][p])] for p in SEVEN],
        ))  # fmt: skip
    blocks.append(Note(text=w("drishti_note")))
    for block in blocks:
        block.dense = block.dense or 1
    return Section(id="relations", title=w("title"), intro=[w("intro1"), w("intro2")], blocks=blocks)
