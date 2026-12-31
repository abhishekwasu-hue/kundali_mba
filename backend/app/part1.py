"""The chart section of a report as plain data. Names are ids (the app has the glossary); free lines are text."""

from datetime import date, timedelta

from backend import audience, i18n
from backend.findings import Report
from backend.findings.scoring import lord_of
from backend.i18n.inflect import fill
from backend.narrator import career_section, depth_section, guidance, karma_cards, partb_section, sensitive
from backend.narrator.composer import fingerprint, matter_windows, phrases
from backend.narrator.schema import Person
from backend.narrator.trace import Trace
from backend.narrator.transit_section import phrases as transit_phrases
from backend.narrator.transit_section import plain_why
from backend.narrator.wording import because, variant
from engine.audience import reader_of
from engine.constants import PLANETS, SEVEN, SIGNS
from engine.models import Chart, Transits


def _chart_data(chart: Chart, lagna_sign: int | None, signs: dict[str, int]) -> dict:
    cells: list[list[dict]] = [[] for _ in range(12)]
    for name in PLANETS:
        p = chart.planets[name]
        cells[signs[name]].append(
            {"id": name, "retrograde": p.retrograde and name not in ("rahu", "ketu"), "combust": p.combust,
             "exalted": p.dignity == "exalted"}  # fmt: skip
        )
    return {"lagna_sign": lagna_sign, "planets_by_sign": cells}


def build_part1(
    chart: Chart, transits: Transits, report: Report, lang: str, vastu: bool = False, person: Person | None = None,
    trace: Trace | None = None,
) -> dict:  # fmt: skip
    """`vastu`: whether the Vastu module is switched on (B10). `person`: whose questions choose the houses read in
    detail. `trace` collects the chart conditions behind every interpretive line (change order 11, S10)."""
    trace = Trace() if trace is None else trace
    questions = [q for q in person.questions if not sensitive.kind_of(q.text)] if person else []
    today = report.as_of
    horizon = today + timedelta(days=int(10 * 365.25))
    # without a birth time the dasha can be off by years: no current dasha and no dated table
    unknown = chart.time_dependent
    timeline = [] if unknown else chart.timeline
    dashas = [
        {"lords": [m.lord, a.lord], "start": str(a.start), "end": str(a.end),
         "current": a.start <= today < a.end, "continues": a.end > horizon}
        for m in timeline for a in m.children if a.end > today and a.start < horizon
    ]  # fmt: skip
    year_end = today + timedelta(days=365)
    pratyantar = [
        {"lords": [m.lord, a.lord, p.lord], "start": str(p.start), "end": str(p.end),
         "current": p.start <= today < p.end, "continues": p.end > year_end}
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
    yogas = _yoga_rows(chart, lang)
    seed = fingerprint(chart)
    partb = partb_section.build(chart, report, lang, yogas, lambda source: _source(source, lang), vastu, trace, person)
    # whom the report is for: what does not suit them is left out below, once for all blocks and cards
    fit = audience.Filter(reader_of(chart.birth.birth_date, today, person.life if person else None,
                                    person.activity if person else "other"), lang)  # fmt: skip
    _lead_yogas(chart, yogas, lang, trace, seed, fit)
    windows = matter_windows(chart, report, lang, questions, person)
    partb["blocks"] += depth_section.build(chart, today, lang, trace, questions, windows, report.tones, seed)
    reader = career_section.Reader(chart, today, lang, seed, person.experience_years if person else 0,
                                   report.tones)  # fmt: skip
    partb["blocks"] += reader.blocks(trace)
    verdicts = depth_section.house_verdicts(chart, today)
    house_scores = []
    for n, score in enumerate(report.house_scores, 1):
        owner = lord_of(chart, n)
        reason = _house_lead(chart, owner, lang)
        band = _house_band(chart.sav_by_sign[_sign_of(chart, n)])
        if band == "strength" and verdicts[n] == "mild":  # many bindus, a weak lord: say what "good" rests on
            reason = fill(depth_section.phrases()["line"]["by_bindus"][lang], lang, lead=reason)
        line = variant(f"house_{band}", seed, lang, n, theme=transit_phrases()["houses"][n][lang])
        line = because(line[:1].upper() + line[1:], reason, lang)
        trace.add(line, [f"c.house.{n}.lord.{owner}", f"c.house.{n}.sav.{chart.sav_by_sign[_sign_of(chart, n)]}"])
        house_scores.append({"house": n, "sav": chart.sav_by_sign[_sign_of(chart, n)], "score": score, "line": line})
    deck = karma_cards.Deck(chart, today, lang, person.track if person else None)
    for row in house_scores:
        n = row["house"]
        weak = band_of_row(row) == "attention" or verdicts[n] == "mild"
        row["cards"] = karma_cards.unique([c for c in [deck.house(n) if weak else None] if c]
                                          + deck.lines([row["line"]], trace))  # fmt: skip
    for row in yogas:
        adverse = row.pop("adverse", "")
        row["cards"] = karma_cards.unique([c for c in [deck.yoga(adverse) if adverse else None] if c]
                                          + deck.lines([row["line"]], trace))  # fmt: skip
    _karma_blocks(partb["blocks"], deck, trace, reader)
    planet_cards = [c for p in PLANETS for c in deck.planet_cards(p)]
    saturn_cards = [] if status is None else [c for c in [deck.saturn(status.kind, status.start, status.end)] if c]
    said = " ".join(x for b in partb["blocks"] for g in b["groups"] for x in g["lines"])
    fit.given = [a for a in fit.pool if a.rstrip(".।") in said]  # the summary block has given these
    whole = _full_cards([partb["blocks"], planet_cards, house_scores, yogas, saturn_cards])
    partb["blocks"] = [b for b in map(fit.block, partb["blocks"]) if b]
    for row in [*house_scores, *yogas]:
        # a quiet line only names the yoga ("Dhana yoga"), so it stays
        row["line"] = fit.terms(row["line"]) if row.pop("quiet", False) else fit.text(row["line"], reading=True)
        row["cards"] = [fit.card(c) for c in row["cards"]]
    planet_cards, saturn_cards = ([fit.card(c) for c in cards] for cards in (planet_cards, saturn_cards))
    _restore(whole, [partb["blocks"], planet_cards, house_scores, yogas, saturn_cards], fit)
    for before, after in fit.changed:
        trace.follow(before, after)
    _compact(partb["blocks"], planet_cards, house_scores, yogas, saturn_cards, lang)
    return {
        "planet_cards": planet_cards,
        "planet_note": "" if unknown else karma_cards.note("planets", lang),
        "saturn_cards": saturn_cards,
        "partb": partb,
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
                "house": p.house, "lord_of": p.lord_of, "dignity": i18n.DIGNITY_TERMS.get(p.dignity, p.dignity),
                "retrograde": p.retrograde,
                "combust": p.combust,
                # Shadbala changes with the hour: no verdict without a birth time
                "strong": None if unknown or p.id not in SEVEN else chart.shadbala[p.id].ratio >= 1,
            }  # fmt: skip
            for p in chart.planets.values()
        ],
        "sav": {"by_house": chart.sav, "total": sum(chart.sav), "lagna_sign": base},
        "shadbala": [] if unknown else [{"id": p, "ratio": round(chart.shadbala[p].ratio, 2)} for p in SEVEN],
        "house_scores": house_scores,
        "yogas": yogas,
        "dashas": dashas,
        "pratyantar": pratyantar,
        "transits": [
            {"id": t.id, "sign": t.sign, "degree": round(t.degree, 2), "nakshatra": t.nakshatra, "pada": t.pada,
             "retrograde": t.retrograde, "house_from_lagna": t.house_from_lagna,
             "house_from_moon": t.house_from_moon, "bindus": t.bav_bindus,
             "hits": [{"point": h.point, "kind": h.kind} for h in t.hits]}
            for t in transits.planets
        ],  # fmt: skip
        # why each focus planet matters, in plain words; the scores behind it are for the astrologer only (A5)
        "focus": [] if report.transit is None else [
            {"id": s.planet,
             "why": fit.text(" ".join(plain_why(s.reasons, _now(transits, s.planet), lang)), reading=True)}
            for planet in report.transit.focus for s in report.transit.scores if s.planet == planet
        ],  # fmt: skip
        "saturn_status": None if status is None else
            {"kind": status.kind, "start": str(status.start), "end": str(status.end)},  # fmt: skip
    }


def band_of_row(row: dict) -> str:
    return _house_band(row["sav"])


# blocks that are reference text, or the summary page: no cards
NO_CARDS = ("nature", "summary", "panchang", "houses", "glossary", "remedies", "vastu")
TABLE_NOTES = {"houses12": "verdict", "strength": "verdict", "antardasha": "tone", "pratyantar": "tone",
               "career_weighing": "career", "career_compare": "career", "career_timing": "career_tone",
               "career_advice": "career_tone"}  # fmt: skip


TEMPERED_TABLES = ("antardasha", "pratyantar", "career_timing", "career_advice")


def _karma_blocks(blocks: list[dict], deck, trace: Trace, reader) -> None:
    """Change order 15: the cards beneath every weakening factor of the blocks, the tempering and experience notes,
    a sentence under each table of verdicts, and the chapter on the person's nature after the summary."""
    for block in blocks:
        if block["id"] not in NO_CARDS:
            block["cards"] = deck.lines(block["lines"], trace)
            if block["id"] == "doshas":
                for group in block["groups"]:
                    key = group.pop("dosha", "")
                    group["cards"] = [c for c in [deck.dosha(key) if key else None] if c]
            else:
                for group in block["groups"]:
                    group["cards"] = deck.lines(group["lines"], trace)
        for group in block["groups"]:
            group.pop("dosha", None)
            if (start := group.pop("start", None)) is not None:
                adverse = group.pop("verdict") == "care"
                group["notes"] = (deck.temper_notes() if adverse else []) + deck.experience_note(start)
        past = [set(table.pop("past", ())) for table in block["tables"]]
        if deck.tempered["label"] and block["id"] in TEMPERED_TABLES:
            words, label = karma_cards.care_words(deck.lang), i18n.t("karmaConsolidate", deck.lang)
            changed = [karma_cards.relabel(t, words, label, p) for t, p in zip(block["tables"], past, strict=True)]
            if any(changed) and not block.get("notes"):
                block["notes"] = deck.temper_notes()
        if key := TABLE_NOTES.get(block["id"]):
            for table in block["tables"]:
                table["note"] = karma_cards.note(key, deck.lang)
        if block["id"] == "career_timing":
            periods = reader.r["dasha"]
            care = next((p for p in periods if p["verdict"] == "care"), None)
            good = next((p for p in periods if p["verdict"] == "favourable" and p["start"] > deck.today), None)
            block["notes"] = (block.get("notes") or (deck.temper_notes() if care else [])) + (
                deck.experience_note(good["start"]) if good else [])  # fmt: skip
    printed = [x for b in blocks for x in [*b["lines"], *(y for g in b["groups"] for y in g["lines"])]]
    if chapter := karma_cards.nature_block(deck, trace, printed):
        after = next((i + 1 for i, b in enumerate(blocks) if b["id"] == "summary"), 0)
        blocks.insert(after, chapter)


def _compact(blocks, planet_cards, house_scores, yogas, saturn_cards, lang: str) -> None:
    """In the order the report prints them (report.html): a card printed once in full is short after that."""
    def of(place: str):
        for block in (b for b in blocks if b["place"] == place):
            yield block.setdefault("cards", [])
            yield from (g.setdefault("cards", []) for g in block["groups"])

    order = [*of("top"), *of("charts"), planet_cards, *(r["cards"] for r in house_scores),
             *(r["cards"] for r in yogas), *of("strength"), *of("dasha"), *of("career"),
             saturn_cards, *of("end")]  # fmt: skip
    karma_cards.compact(order, lang)


def _now(transits: Transits, planet: str):
    return next(t for t in transits.planets if t.id == planet)


def focus_breakdown(report: Report, lang: str) -> list[dict]:
    """The focus planets' points with a label for each, for the astrologer's view only. The two dasha levels have
    their own labels and a dignity point names the sign and the dignity it is for."""
    if report.transit is None:
        return []

    def label(reason) -> str:
        if reason.code == "dasha":
            return i18n.t(f"score_dasha_{reason.detail}", lang)
        if reason.code == "dignity":
            sign, state = reason.detail.split(":")
            return f"{i18n.sign(int(sign), lang)}: {i18n.dignity_name(state, lang)}"
        if reason.code in ("bindus_high", "bindus_low"):
            return f"{i18n.t(f'score_{reason.code}', lang)} ({i18n.sign(int(reason.detail), lang)})"
        if reason.code == "natal_hit":
            names = [i18n.name("terms", "lagna", lang) if x == "lagna" else i18n.planet(x, lang)
                     for x in reason.detail.split(",")]  # fmt: skip
            return f"{i18n.t('score_natal_hit', lang)} ({', '.join(names)})"
        return i18n.t(f"score_{reason.code}", lang)

    return [
        {"id": s.planet, "score": s.score, "reasons": [{"label": label(r), "points": r.points} for r in s.reasons]}
        for planet in report.transit.focus for s in report.transit.scores if s.planet == planet
    ]  # fmt: skip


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
        row = rows.setdefault(key, {"id": y.id, "key": key, "planets": [], "source": _source(y.source, lang),
                                    "line": phrases()["yoga"][key][lang]})  # fmt: skip
        row["planets"] += [p for p in y.planets if p not in row["planets"]]
    return list(rows.values())


def _house_lead(chart: Chart, planet: str, lang: str) -> str:
    """"With Saturn in the house of courage": where the planet stands, from the lagna (the Moon without a time)."""
    base = chart.moon_sign if chart.analysis_reference == "moon" else chart.lagna.sign
    house = (chart.planets[planet].sign - base) % 12 + 1
    return fill(depth_section.phrases()["line"]["placed_reason"][lang], lang,
        p=i18n.planet(planet, lang), placed=i18n.house(house, lang))  # fmt: skip


def _lead_yogas(chart: Chart, rows: list[dict], lang: str, trace: Trace, seed: str, fit: audience.Filter) -> None:
    """Each yoga line reads the yoga (guidance library) and then says where its planets stand in this chart."""
    joiner = {"mr": " आणि ", "hi": " और ", "en": " and "}[lang]
    dainya = {p for y in chart.yogas if y.status == "present" and y.detail == "dainya" for p in y.planets}
    for row in rows:
        # strong reads .strong, moderate reads .mild; a weak yoga keeps its modest wording. A dainya exchange is a
        # hard one: the Parivartana record speaks of two areas helping each other, so it keeps its own care wording.
        hard = row["id"] == "parivartana" and set(row["planets"]) <= dainya
        strength = "strong" if row.get("strength") == "strong" else "mild"
        found = None if hard or row.get("strength") == "weak" else guidance.record(f"yg.{row['id']}.{strength}")
        line = (guidance.choose(found, "alt", lang, seed) if found else "") or row["line"]
        if not fit.fits(line, reading=True):  # its own plain line, or that it speaks of another stage of life
            quiet = audience.note("yoga_quiet", lang).format(yoga=i18n.name("yogas", row["id"], lang))
            row["quiet"] = not fit.fits(row["line"], reading=True)
            line = quiet if row["quiet"] else row["line"]
        reason = joiner.join(_house_lead(chart, p, lang) for p in row["planets"][:3])
        row["line"] = because(line, reason, lang)
        placed = [f"c.{p}.sign.{chart.planets[p].sign}" for p in row["planets"]]
        trace.add(row["line"], [f"c.yoga.{row['id']}", *placed])


def _source(source: str, lang: str) -> str:
    """A classical reference ("BPHS ch. 36 v. 3-4") with the book and the words in the reader's language."""
    if lang == "en":
        return source
    for word, key in (("BPHS", "book_bphs"), ("Saravali", "book_saravali"), ("Phaladeepika", "book_phaladeepika"),
                      ("Brihat Jataka", "book_brihat_jataka"), ("ch.", "book_chapter"), ("v.", "book_verse"),
                      (" and ", "book_and")):  # fmt: skip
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


def _cards_in(node) -> list[dict]:
    if isinstance(node, list):
        return [c for x in node for c in _cards_in(x)]
    if not isinstance(node, dict):
        return []
    return [node] if node.get("type") == "factor" else [c for x in node.values() for c in _cards_in(x)]


def _full_cards(parts: list) -> dict[str, dict]:
    return {c["factor_id"]: dict(c) for c in reversed(_cards_in(parts)) if not c["compact"]}


def _restore(whole: dict[str, dict], parts: list, fit: audience.Filter) -> None:
    """A short card whose full one stood in a block that is not for this reader becomes the full one."""
    found = _cards_in(parts)
    full = {c["factor_id"] for c in found if not c["compact"]}
    for c in found:
        if c["factor_id"] in whole and c["factor_id"] not in full:
            full.add(c["factor_id"])
            c.update(fit.card(whole[c["factor_id"]]))
