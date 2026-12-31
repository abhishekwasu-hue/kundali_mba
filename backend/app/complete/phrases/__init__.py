"""Words of the complete patrika (change order 18): the phrase files and the sentences made from engine data.

`say(file, key, lang, **values)` reads <file>.yaml here (like backend/app/detailed/phrases). `label_*` keys are
names; every other key is a full sentence (PROMPT 15 K1).
"""

from datetime import date
from functools import lru_cache
from pathlib import Path

import yaml

from backend import i18n
from backend.app.detailed.rules import localise_source
from backend.i18n.inflect import fill
from backend.karma import library
from backend.narrator import depth_section
from backend.narrator.career_section import SPECULATION, definitions
from backend.narrator.validator import signs_in

HERE = Path(__file__).resolve().parent


@lru_cache
def phrases(name: str) -> dict:
    return yaml.load((HERE / f"{name}.yaml").read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)


def say(file: str, key: str, lang: str, /, **values) -> str:
    text = phrases(file)[key][lang]
    return fill(text, lang, **values) if values else text


def label(kind: str, value: str, lang: str, file: str = "common") -> str:
    return say(file, f"label_{kind}_{value}", lang)


def date_text(value: date, lang: str) -> str:
    """DD-MM-YYYY in the report's digits (C4.5)."""
    return i18n.num(value.strftime("%d-%m-%Y"), lang)


def period_text(window: dict, lang: str) -> str:
    """The dasha period of a window by its full chain; "" for a transit-only row."""
    pd = window.get("pd") or []
    pd = [pd] if isinstance(pd, str) else pd[:1]
    lords = [x for x in (window.get("md"), window.get("ad")) if x]
    return i18n.dasha_label(lords + pd, lang) if lords else ""


def planets(names, lang: str) -> str:
    return ", ".join(i18n.planet(p, lang) for p in names)


def window_text(window: dict, lang: str, subject: str | None = None) -> str:
    start, end = date_text(window["start"], lang), date_text(window["end"], lang)
    period = period_text(window, lang)
    if not period:
        return say("common", "window_transit", lang, start=start, end=end)
    subject = subject or window.get("purpose") or window["subject"]
    return say("common", "window", lang, start=start, end=end, period=period,
               subject=label("subject", subject, lang))  # fmt: skip


def fields_text(codes: list[str], lang: str, most: int = 4) -> str:
    """Field names of rules_career/definitions.yaml; one with a word the report never prints is left out."""
    names = definitions()["fields"]
    found = [names[f][lang] for f in codes if f in names]
    return ", ".join([x for x in found if depth_section.usable(x, lang)][:most])


def rule(rule_id: str, lang: str, chart=None) -> dict | None:
    """{text, source} of a rule record, or None when its words cannot be printed (PROMPT 13 rendering: nothing about
    speculation, and no sign the chart does not hold)."""
    record = library.record(rule_id)
    if not record:
        return None
    text = record["text"][lang]
    if SPECULATION.search(text) or not depth_section.usable(text, lang):
        return None
    if chart is not None:
        held = {chart.lagna.sign, chart.moon_sign, *(p.sign for p in chart.planets.values())}
        if not {i for _, i in signs_in(text, lang)} <= held:
            return None
    src = record.get("source") or {}
    line = f"{src.get('work', '')} {str(src.get('chapter', '')).split(' (')[0]}, {src.get('verses') or ''}".strip(", ")
    return {"text": text, "source": localise_source(line, lang)}


def _planet_sentence(role: str, params: dict, lang: str) -> str:
    parts = role.split(".")
    last = parts[-1]
    if parts[0] in ("stream", "asset"):
        last = "karaka" if last == "karaka" else last.rstrip("0123456789")
    if last == "lord":
        name = say("career", "label_role_lord", lang, n=i18n.num(parts[-1][4:], lang))
    else:
        name = label("role", last, lang, "career")
    house = params.get("house")
    return say("career", "planet" if house else "planet_no_house", lang, planet=i18n.planet(params["planet"], lang),
               role=name, sign=i18n.sign(params["sign"], lang), house=i18n.num(house, lang) if house else "",
               strength=label("strength", params["strength"], lang, "career"))  # fmt: skip


def foreign_text(rid: str, params: dict, lang: str) -> str:
    """The sentence of one foreign-settlement factor that is present (C3.1); `rid` is its id."""
    values = {}
    if "planet" in params:
        values["planet"] = i18n.planet(params["planet"], lang)
    if "house" in params:
        values["house"] = i18n.num(params["house"], lang)
    if "planets" in params or "md" in params:
        values["planets"] = planets(dict.fromkeys(params.get("planets") or params.get("md")), lang)
    return say("career", f"foreign_{rid}", lang, **values)


def reason(found: dict, lang: str, chart=None) -> dict | None:
    """{text, source, polarity, rule_ids} of one chapter reason; None when nothing can be printed for it."""
    rid, params = found["id"], found["params"]
    source = ""
    if "role" in params:
        text = _planet_sentence(params["role"], params, lang)
    elif rid == "tenth_house":
        text = say("career", "tenth_house", lang, sav=i18n.num(params["sav"], lang))
    elif rid == "d10_tenth_lord":
        text = say("career", "d10", lang, planet=i18n.planet(params["planet"], lang),
                   sign=i18n.sign(params["sign"], lang),
                   dignity=i18n.dignity_name(params["dignity"], lang))  # fmt: skip
    elif rid.startswith("foreign."):
        text = foreign_text(rid.removeprefix("foreign."), params, lang)
    elif ".money_link." in rid:
        text = say("income", "money_link", lang, house=i18n.num(params["house"], lang))
    elif rid in ("seventh_house", "second_from_ul"):
        text = say("family", f"place_{found['polarity']}", lang, place=label("seventh" if rid == "seventh_house" else
                   "second", "house" if rid == "seventh_house" else "from_ul", lang, "family"))  # fmt: skip
    elif rid == "a7_from_al":
        text = say("career", "a7_from_al", lang, place=i18n.num(params["place"], lang))
    else:
        quoted = next((q for i in found["rule_ids"] or [rid] if (q := rule(i, lang, chart))), None)
        if not quoted:
            return None
        text, source = quoted["text"], quoted["source"]
    return {"text": text, "source": source, "polarity": found["polarity"], "rule_ids": list(found["rule_ids"])}


ACTION_FILES = {"career": "career", "income": "income", "trading": "income", "family": "family", "wealth": "wealth",
                "health": "health", "questions": "questions"}  # fmt: skip


def action(found: dict, lang: str) -> str:
    """The sentence of an action {id, params}."""
    group, _, name = found["id"].partition(".")
    values = {}
    for key, value in found["params"].items():
        if key == "planet":
            values[key] = i18n.planet(value, lang)
        elif key == "stream":
            values[key] = label("subject", value, lang)
        elif key == "asset":
            values[key] = label("asset", value, lang, "wealth")
        elif key == "purpose":
            values[key] = label("subject", value, lang)
    return say(ACTION_FILES[group], f"action_{name}", lang, **values)
