"""Section 8: every yoga of the library, manglik under both house counts, kalsarpa and the birth conditions."""

from backend.i18n import name, num, planet
from backend.narrator.partb_section import phrases as partb_phrases
from engine.detailed.birthflags import birth_flags
from engine.partb.doshas import kalsarpa, mangal_dosha
from engine.partb.settings import load_settings
from engine.partb.yogas import extra_rules, rated_yogas, rule_ids
from engine.yogas.evaluate import load_rules

from .. import cards, rules
from ..contract import Heading, Note, Section, Table

RANK = {"strong": 3, "moderate": 2, "weak": 1}
STATUS = {"not_present": "absent", "present": "present", "present_cancelled": "cancelled", None: "undecided"}
HOUSES = {"with2": (1, 2, 4, 7, 8, 12), "without2": (1, 4, 7, 8, 12)}


def birth_conditions(chart) -> tuple[list[str], list[str]]:
    """(keys of rm.birth.* records, other factors present), from engine.detailed.birthflags (BPHS ch. 85-94).
    Without a birth time nothing is judged: the flags would describe a made-up noon."""
    if chart.time_dependent:
        return [], []
    present = {f["id"] for f in birth_flags(chart)["flags"] if f["present"]}
    gandanta = bool(present & {"tithi_gandanta", "nakshatra_gandanta", "lagna_gandanta"})
    keys = [k for k in ("amavasya", "krishna_chaturdashi", "bhadra", "sankranti", "eclipse") if k in present]
    keys += ["gandanta"] if gandanta else []
    keys += ["abhukta_mula"] if "abhukta_mula" in present else []
    in_jyeshtha = int(chart.planets["moon"].longitude // (360 / 27)) == 17
    keys += ["jyeshtha"] if in_jyeshtha and "nakshatra_gandanta" in present else []
    return keys, [k for k in ("tithi_kshaya", "vyatipata", "paridha", "vajra") if k in present]


def _records(yid: str, live: list) -> list[dict]:
    """The library's records of a yoga the engine found; the Dainya exchange has its own."""
    if not live:
        return []
    facts = {"yoga": yid}
    if any(y.detail == "dainya" for y in live):
        facts["yoga_variant"] = "dainya"
    records = rules.match("yogas", facts)
    return [r for r in records if "yoga_variant" in r["when"]] or records


def _yogas(ctx) -> list:
    lang, chart = ctx.lang, ctx.chart
    say = lambda key: rules.say("yogas", key, lang)  # noqa: E731
    found: dict = {}
    for y in rated_yogas(chart):
        found.setdefault(y.id, []).append(y)
    rows, blocks = [], []
    sources = {r["id"]: r["source"] for r in [*load_rules(), *extra_rules()]}
    for yid in rule_ids():
        hits = found.get(yid, [])
        # the engine also returns absent and cancelled yogas: neither is formed
        live = sorted((y for y in hits if y.status == "present"), key=lambda y: RANK.get(y.strength, 0), reverse=True)
        state = "not_formed" if not live else "partly" if live[0].strength == "weak" else "formed"
        tone = {"formed": "good", "partly": "mid", "not_formed": None}[state]  # an absent yoga is no weakness
        records = _records(yid, live)
        if state != "not_formed" and records and all(r["polarity"] == "care" for r in records):
            tone = "mid"  # a formed yoga that asks for care is not a strength
        strength = say(live[0].strength) if live and live[0].strength else "-"
        cell = {"v": say(state), "tone": tone} if tone else say(state)
        rows.append([name("yogas", yid, lang), cell, strength, rules.localise_source(sources[yid], lang)])
        if state == "not_formed":
            continue
        if records:
            title = f"{name('yogas', yid, lang)} - {say(state)}"
            claim = rules.claim(title, records, lang)
            claim.dense = 1
            blocks.append(claim)
    head = [say("yoga"), say("status"), say("strength"), say("source")]
    used = ["formed", "partly", "not_formed", "strong", "moderate", "weak"]
    return [Table(caption=say("table"), head=head, rows=rows, dense=1), *cards.words_note(used, lang), *blocks]


def _manglik(ctx) -> list:
    """Both house counts, each decided as the other report decides it (engine.partb.doshas: the configured
    cancellations, and nothing that the doubt about the birth time could change), with the cancelling rules."""
    lang = ctx.lang
    say = lambda key: rules.say("yogas", key, lang)  # noqa: E731
    words = partb_phrases()["doshas"]
    settings = load_settings()
    out: list = [Heading(text=say("manglik")), Note(text=say("manglik_note"))]
    for key, houses in HOUSES.items():
        config = settings.manglik.model_copy(update={"houses": houses})
        result = mangal_dosha(ctx.chart, settings.model_copy(update={"manglik": config}))
        rows = []
        for r in result.references:
            state = "absent" if not r.afflicted else "cancelled" if r.cancelled_by else "present"
            point = say("lagna") if r.reference == "lagna" else planet(r.reference, lang)
            why = "; ".join(words["cancel"][c][lang] for c in r.cancelled_by) or "-"
            rows.append([point, num(r.house, lang), say(state), why])
        status = say(STATUS[result.status])
        if rows:
            head = [say("from_point"), say("mars_house"), say("status"), say("cancelled_by")]
            out.append(Table(caption=f"{say(key)}: {status}", head=head, rows=rows, dense=1))
        else:
            out.append(Note(text=f"{say(key)}: {status}"))
    checked = "; ".join(words["cancel"][c][lang] for c in settings.manglik.cancellations)
    out.append(Note(text=rules.say("yogas", "cancel_checked", lang, rules=checked)))
    out.append(Note(text=words["rule_source"][lang]))
    return out


def _doshas(ctx) -> tuple[list, list]:
    """K2: the cards of Manglik, Kalsarpa (each under its own heading)."""
    lang, chart = ctx.lang, ctx.chart
    states = {mangal_dosha(chart, load_settings()).status}
    manglik = next((s for s in ("present", "present_cancelled") if s in states), None)
    status = kalsarpa(chart).status
    return (
        cards.computed([f"c.mangal.{manglik}"], lang, "why_mangal") if manglik else [],
        cards.computed([f"c.kalsarpa.{status}"], lang, "why_kalsarpa") if status in ("full", "partial") else [],
    )


def build(ctx) -> Section:
    lang = ctx.lang
    say = lambda key: rules.say("yogas", key, lang)  # noqa: E731
    status = kalsarpa(ctx.chart).status
    manglik_cards, kalsarpa_cards = _doshas(ctx)
    blocks = [*_yogas(ctx), *_manglik(ctx), *manglik_cards]
    blocks += [Heading(text=say("kalsarpa")), Note(text=say(f"ks_{status or 'unknown'}")), *kalsarpa_cards]
    blocks.append(Heading(text=say("birth")))
    keys, others = birth_conditions(ctx.chart)
    ctx.cache["birth_conditions"] = keys
    if ctx.chart.time_dependent:
        blocks.append(Note(text=say("birth_unknown")))
    elif keys or others:
        blocks.append(Note(text=say("birth_note")))
        blocks += [rules.block(r, lang) for k in keys for r in rules.match("remedies", {"birth": k})]
        for flag in [] if ctx.chart.time_dependent else birth_flags(ctx.chart)["flags"]:
            if flag["present"]:
                blocks += cards.computed([f"c.birth.{flag['id']}"], lang, "why_birth")
        if others:
            names = ", ".join(say(f"birth_{k}") for k in others)
            blocks.append(Note(text=f"{say('birth_others')}: {names}"))
    else:
        blocks.append(Note(text=say("birth_none")))
    return Section(id="yogas", title=say("title"), intro=[say("intro1"), say("intro2")], blocks=blocks)
