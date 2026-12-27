"""Section "strength": shadbala (BPHS ch. 27), bhava bala, Ishta/Kashta (ch. 28) and avasthas (ch. 45)."""

from backend import i18n
from backend.app.part1 import _source
from engine.constants import SEVEN
from engine.depth import rules as library
from engine.detailed.avastha import avasthas
from engine.detailed.bhavabala import bhava_bala
from engine.ephemeris import get_ephemeris
from engine.shadbala import KALA, STHANA, ishta_kashta

from ..contract import Bar, Bars, Heading, Note, Rule, Section, Table
from .relations import rule, words

_PARTS = (*STHANA, "sthana", "dig", *KALA, "kala", "cheshta", "naisargika", "drik")
_BHAVA = ("lord_bala", "bdig", "drishti", "occupant", "rising")


def _names(planets: list[str], lang: str) -> str:
    return ", ".join(i18n.planet(p, lang) for p in planets)


def _shadbala(chart, w, lang: str) -> list:
    sb = chart.shadbala
    f = lambda v, n=1: i18n.num(f"{v:.{n}f}", lang)  # noqa: E731
    order = sorted(SEVEN, key=lambda p: -sb[p].ratio)
    rows = [[w(k), *(f(getattr(sb[p], k) if k in ("sthana", "kala") else sb[p].parts[k]) for p in SEVEN)]
            for k in _PARTS]  # fmt: skip
    rows.append([w("total"), *(f(sb[p].total) for p in SEVEN)])
    rows.append([w("rupas"), *(f(sb[p].rupas, 2) for p in SEVEN)])
    rows.append([w("required"), *(f(sb[p].required) for p in SEVEN)])
    rows.append([w("ratio"), *({"v": f(sb[p].ratio, 2), "tone": _tone(sb[p].ratio)} for p in SEVEN)])
    rows.append([w("rank"), *(i18n.num(order.index(p) + 1, lang) for p in SEVEN)])
    out = [
        Heading(text=w("shadbala")),
        Table(caption=w("shadbala"), head=[w("component"), *(i18n.planet(p, lang) for p in SEVEN)], rows=rows,
              wide=True),
        Bars(title=w("bars"), rows=[
            Bar(label=i18n.planet(p, lang), value=round(sb[p].ratio, 2), ref=1.0, tone=_tone(sb[p].ratio),
                max=round(max(2.0, sb[order[0]].ratio), 2)) for p in SEVEN
        ]),
    ]  # fmt: skip
    for rule_id, found in (("sb.met", [p for p in SEVEN if sb[p].ratio >= 1]),
                           ("sb.below", [p for p in SEVEN if sb[p].ratio < 1])):  # fmt: skip
        if found:
            out.append(rule("strength", rule_id, lang, planets=_names(found, lang)))
    return out


def _tone(ratio: float) -> str:
    return "good" if ratio >= 1 else "mid" if ratio >= 0.85 else "low"


def _bhava(chart, w, lang: str) -> list:
    rows = bhava_bala(chart)
    f = lambda v: i18n.num(f"{v:.1f}", lang)  # noqa: E731
    tone = lambda r: "good" if r["rank"] <= 4 else "mid" if r["rank"] <= 8 else "low"  # noqa: E731
    head = [w("house"), w("sign"), w("lord"), *(w(k) for k in _BHAVA), w("total"), w("rupas"), w("rank")]
    body = [
        [i18n.num(r["house"], lang), i18n.sign(r["sign"], lang), i18n.planet(r["lord"], lang),
         *(f(r["dig" if k == "bdig" else k]) for k in _BHAVA), {"v": f(r["total"]), "tone": tone(r)},
         f(r["rupas"]), i18n.num(r["rank"], lang)]
        for r in rows
    ]  # fmt: skip
    top = max(rows, key=lambda r: r["total"])
    low = min(rows, key=lambda r: r["total"])
    out = [
        Heading(text=w("bhava")),
        Table(caption=w("bhava"), head=head, rows=body, wide=True),
        Bars(title=w("bhava"), rows=[
            Bar(label=i18n.num(r["house"], lang), value=round(max(r["total"], 0), 1), max=round(top["total"], 1),
                tone=tone(r)) for r in rows
        ]),
        Note(text=w("bhava_note")),
    ]  # fmt: skip
    for rule_id, r in (("bb.top", top), ("bb.low", low)):
        out.append(rule("strength", rule_id, lang, house=i18n.house(r["house"], lang), n=i18n.num(r["house"], lang)))
    return out


def _ishta(chart, w, lang: str) -> list:
    ayanamsa = get_ephemeris().ayanamsa(chart.time.jd_ut, chart.settings.ayanamsa)
    longitudes = {p: chart.planets[p].longitude for p in SEVEN}
    found = {p: ishta_kashta(p, chart.shadbala[p].parts, longitudes, ayanamsa) for p in SEVEN}
    f = lambda v: i18n.num(f"{v:.1f}", lang)  # noqa: E731
    body = [[i18n.planet(p, lang), f(found[p][0]), f(found[p][1])] for p in SEVEN]
    head = [i18n.name("terms", "planet", lang), w("ishta"), w("kashta")]
    out = [Heading(text=w("ishta_t")), Table(caption=w("ishta_t"), head=head, rows=body)]
    for rule_id, planets in (("ik.ishta", [p for p in SEVEN if found[p][0] >= found[p][1]]),
                             ("ik.kashta", [p for p in SEVEN if found[p][0] < found[p][1]])):  # fmt: skip
        if planets:
            out.append(rule("strength", rule_id, lang, planets=_names(planets, lang)))
    return out


def _avasthas(chart, w, lang: str) -> list:
    found = avasthas(chart)
    body = [[i18n.planet(p, lang), i18n.name("baladi", found[p]["baladi"], lang), w(found[p]["jagradadi"])]
            for p in SEVEN]  # fmt: skip
    out = [Heading(text=w("avastha_t")),
           Table(caption=w("avastha_t"), head=[i18n.name("terms", "planet", lang), w("baladi"), w("jagradadi")],
                 rows=body)]  # fmt: skip
    # the Baladi readings are the ones of the rule library (content/rules_classical/avastha.yaml)
    for record in library.load("avastha"):
        planets = [p for p in SEVEN if found[p]["baladi"] == record["when"].get("avastha")]
        if planets:
            source = record["source"]
            chapter = str(source["chapter"]).split()[0]
            out.append(Rule(
                id=record["id"], rule_ids=[record["id"]], polarity=record["polarity"],
                text=f"{_names(planets, lang)}: {record['text'][lang]}",
                source=_source(f"{source['work']} ch. {chapter} v. {source['verses']}", lang),
            ))  # fmt: skip
    for state in ("jagrat", "swapna", "sushupti"):
        planets = [p for p in SEVEN if found[p]["jagradadi"] == state]
        if planets:
            out.append(rule("strength", f"jg.{state}", lang, planets=_names(planets, lang)))
    return out


def build(ctx) -> Section:
    lang, chart = ctx.lang, ctx.chart
    w = words("strength", lang)
    if chart.time_dependent:
        blocks = [Note(text=w("no_time")), *_avasthas(chart, w, lang)]
    else:
        blocks = [*_shadbala(chart, w, lang), *_bhava(chart, w, lang), *_ishta(chart, w, lang),
                  *_avasthas(chart, w, lang)]  # fmt: skip
    for block in blocks:
        block.dense = block.dense or 1
    return Section(id="strength", title=w("title"), intro=[w("intro1"), w("intro2")], blocks=blocks)
