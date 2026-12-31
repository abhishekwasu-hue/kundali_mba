"""Text for the free features (matching, panchang, muhurta, festivals, varshaphal, alerts), from content/free.

The API computes with `engine` and passes results in; nothing here calculates. Every function returns
`{title, sections: [{id, heading, items: [str]}]}`; `panchang_labels` and `dasha_labels` also return `labels`,
a map of group -> engine id -> name. See docs/modules/B_free.md.
"""

from datetime import date
from functools import cache
from pathlib import Path

import yaml

from backend import i18n
from backend.i18n.inflect import fill
from engine.constants import NAKSHATRAS, PLANETS, SIGNS, WEEKDAYS
from engine.daily import TITHIS, YOGAS

CONTENT = Path(__file__).resolve().parents[2] / "content"
TRANSIT_KINDS = ("ingress", "retrograde", "direct", "crossing")
DASHA_KINDS = ("mahadasha", "antardasha")
SATURN_KINDS = ("sade_sati", "ashtama_shani")


@cache
def texts(lang: str) -> dict:
    """The fixed texts and the horoscope pools of one language."""
    out: dict = {}
    for name in ("texts", "horoscope"):
        data = yaml.safe_load((CONTENT / "free" / f"{lang}_{name}.yaml").read_text(encoding="utf-8"))
        out.update(data)
    return out


def section(id_: str, heading: str, items: list[str]) -> dict:
    return {"id": id_, "heading": heading, "items": items}


def document(title: str, sections: list[dict]) -> dict:
    """Empty sections are left out."""
    return {"title": title, "sections": [s for s in sections if s["items"]]}


def _points(value: float, lang: str) -> str:
    return i18n.num(f"{value:g}", lang)


def _group(koota_id: str, value: str, t: dict, lang: str) -> str:
    if koota_id == "bhakoot":
        return i18n.sign(int(value), lang)
    if koota_id == "tara":
        return i18n.nakshatra(NAKSHATRAS.index(value), lang)
    if koota_id == "graha_maitri":
        return i18n.planet(value, lang)
    return t["group"][value]


def matching(ashtakoota, manglik, lang: str) -> dict:
    """`ashtakoota` is engine.matching.Ashtakoota, `manglik` engine.manglik.ManglikMatch. Strengths come first."""
    t = texts(lang)["matching"]
    head = t["head"]
    strong, care = [], []
    for k in ashtakoota.kootas:
        good = k.points > k.maximum / 2  # half the points is something to talk through, not a strength
        words = t["koota"][k.id]
        line = fill(t["koota_line"], lang,
            name=words["name"],
            points=_points(k.points, lang),
            max=_points(k.maximum, lang),
            groom=_group(k.id, k.groom, t, lang),
            bride=_group(k.id, k.bride, t, lang),
            text=words["strong" if good else "care"],
        )
        (strong if good else care).append(line)
    total = fill(t["total"], lang, total=_points(ashtakoota.total, lang), max=_points(ashtakoota.maximum, lang))
    doshas = []
    for dosha in (ashtakoota.nadi, ashtakoota.bhakoot):
        status = "absent" if not dosha.present else "cancelled" if dosha.cancelled_by else "active"
        reason = "; ".join(t["cancel"][r] for r in dosha.cancelled_by)
        doshas.append(fill(t["dosha"][status], lang, name=t["dosha_name"][dosha.id], reason=reason))
    mars = []
    for side, person in (("groom", manglik.groom), ("bride", manglik.bride)):
        reasons = dict.fromkeys(c for r in person.references for c in r.cancelled_by)
        mars.append(
            fill(t["manglik_person"][person.status], lang,
                who=t["person"][side], reason="; ".join(t["cancel"][r] for r in reasons)
            )
        )
    mars.append(t["manglik_pair"][manglik.status])
    return document(
        t["title"],
        [
            section("score", head["score"], [total, t["band"][ashtakoota.band]]),
            section("strengths", head["strengths"], strong),
            section("attention", head["attention"], care),
            section("doshas", head["doshas"], doshas),
            section("manglik", head["manglik"], mars),
            section("closing", head["closing"], list(t["closing"])),
        ],
    )


def _labels(lang: str) -> dict[str, dict[str, str]]:
    t = texts(lang)["panchang"]

    def tithi(index: int, id_: str) -> str:
        number = 30 if id_ == "amavasya" else index % 15 + 1
        name = i18n.name("tithis", number, lang)
        paksha = id_.split("_")[0]
        return f"{t['paksha'][paksha]} {name}" if paksha in t["paksha"] else name

    glossary = i18n.glossary()
    return {
        "tithi": {id_: tithi(i, id_) for i, id_ in enumerate(TITHIS)},
        "nakshatra": {id_: i18n.nakshatra(i, lang) for i, id_ in enumerate(NAKSHATRAS)},
        "yoga": {id_: i18n.name("nitya_yogas", i + 1, lang) for i, id_ in enumerate(YOGAS)},
        "karana": {id_: entry[lang] for id_, entry in glossary["karanas"].items()},
        "vara": {id_: i18n.name("weekdays", id_, lang) for id_ in WEEKDAYS},
        "paksha": dict(t["paksha"]),
        "month": dict(t["month"]),
        "timing": dict(t["timing"]),
        "choghadiya": dict(t["choghadiya"]),
        "quality": dict(t["quality"]),
        "hora": {p: i18n.planet(p, lang) for p in PLANETS[:7]},
        "moon_sign": {str(i): i18n.sign(i, lang) for i in range(len(SIGNS))},
    }


def panchang_labels(lang: str) -> dict:
    t = texts(lang)["panchang"]
    labels = _labels(lang)
    sections = [section(g, t["head"].get(g, t["head"]["timing"]), list(v.values())) for g, v in labels.items()]
    return document(t["title"], sections) | {"labels": labels}


def muhurta(result, lang: str) -> dict:
    """`result` is engine.muhurta.MuhurtaResult."""
    t = texts(lang)["muhurta"]

    def reason(id_: str) -> str:
        base, _, person = id_.rpartition("_")
        if person.isdigit():
            return t["reason"][base] + fill(t["person"], lang, n=i18n.num(person, lang))
        return t["reason"][id_]

    windows, parts = [], []
    for w in result.windows:
        good = [reason(r.id) for r in w.reasons if r.points > 0]
        bad = [reason(r.id) for r in w.reasons if r.points < 0]
        line = fill(t["window"], lang,
            date=i18n.fmt_date(w.date, lang),
            start=i18n.num(w.start.strftime("%H:%M"), lang),
            end=i18n.num(w.end.strftime("%H:%M"), lang),
            reasons=", ".join(good),
        )
        if bad:
            line += " " + fill(t["caution"], lang, reasons=", ".join(bad))
        windows.append(line)
        times = f"{i18n.num(w.start.strftime('%H:%M'), lang)} – {i18n.num(w.end.strftime('%H:%M'), lang)}"
        parts.append({"date": w.date.isoformat(), "time": times, "good": good, "bad": bad})
    summary = [fill(t["found"], lang, count=i18n.num(len(windows), lang)) if windows else t["none"], t["note"]]
    rejected = [
        fill(t["rejected_line"], lang, reason=t["rejected"][id_], count=i18n.num(days, lang))
        for id_, days in sorted(result.rejected_days.items(), key=lambda x: (-x[1], x[0]))
    ]
    return document(
        fill(t["title"], lang, kind=t["kind"][result.kind]),
        [
            section("summary", t["head"]["summary"], summary),
            section("windows", t["head"]["windows"], windows),
            section("rejected", t["head"]["rejected"], rejected),
        ],
    ) | {"windows": parts}  # the same windows in pieces, for a screen that shows them as cards


def festival_name(id_: str, lang: str) -> str:
    return texts(lang)["festivals"]["name"][id_]


def festivals(calendar, lang: str) -> dict:
    """`calendar` is engine.festivals.FestivalCalendar. One section per civil month."""
    t = texts(lang)["festivals"]
    months: dict[int, list[str]] = {}
    for f in calendar.festivals:
        notes = [t["flag"][x] for x in f.flags] + ([t["adhik"]] if f.adhik else [])
        line = f"{i18n.fmt_date(f.date, lang)}: {festival_name(f.id, lang)}"
        months.setdefault(f.date.month, []).append(line + (f" ({', '.join(notes)})" if notes else ""))
    year = i18n.num(calendar.year, lang)
    sections = [
        section(f"month_{m}", f"{i18n.name('months', m, lang)} {year}", items) for m, items in sorted(months.items())
    ]
    return document(fill(t["title"], lang, year=year), sections)


def varshaphal(result, lang: str) -> dict:
    """`result` is engine.varshaphal.Varshaphal."""
    t = texts(lang)["varshaphal"]
    head = t["head"]
    muntha = fill(t["muntha_line"], lang,
        sign=i18n.sign(result.muntha_sign, lang), house=i18n.house(result.muntha_house, lang)
    )
    mudda = [
        fill(t["mudda_line"], lang,
            planet=i18n.planet(p.lord, lang),
            start=i18n.fmt_date(p.start, lang),
            end=i18n.fmt_date(p.end, lang),
            text=t["planet"][p.lord],
        )
        for p in result.mudda
    ]
    return document(
        fill(t["title"], lang, year=i18n.num(result.year, lang)),
        [
            section("overview", head["overview"], [t["muntha"][result.muntha_house]]),
            section("muntha", head["muntha"], [muntha]),
            section(
                "year_lord",
                head["lord"],
                [fill(t["lord_line"], lang, planet=i18n.planet(result.year_lord, lang)), t["planet"][result.year_lord]],
            ),
            section("mudda", head["mudda"], mudda),
            section("note", head["note"], [t["time_unknown"]] if result.time_dependent else []),
        ],
    )


def _date(value):
    """Events from the API carry ISO text; engine events carry a date."""
    return date.fromisoformat(value) if isinstance(value, str) else value


def alerts(events, lang: str) -> dict:
    """`events` are dicts or objects with `kind`, `date` and, by kind, `planet` and `sign`.

    Kinds: those of engine.models.TransitEvent (so `Transits.events` can be passed as it is), "mahadasha" and
    "antardasha" (`planet` is the new lord), "sade_sati" and "ashtama_shani" (the start of a phase).
    """
    t = texts(lang)["alerts"]
    groups: dict[str, list[str]] = {"transit": [], "dasha": [], "saturn": []}

    def get(event, name):
        return event.get(name) if isinstance(event, dict) else getattr(event, name, None)

    for event in sorted(events, key=lambda e: _date(get(e, "date"))):
        kind, planet, sign = get(event, "kind"), get(event, "planet"), get(event, "sign")
        group = "transit" if kind in TRANSIT_KINDS else "dasha" if kind in DASHA_KINDS else "saturn"
        groups[group].append(
            fill(t[kind], lang,
                date=i18n.fmt_date(_date(get(event, "date")), lang),
                planet="" if planet is None else i18n.planet(planet, lang),
                sign="" if sign is None else i18n.sign(sign, lang),
            )
        )
    sections = [section(g, t["head"][g], items) for g, items in groups.items()]
    if not any(groups.values()):
        sections = [section("none", t["title"], [t["none"]])]
    return document(t["title"], sections)


def dasha_labels(lang: str) -> dict:
    """Names for the dasha explorer: Yogini periods with a line each, and the signs of Char dasha."""
    t = texts(lang)["dasha"]
    labels = {
        "yogini": dict(t["yogini"]),
        "char": {id_: i18n.sign(i, lang) for i, id_ in enumerate(SIGNS)},
        "vimshottari": {p: i18n.planet(p, lang) for p in PLANETS},
    }
    return document(t["title"], [section(g, t["title"], list(v.values())) for g, v in labels.items()]) | {
        "labels": labels
    }
