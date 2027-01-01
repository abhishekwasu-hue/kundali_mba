"""KP, a separate system, after the remedies (change order 14, D1.17). ctx.settings may carry:
"kp_ayanamsa", the configured ayanamsa ("kp" by default); "report_time" (ISO 8601; without a zone it is local to the
place) and "report_place" ({latitude, longitude, utc_offset_minutes}) for the ruling planets, whose defaults are local
noon of `as_of` at the birth place."""

from datetime import datetime, time, timedelta, timezone

from backend import i18n
from engine.constants import PLANETS
from engine.detailed.kp import AYANAMSA, kp

from ..contract import KV, Heading, Note, Section, Table
from .cover import say as cover_say
from .saturn import intro, phrases, rule


def report_moment(ctx) -> tuple[datetime, dict]:
    birth = ctx.chart.birth
    place = ctx.settings.get("report_place") or {
        "latitude": birth.latitude,
        "longitude": birth.longitude,
        "utc_offset_minutes": ctx.chart.time.utc_offset_minutes,
    }
    at = ctx.settings.get("report_time") or datetime.combine(ctx.as_of, time(12))
    if isinstance(at, str):
        at = datetime.fromisoformat(at)
    if at.tzinfo is None:
        at = at.replace(tzinfo=timezone(timedelta(minutes=place["utc_offset_minutes"])))
    return at, place


def _degrees(longitude: float, lang: str) -> str:
    sign, rest = int(longitude // 30), longitude % 30
    minutes = int(rest * 60)
    return f"{i18n.sign(sign, lang)} {i18n.num(f'{minutes // 60}°{minutes % 60:02d}′', lang)}"


def _lords(row: dict, lang: str) -> list[str]:
    return [i18n.planet(row[k], lang) for k in ("sign_lord", "star_lord", "sub_lord")]


def build(ctx) -> Section:
    said, lang = phrases("kp"), ctx.lang
    at, place = report_moment(ctx)
    setting = ctx.settings.get("kp_ayanamsa") or AYANAMSA
    data = ctx.cache.get("kp") or ctx.cache.setdefault("kp", kp(ctx.chart, at, place, setting))
    head, kv = said["head"], said["kv"]
    value = data["ayanamsa_degrees"]
    seconds = round(value * 3600)
    shown = f"{seconds // 3600}°{seconds % 3600 // 60:02d}′{seconds % 60:02d}″"
    name = cover_say("cover", lang, "ayanamsas", data["ayanamsa"])
    blocks = [KV(rows=[(kv["ayanamsa"][lang], f"{name} {i18n.num(shown, lang)}")])]
    lord_head = [head[k][lang] for k in ("sign_lord", "star_lord", "sub_lord", "number")]
    if data["cusps"] is None:
        blocks.append(Note(text=said["unknown_note"][lang]))
    else:
        blocks.append(
            Table(
                caption=said["cusp_caption"][lang],
                head=[head["house"][lang], head["place"][lang], *lord_head],
                rows=[
                    [
                        i18n.num(c["house"], lang),
                        _degrees(c["longitude"], lang),
                        *_lords(c, lang),
                        i18n.num(c["number"], lang),
                    ]
                    for c in data["cusps"]
                ],
                wide=True,
            )
        )
        blocks.append(rule(said["rules"]["sub_lord"], lang))
    house_head = [] if data["cusps"] is None else [head["house"][lang]]
    blocks.append(
        Table(
            caption=said["planet_caption"][lang],
            head=[head["planet"][lang], head["place"][lang], *house_head, *lord_head],
            rows=[
                [
                    i18n.planet(p, lang),
                    _degrees(d["longitude"], lang),
                    *([i18n.num(d["house"], lang)] if "house" in d else []),
                    *_lords(d, lang),
                    i18n.num(d["number"], lang),
                ]
                for p, d in data["planets"].items()
            ],
            wide=True,
        )
    )
    sig = data["significators"]
    if sig:
        levels = [head[f"l{k}"][lang] for k in (1, 2, 3, 4)]

        def houses(found: list[int]) -> str:
            return ", ".join(i18n.num(h, lang) for h in found) or "-"

        def planets(found: list[str]) -> str:
            return ", ".join(i18n.planet(p, lang) for p in found) or "-"

        blocks += [
            Table(
                caption=said["planet_sig_caption"][lang],
                head=[head["planet"][lang], *levels],
                rows=[[i18n.planet(p, lang), *[houses(sig["planets"][p][k]) for k in (1, 2, 3, 4)]] for p in PLANETS],
                wide=True,
            ),
            Table(
                caption=said["house_sig_caption"][lang],
                head=[head["house"][lang], *levels],
                rows=[
                    [i18n.num(h, lang), *[planets(sig["houses"][h][k]) for k in (1, 2, 3, 4)]] for h in range(1, 13)
                ],
                wide=True,
            ),
            Note(text=said["levels_note"][lang]),
            rule(said["rules"]["levels"], lang),
            KV(rows=[(i18n.planet(p, lang), planets(data["node_agents"][p])) for p in ("rahu", "ketu")]),
            rule(said["rules"]["nodes"], lang),
        ]
    ruling = data["ruling"]
    local = ruling["at"].astimezone(timezone(timedelta(minutes=ruling["offset_minutes"])))
    when = f"{i18n.fmt_date(local.date(), lang)} {i18n.num(local.strftime('%H:%M'), lang)}"
    keys = ("day_lord", "moon_sign_lord", "moon_star_lord", "lagna_sign_lord", "lagna_star_lord")
    blocks += [
        Heading(text=said["ruling_heading"][lang], level=3),
        KV(rows=[(kv["at"][lang], when), *[(kv[k][lang], i18n.planet(ruling[k], lang)) for k in keys]]),
        rule(said["rules"]["ruling"], lang),
    ]
    for block in blocks:
        block.dense = block.dense or 1
    return Section(id="kp", title=said["title"][lang], intro=intro(said, lang), system="kp", blocks=blocks)
