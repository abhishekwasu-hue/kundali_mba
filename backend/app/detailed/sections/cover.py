"""Section 1: name and birth details. The contents list is drawn by the template from the section titles.

The helpers at the top are shared by the other sections of this family (basic, charts, vargas, jaimini, glossary).
"""

from functools import cache
from pathlib import Path

import yaml

from backend import i18n
from backend.i18n.inflect import fill

from ..contract import KV, Section

PHRASES = Path(__file__).resolve().parents[1] / "phrases"


@cache
def phrases(section: str) -> dict:
    return yaml.safe_load((PHRASES / f"{section}.yaml").read_text(encoding="utf-8"))


def say(section: str, lang: str, *path, **values) -> str:
    node = phrases(section)
    for key in path:
        node = node[key]
    text = node[lang]
    return fill(text, lang, **values) if values else text


def intro(section: str, lang: str) -> list[str]:
    return [x[lang] for x in phrases(section)["intro"]]


def degrees(value: float, lang: str) -> str:
    total = int(value * 60)  # truncated, so 29.999 never prints as 30
    return i18n.num(f"{total // 60:02d}°{total % 60:02d}′", lang)


def ayanamsa_text(ctx) -> str:
    chart = ctx.chart
    name = say("cover", ctx.lang, "ayanamsas", chart.settings.ayanamsa)
    return f"{name} {degrees(chart.ayanamsa_degrees, ctx.lang)}"


def build(ctx) -> Section:
    lang, chart, birth = ctx.lang, ctx.chart, ctx.birth
    t = lambda *p, **v: say("cover", lang, *p, **v)  # noqa: E731
    time = i18n.num(birth.birth_time.strftime("%H:%M"), lang)
    if birth.time_accuracy == "unknown":
        time = t("time_unknown")
    elif birth.time_accuracy != "exact":
        time = t("time_approx", time=time)
    minutes = int(round(chart.time.utc_offset_minutes))
    offset = f"{'-' if minutes < 0 else '+'}{abs(minutes) // 60:02d}:{abs(minutes) % 60:02d}"
    rows = [
        (t("name"), ctx.name),
        (t("date"), i18n.fmt_date(birth.birth_date, lang)),
        (t("time"), time),
        (t("place"), birth.place_name or "-"),
        (t("coordinates"), i18n.num(f"{birth.latitude:.4f}, {birth.longitude:.4f}", lang)),
        (t("offset"), i18n.num(offset, lang)),
        (t("ayanamsa"), ayanamsa_text(ctx)),
        (t("as_of"), i18n.fmt_date(ctx.as_of, lang)),
    ]
    return Section(id="cover", title=t("title"), intro=intro("cover", lang), blocks=[KV(rows=rows)])
