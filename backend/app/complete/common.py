"""Blocks the sections of the complete patrika share. Words come from phrases/ (and labels.yaml for headings)."""

from functools import lru_cache
from pathlib import Path

import yaml

from backend import i18n
from backend.app.detailed import cards
from backend.app.detailed.contract import Heading, Note, Rule, Section, Table

from . import phrases

TONES = {"strong": "good", "good": "good", "moderate": "mid", "weak": "low"}
MARK_TONES = {"opportunity": "good", "plan_ahead": "mid", "care": "low"}
VERDICT_MARKS = {"favourable": "opportunity", "mixed": "plan_ahead", "care": "care"}


@lru_cache
def labels() -> dict:
    return yaml.safe_load((Path(__file__).parent / "labels.yaml").read_text(encoding="utf-8"))


def own(key: str, lang: str) -> str:
    return labels()[key][lang]


def common(key: str, lang: str, **values) -> str:
    return phrases.say("common", key, lang, **values)


FILES = ("common", "career", "income", "family", "wealth", "health", "questions")


def label(kind: str, value: str, lang: str) -> str:
    """The name `label_<kind>_<value>`, from whichever phrase file holds it."""
    name = next(f for f in FILES if f"label_{kind}_{value}" in phrases.phrases(f))
    return phrases.label(kind, value, lang, name)


def col(name: str, lang: str) -> str:
    return common(f"label_col_{name}", lang)


def result(ctx) -> dict:
    return ctx.cache["complete"]


def limit(ctx, key: str) -> int:
    """A list length the page budget sets (builder.FIT)."""
    return ctx.settings["fit"][key]


def heading(text: str, level: int = 2, **more) -> Heading:
    return Heading(text=text, level=level, **more)


def day(value, ctx) -> str:
    return phrases.date_text(value, ctx.lang)


def table(caption: str, head: list[str], rows: list, **more) -> list:
    return [Table(caption=caption, head=head, rows=rows, **more)] if rows else []


def mark_cell(mark: str, lang: str) -> dict:
    return {"v": label("mark", mark, lang), "tone": MARK_TONES[mark]}


def level_cell(level: str, lang: str) -> dict:
    return {"v": label("level", level, lang), "tone": TONES[level]}


def verdict_table(ctx, verdicts: dict) -> list:
    lang = ctx.lang
    rows = [[label("verdict", k, lang), level_cell(v["level"], lang)] for k, v in verdicts.items()]
    out = table(common("label_col_verdict", lang), [col("matter", lang), col("verdict", lang)], rows)
    if any(v["level"] == "weak" for v in verdicts.values()):  # a care verdict is read with what the person brings
        label_text, notes = cards.tempered(ctx, "care")
        out += [Note(text=t) for t in ([label_text, *notes] if label_text else [])]
    return out


def reasons(ctx, found: list[dict], most: int | None = None, seen: set | None = None) -> list:
    """Each reason once: a cited rule as a rule block with its verse, a computed fact as a sentence."""
    seen = set() if seen is None else seen
    out: list = []
    for item in found:
        said = phrases.reason(item, ctx.lang, ctx.chart)
        if not said or said["text"] in seen:
            continue
        seen.add(said["text"])
        if said["rule_ids"] and said["source"]:
            polarity = {"supporting": "good", "weakening": "care"}.get(said["polarity"], "mixed")
            out.append(Rule(text=said["text"], source=said["source"], rule_ids=said["rule_ids"], polarity=polarity))
        else:
            out.append(Note(text=said["text"], rule_ids=said["rule_ids"]))
        if most and len(out) >= most:
            break
    return out


def windows(ctx, found: list[dict], title: str) -> list:
    """A heading and the table of one purpose's dated windows (C4.5: the date and the period or transit)."""
    lang = ctx.lang
    rows = []
    for w in found[: limit(ctx, "windows")]:
        source = "dasha_transit" if "double_transit" in w.get("factors", ()) else "dasha"
        rows.append([day(w["start"], ctx), day(w["end"], ctx), phrases.period_text(w, lang),
                     mark_cell(w["mark"], lang), label("source", source, lang)])  # fmt: skip
    head = [col(k, lang) for k in ("from", "to", "period", "mark", "source")]
    body = table(title, head, rows) or [Note(text=common("no_window", lang))]
    return [heading(title, 3, keep=True), *body]


def actions(ctx, found: list[dict]) -> list:
    said = list(dict.fromkeys(phrases.action(a, ctx.lang) for a in found))
    if not said:
        return []
    return [heading(own("detail_actions", ctx.lang), 3),
            *(Note(text=f"{i18n.num(k, ctx.lang)}. {t}") for k, t in enumerate(said, 1))]  # fmt: skip


def factor_cards(ctx, factors: list[dict]) -> list:
    out = []
    for f in factors[: limit(ctx, "cards")]:
        card = cards.factor([f["condition_id"], *f["rule_ids"]], ctx.lang)
        if card:
            card.dense = 0
            out.append(card)
    return [heading(own("detail_cards", ctx.lang), 3), *out] if out else []


def provisional(ctx) -> list:
    return [Note(text=common("provisional", ctx.lang))] if result(ctx)["provisional"] else []


def section(ctx, sid: str, blocks: list) -> Section:
    lang = ctx.lang
    return Section(id=sid, title=common(f"label_section_{sid}", lang), intro=[common(f"intro_{sid}", lang)],
                   blocks=blocks)  # fmt: skip
