"""Lal Kitab, a separate system (change order 14, D1.17). Hidden until the owner supplies the source pages.

The pages and the rule records written from them stay outside the repository: the environment variable
LALKITAB_SOURCE_DIR names a folder that holds rules.yaml, in the shape of content/lalkitab/rules.yaml. Records are
own-words paraphrases with edition and page; only those with status "ready" are printed."""

import os
from pathlib import Path

import yaml

from backend import i18n
from backend.i18n.inflect import fill
from engine.constants import PLANETS
from engine.detailed.lalkitab import lalkitab

from ..contract import ChartBlock, Rule, Section
from .saturn import intro, phrases

ENV = "LALKITAB_SOURCE_DIR"
REPO = Path(__file__).resolve().parents[4]


def ready_rules() -> list[dict]:
    folder = os.environ.get(ENV)
    if not folder:
        return []
    path = (Path(folder) / "rules.yaml").resolve()
    # copyrighted text must never be served from inside the public repository
    if path.is_relative_to(REPO) or not path.is_file():
        return []
    records = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    return [r for r in records if r.get("status") == "ready"]


def build(ctx) -> Section | None:
    records = ready_rules()
    data = lalkitab(ctx.chart, ctx.as_of) if records else None
    if data is None:
        return None
    said, lang = phrases("lalkitab"), ctx.lang
    cells: list[list[dict]] = [[] for _ in range(12)]
    for p in PLANETS:
        cells[data["planets"][p] - 1].append({"id": p, "retrograde": False, "combust": False, "exalted": False})
    blocks: list = [ChartBlock(title=said["chart_title"][lang], chart={"lagna_sign": 0, "planets_by_sign": cells})]
    for r in records:
        when = r.get("condition") or {}
        if data["planets"].get(when.get("planet")) != when.get("house"):
            continue
        remedy = (r.get("remedy") or {}).get(lang)
        blocks.append(
            Rule(
                text=f"{i18n.planet(when['planet'], lang)}: {r['result'][lang]}",
                rule_ids=[r["id"]],
                source=fill(said["page"][lang], lang, edition=r["edition"], page=i18n.num(r["page"], lang)),
                polarity=r.get("polarity", "mixed"),
                detail=fill(said["optional"][lang], lang, remedy=remedy) if remedy else None,
            )
        )
    return Section(id="lalkitab", title=said["title"][lang], intro=intro(said, lang), system="lalkitab", blocks=blocks)
