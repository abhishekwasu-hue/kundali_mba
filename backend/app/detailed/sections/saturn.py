"""Sade Sati and Ashtama Shani, birth to age 100 (change order 14, D1.11)."""

from functools import cache
from pathlib import Path

import yaml

from backend import i18n
from backend.i18n.inflect import fill
from engine.detailed.saturn import saturn_table

from .. import cards
from ..contract import Heading, Note, Rule, Section, Table

PHRASES = Path(__file__).parents[1] / "phrases"


@cache
def phrases(name: str) -> dict:
    return yaml.safe_load((PHRASES / f"{name}.yaml").read_text(encoding="utf-8"))


def rule(entry: dict, lang: str, **words) -> Rule:
    return Rule(
        text=fill(entry["text"][lang], lang, **words), rule_ids=[entry["id"]], source=entry["source"],
        polarity=entry["polarity"],
    )  # fmt: skip


def intro(said: dict, lang: str) -> list[str]:
    return [line[lang] for line in said["intro"]]


def bindu_tone(bindus: int) -> str:
    return "good" if bindus >= 5 else "mid" if bindus >= 3 else "low"


def build(ctx) -> Section:
    said, lang, chart = phrases("saturn"), ctx.lang, ctx.chart
    data = ctx.cache.get("saturn") or ctx.cache.setdefault("saturn", saturn_table(chart))
    head = said["head"]
    blocks = [rule(said["rules"]["not_bad"], lang)]
    if "moon_sign" in chart.time_sensitive:
        blocks.append(Note(text=said["moon_note"][lang]))
    blocks.append(
        Table(
            caption=said["bav_caption"][lang],
            head=[head["sign"][lang], head["bav"][lang]],
            rows=[
                [i18n.sign(s, lang), {"v": i18n.num(n, lang), "tone": bindu_tone(n)}] for s, n in enumerate(data["bav"])
            ],
        )
    )
    blocks += cards.words_note(("bindu",), lang)
    running = None
    born = chart.birth.birth_date  # a stay that was on at birth is dated from the birth
    carded: set[str] = set()  # one card of each kind, under its first period not yet over
    for episode in data["episodes"]:
        title = fill(said["episode_heading"][lang], lang,
            kind=said["kind"][episode["kind"]][lang],
            start=i18n.month_year(max(episode["start"], born), lang),
            end=i18n.month_year(episode["end"], lang),
            a=i18n.num(int(episode["age_start"]), lang),
            b=i18n.num(int(episode["age_end"]), lang),
        )
        rows, marked = [], []
        for stay in episode["stays"]:
            if stay["end"] <= born:
                continue
            phase = said["phase"][stay["phase"] if episode["kind"] == "sade_sati" else 8][lang]
            if stay["returned"]:
                phase = f"{phase} {said['returned'][lang]}"
            day = max(stay["start"], born)
            dasha = [] if chart.time_dependent else [d.lord for d in chart.running_dasha(day)][:2]
            if stay["start"] <= ctx.as_of < stay["end"]:
                marked.append(len(rows))
                running = stay
            rows.append(
                [
                    phase,
                    i18n.sign(stay["sign"], lang),
                    i18n.fmt_date(max(stay["start"], born), lang),
                    i18n.fmt_date(stay["end"], lang),
                    {"v": i18n.num(stay["bav"], lang), "tone": bindu_tone(stay["bav"])},
                    i18n.dasha_label(dasha, lang) if dasha else "-",
                ]
            )
        blocks.append(Heading(text=title, level=3))
        blocks.append(
            Table(
                caption=title,
                head=[head[k][lang] for k in ("phase", "sign", "start", "end", "bav", "dasha")],
                rows=rows,
                marked=marked,
                wide=True,
            )
        )
        if episode["end"] > ctx.as_of:
            blocks += [cards.note(line) for line in cards.practice_note(ctx, episode["start"])]
            if episode["kind"] not in carded:
                carded.add(episode["kind"])
                ids = [f"c.saturn.{episode['kind']}", f"saturn.{episode['kind']}"]
                blocks += cards.computed(ids, lang, f"why_{episode['kind']}")
    if running:
        key = {"good": "now_good", "mid": "now_mid", "low": "now_low"}[bindu_tone(running["bav"])]
        found = [rule(said["rules"][key], lang, bav=i18n.num(running["bav"], lang))]
        if key == "now_low":
            label, notes = cards.tempered(ctx, "care")
            found += [cards.note(line) for line in ([label, *notes] if label else [])]
        blocks[1:1] = found
    if not data["complete"]:
        blocks.append(Note(text=said["incomplete"][lang]))
    for block in blocks:
        block.dense = block.dense or 1
    return Section(id="saturn", title=said["title"][lang], intro=intro(said, lang), blocks=blocks)
