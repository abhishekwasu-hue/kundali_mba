"""All nine planets today and the sign changes of the coming year (change order 14, D1.12)."""

from backend import i18n
from backend.i18n.inflect import fill
from backend.narrator.transit_section import phrases as themes
from engine.detailed.gochara import gochara

from .. import cards
from ..contract import Heading, Note, Section, Table
from .saturn import bindu_tone, intro, phrases, rule


def build(ctx) -> Section:
    said, lang = phrases("transits"), ctx.lang
    data = ctx.cache.get("gochara") or ctx.cache.setdefault("gochara", gochara(ctx.chart, ctx.as_of))
    head, dash, unknown = said["head"], said["none"][lang], ctx.chart.time_dependent
    rows, readings = [], []
    for p in data["planets"]:
        place = f"{i18n.sign(p['sign'], lang)} {i18n.num(int(p['degree']), lang)}°"
        if p["retrograde"] and p["id"] not in ("rahu", "ketu"):
            place += f" {said['retro'][lang]}"
        if not p["favourable"] or p["vedha_house"] is None:
            vedha = dash
        elif p["vedha_by"]:
            names = ", ".join(i18n.planet(x, lang) for x in p["vedha_by"])
            vedha = fill(said["vedha_by"][lang], lang, planets=names)
        else:
            vedha = said["vedha_free"][lang]
        bav = p["bav"]
        row = [i18n.planet(p["id"], lang), place]
        if not unknown:
            row.append(i18n.num(p["house_lagna"], lang))
        bindus = dash if bav is None else {"v": i18n.num(bav, lang), "tone": bindu_tone(bav)}
        row += [i18n.num(p["house_moon"], lang), bindus, vedha]
        rows.append(row)
        key = "other" if not p["favourable"] else "blocked" if p["vedha_by"] else "good"
        readings.append(
            rule(
                said["rules"][key],
                lang,
                planet=i18n.planet(p["id"], lang),
                house=i18n.num(p["house_moon"], lang),
                theme=themes()["houses"][p["house_moon"]][lang],
            )
        )
        if key != "good":
            kind = "unfavourable" if key == "other" else "vedha"
            why = "why_transit" if key == "other" else "why_vedha"
            readings += cards.computed(
                [f"c.transit.{p['id']}.{kind}"], lang, why,
                planet=i18n.planet(p["id"], lang), house=i18n.num(p["house_moon"], lang),
            )  # fmt: skip
    keys = ["planet", "place", *([] if unknown else ["lagna"]), "moon", "bav", "vedha"]
    ingresses = [
        [i18n.fmt_date(e["date"], lang), i18n.planet(e["planet"], lang), i18n.sign(e["sign"], lang)]
        for e in data["ingresses"]
    ]
    blocks = [
        Table(caption=said["table_caption"][lang], head=[head[k][lang] for k in keys], rows=rows, wide=True),
        Note(text=said["legend_vedha"][lang]),
        *readings,
        Heading(text=said["ingress_caption"][lang], level=3, dense=3),
        Table(
            caption=said["ingress_caption"][lang],
            head=[head[k][lang] for k in ("date", "planet", "enters")],
            rows=ingresses,
            dense=3,
        ),
    ]
    for block in blocks:
        block.dense = block.dense or 1
    return Section(id="transits", title=said["title"][lang], intro=intro(said, lang), blocks=blocks)
