"""The chart section of a report as plain data. Names are ids (the app has the glossary); free lines are text."""

from datetime import date, timedelta

from backend import i18n
from backend.findings import Report
from backend.narrator.composer import phrases
from engine.constants import PLANETS, SEVEN, SIGNS
from engine.models import Chart, Transits

# engine dignity value -> glossary term
_DIGNITY = {"own": "own_sign", "friend": "friend_sign", "enemy": "enemy_sign", "neutral": "neutral_sign"}


def _chart_data(chart: Chart, lagna_sign: int | None, signs: dict[str, int]) -> dict:
    cells: list[list[dict]] = [[] for _ in range(12)]
    for name in PLANETS:
        p = chart.planets[name]
        cells[signs[name]].append(
            {"id": name, "retrograde": p.retrograde and name not in ("rahu", "ketu"), "combust": p.combust,
             "exalted": p.dignity == "exalted"}  # fmt: skip
        )
    return {"lagna_sign": lagna_sign, "planets_by_sign": cells}


def build_part1(chart: Chart, transits: Transits, report: Report, lang: str) -> dict:
    today = report.as_of
    house_lines = phrases()["house"]
    horizon = today + timedelta(days=int(10 * 365.25))
    # without a birth time the dasha can be off by years: no current dasha and no dated table
    unknown = chart.time_dependent
    timeline = [] if unknown else chart.timeline
    dashas = [
        {"lords": [m.lord, a.lord], "start": str(a.start), "end": str(min(a.end, horizon)),
         "current": a.start <= today < a.end}
        for m in timeline for a in m.children if a.end > today and a.start < horizon
    ]  # fmt: skip
    year_end = today + timedelta(days=365)
    pratyantar = [
        {"lords": [m.lord, a.lord, p.lord], "start": str(p.start), "end": str(p.end),
         "current": p.start <= today < p.end}
        for m in timeline for a in m.children for p in a.children if p.end > today and p.start < year_end
    ]  # fmt: skip
    status = next((e for e in transits.saturn_episodes if any(s.current for s in e.stays)), None)
    # no birth time: no lagna and no lagna chart is given out, the Moon chart leads
    base = chart.moon_sign if unknown else chart.lagna.sign
    signs = {p: chart.planets[p].sign for p in PLANETS}
    charts = {"moon": _chart_data(chart, chart.moon_sign, signs)}
    if not unknown:
        charts = {
            "d1": _chart_data(chart, chart.lagna.sign, signs),
            **charts,
            "d9": _chart_data(chart, chart.vargas["D9"]["lagna"], chart.vargas["D9"]),
            "d10": _chart_data(chart, chart.vargas["D10"]["lagna"], chart.vargas["D10"]),
        }
    return {
        "header": {
            "lagna_sign": None if unknown else chart.lagna.sign,
            "lagna_degree": None if unknown else round(chart.lagna.degree, 2),
            "moon_sign": chart.moon_sign, "nakshatra": chart.planets["moon"].nakshatra,
            "pada": chart.planets["moon"].pada,
            "dasha": [] if unknown else [d.lord for d in chart.running_dasha(today)][:2],
            "generated": str(today), "near_border": chart.lagna.near_border, "time_unknown": unknown,
            "time_sensitive": chart.time_sensitive,
        },  # fmt: skip
        "charts": charts,
        "planets": [
            {
                "id": p.id, "sign": p.sign, "degree": round(p.degree, 2), "nakshatra": p.nakshatra, "pada": p.pada,
                "house": p.house, "lord_of": p.lord_of, "dignity": _DIGNITY.get(p.dignity, p.dignity),
                "retrograde": p.retrograde,
                "combust": p.combust,
                # Shadbala changes with the hour: no verdict without a birth time
                "strong": None if unknown or p.id not in SEVEN else chart.shadbala[p.id].ratio >= 1,
            }  # fmt: skip
            for p in chart.planets.values()
        ],
        "sav": {"by_house": chart.sav, "total": sum(chart.sav), "lagna_sign": base},
        "shadbala": [] if unknown else [{"id": p, "ratio": round(chart.shadbala[p].ratio, 2)} for p in SEVEN],
        "house_scores": [
            {"house": n, "sav": chart.sav_by_sign[_sign_of(chart, n)], "score": score,
             "line": house_lines[_house_band(chart.sav_by_sign[_sign_of(chart, n)])][lang]}
            for n, score in enumerate(report.house_scores, 1)
        ],  # fmt: skip
        "yogas": _yoga_rows(chart, lang),
        "dashas": dashas,
        "pratyantar": pratyantar,
        "transits": [
            {"id": t.id, "sign": t.sign, "degree": round(t.degree, 2), "nakshatra": t.nakshatra, "pada": t.pada,
             "retrograde": t.retrograde, "house_from_lagna": t.house_from_lagna,
             "house_from_moon": t.house_from_moon, "bindus": t.bav_bindus,
             "hits": [{"point": h.point, "kind": h.kind} for h in t.hits]}
            for t in transits.planets
        ],  # fmt: skip
        "focus": [] if report.transit is None else [
            {"id": s.planet, "score": s.score, "reasons": [
                {"code": r.code, "points": r.points,
                 "targets": r.detail.split(",") if r.code == "natal_hit" else []}
                for r in s.reasons
            ]}
            for planet in report.transit.focus for s in report.transit.scores if s.planet == planet
        ],  # fmt: skip
        "saturn_status": None if status is None else
            {"kind": status.kind, "start": str(status.start), "end": str(status.end)},  # fmt: skip
    }


def _house_band(sav: int) -> str:
    """The same limits as the legend of the Sarvashtakavarga chart: 30 or more, 25 to 29, below 25."""
    return "strength" if sav >= 30 else "middle" if sav >= 25 else "attention"


def _yoga_rows(chart: Chart, lang: str) -> list[dict]:
    """One entry per yoga: a yoga formed by several pairs of planets is told once, naming all of them."""
    rows: dict[str, dict] = {}
    for y in chart.yogas:
        if y.status != "present":
            continue
        key = "dainya" if y.detail == "dainya" else y.id
        row = rows.setdefault(key, {"id": y.id, "planets": [], "source": _source(y.source, lang),
                                    "line": phrases()["yoga"][key][lang]})  # fmt: skip
        row["planets"] += [p for p in y.planets if p not in row["planets"]]
    return list(rows.values())


def _source(source: str, lang: str) -> str:
    """A classical reference ("BPHS ch. 36 v. 3-4") with the book and the words in the reader's language."""
    if lang == "en":
        return source
    for word, key in (("BPHS", "book_bphs"), ("Saravali", "book_saravali"), ("Phaladeepika", "book_phaladeepika"),
                      ("ch.", "book_chapter"), ("v.", "book_verse"), (" and ", "book_and")):  # fmt: skip
        source = source.replace(word, f" {i18n.t(key, lang)} " if word == " and " else i18n.t(key, lang))
    return i18n.num(" ".join(source.split()), lang)


def _sign_of(chart: Chart, n: int) -> int:
    base = chart.moon_sign if chart.analysis_reference == "moon" else chart.lagna.sign
    return (base + n - 1) % 12


def panchang_card(full: dict, lang: str, day: date) -> dict:
    """The day's panchang as on the full page: the civil date's weekday and what runs at its sunrise."""
    tithi = full["tithi"][0]["number"]
    return {
        "date": i18n.fmt_date(day, lang),
        "vara": i18n.name("weekdays", full["vara"], lang),
        "paksha": i18n.name("terms", f"{'shukla' if tithi <= 15 else 'krishna'}_paksha", lang),
        "tithi": i18n.name("tithis", 30 if tithi == 30 else (tithi - 1) % 15 + 1, lang),
        "nakshatra": i18n.name("nakshatras", full["nakshatra"][0]["id"], lang),
        "yoga": i18n.name("nitya_yogas", full["yoga"][0]["number"], lang),
        "karana": i18n.name("karanas", full["karana"][0]["id"], lang),
        "moon_sign": i18n.name("signs", SIGNS[full["moon_sign"]], lang),
        "sunrise": i18n.num(full["sunrise"][11:16], lang),
        "sunset": i18n.num(full["sunset"][11:16], lang),
    }
