"""C2.11: every antardasha from twenty years back to age 85 with the BPHS antardasha-chapter conditions it meets."""

from itertools import groupby
from types import SimpleNamespace

from backend import i18n
from backend.app.detailed import rules
from backend.app.detailed.contract import Note
from backend.app.detailed.sections.dashas import _claim
from backend.i18n.inflect import fill
from engine.depth import rules as classical

from .. import common as c
from .. import phrases


def _capped(found: list[dict], most: int) -> list[dict]:
    good = [r for r in found if r["polarity"] == "good"][:most]
    return good + [r for r in found if r["polarity"] != "good"][:most]


def _written_out(ctx, row: dict) -> bool:
    """The running antardasha and those that start within `phala_years`."""
    return row["end"] > ctx.as_of and (row["start"] - ctx.as_of).days <= c.limit(ctx, "phala_years") * 365.25


def _brief(ctx, rows: list[dict]) -> list:
    """Past and far antardashas, still checked against ch. 52-60: how many conditions each meets, and where."""
    lang, out = ctx.lang, []
    for r in rows:
        found = [x for i in r["rule_ids"] if (x := classical.get(i))]
        good = sum(x["polarity"] == "good" for x in found)
        said = rules.say("dashas", "no_rule", lang)
        if found:
            source = rules.localise_source(rules.source_line(found[0]), lang)
            said = fill(c.own("phala_met", lang), lang, good=i18n.num(good, lang),
                        care=i18n.num(len(found) - good, lang), source=source)  # fmt: skip
        out.append([phrases.period_text(r, lang), c.day(r["start"], ctx), c.day(r["end"], ctx),
                    c.mark_cell(r["mark"], lang), said])  # fmt: skip
    head = [c.col(k, lang) for k in ("period", "from", "to", "mark")] + [c.own("col_conditions", lang)]
    title = c.own("detail_phala_other", lang)
    body = c.table(title, head, out, wide=True, dense=1)
    return [c.heading(title, 2), *body] if body else []


def build(ctx):
    lang = ctx.lang
    rows = c.result(ctx)["dasha_phala"]["rows"]
    blocks = c.provisional(ctx)
    most = c.limit(ctx, "phala_rules")
    full = [r for r in rows if _written_out(ctx, r)]
    for md, group in groupby(full, key=lambda r: r["md"]):
        blocks.append(c.heading(phrases.period_text({"md": md}, lang), 3, keep=True))
        for r in group:
            when = f"{c.day(r['start'], ctx)} - {c.day(r['end'], ctx)}"
            title = f"{phrases.period_text(r, lang)} ({when}): {c.label('mark', r['mark'], lang)}"
            found = _capped([x for i in r["rule_ids"] if (x := classical.get(i))], most)
            if not found:
                blocks.append(Note(text=f"{title}. {rules.say('dashas', 'no_rule', lang)}"))
                continue
            claim = _claim(ctx, title, found, SimpleNamespace(start=r["start"], end=r["end"]), lang,
                           (r["md"], r["ad"]), r["verdict"])  # fmt: skip
            claim.dense = c.limit(ctx, "phala_dense")
            blocks.append(claim)
    blocks += _brief(ctx, [r for r in rows if not _written_out(ctx, r)])
    return c.section(ctx, "dasha_phala", blocks)
