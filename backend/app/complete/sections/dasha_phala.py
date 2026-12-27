"""C2.11: every antardasha from twenty years back to age 85 with the BPHS antardasha-chapter conditions it meets."""

from itertools import groupby
from types import SimpleNamespace

from backend.app.detailed import rules
from backend.app.detailed.contract import Note
from backend.app.detailed.sections.dashas import _claim
from engine.depth import rules as classical

from .. import common as c
from .. import phrases


def _capped(found: list[dict], most: int) -> list[dict]:
    good = [r for r in found if r["polarity"] == "good"][:most]
    return good + [r for r in found if r["polarity"] != "good"][:most]


def build(ctx):
    lang = ctx.lang
    rows = c.result(ctx)["dasha_phala"]["rows"]
    blocks = c.provisional(ctx)
    most = c.limit(ctx, "phala_rules")
    for md, group in groupby(rows, key=lambda r: r["md"]):
        blocks.append(c.heading(phrases.period_text({"md": md}, lang), 3, keep=True))
        for r in group:
            when = f"{c.day(r['start'], ctx)} - {c.day(r['end'], ctx)}"
            title = f"{phrases.period_text(r, lang)} ({when}): {c.label('mark', r['mark'], lang)}"
            found = _capped([x for i in r["rule_ids"] if (x := classical.get(i))], most)
            if not found:
                blocks.append(Note(text=f"{title}. {rules.say('dashas', 'no_rule', lang)}"))
                continue
            claim = _claim(ctx, title, found, SimpleNamespace(start=r["start"], end=r["end"]), lang)
            claim.dense = c.limit(ctx, "phala_dense")
            blocks.append(claim)
    return c.section(ctx, "dasha_phala", blocks)
