"""The four chapters of life for someone under 18: studies and interests, effort and talents, home and friends, good
habits. They stand where work, income, marriage and wealth stand for an adult, and give none of those subjects."""

from backend import i18n
from backend.app.detailed.contract import Grid, Note
from backend.app.detailed.sections.charts import chart_block
from engine.complete.questions import facts

from .. import common as c
from .. import phrases
from .. import questions as answers

# chapter -> (verdicts of result["young"], places read, the lists of phrases/young.yaml: name, lines)
CHAPTERS = {
    "career": (("education", "interests"), (4, 5, 9), (("study", 5), ("support", 4))),
    "income": (("effort",), (3, 1, 6), (("effort", 5), ("steps", 4))),
    "family": (("home", "friends"), (4, 3, 11, 9), (("home", 4), ("friends", 4), ("elders", 4), ("talk", 4))),
    "wealth": (("habits",), (2, 6), (("habits", 5), ("values", 3))),
}


def _say(ctx, key: str) -> str:
    return phrases.say("young", key, ctx.lang)


def _planets(ctx) -> list[str]:
    """The seven planets, the stronger first."""
    strengths = answers._context(ctx)[0].depth.strengths
    return sorted((p for p in strengths if p not in ("rahu", "ketu")), key=lambda p: -strengths[p]["score"])


def _planet_table(ctx, title: str, columns: tuple[str, str], keys: tuple[str, str]) -> list:
    name = _say(ctx, f"label_detail_{title}")
    head = [_say(ctx, "label_col_planet"), *(_say(ctx, f"label_col_{k}") if k != "do" else c.own("col_do", ctx.lang)
                                             for k in columns)]  # fmt: skip
    rows = [[i18n.planet(p, ctx.lang), *(_say(ctx, f"{k}_{p}") for k in keys)] for p in _planets(ctx)]
    return [c.heading(name, 3, keep=True), Note(text=_say(ctx, "interests_note")), *c.table(name, head, rows)]


def _studies(ctx, chapter: dict) -> list:
    lang = ctx.lang
    cx, computed = answers._context(ctx)
    found = facts(cx, computed, "education")
    out = [c.heading(c.own("detail_reasons", lang), 3), *c.reasons(ctx, found["reasons"], c.limit(ctx, "reasons"))]
    if not computed["provisional"]:
        signs = ctx.chart.vargas["D24"]
        title = _say(ctx, "label_detail_chart").format(n=i18n.num(24, lang))
        out += [c.heading(title, 3, keep=True), Grid(columns=1, items=[chart_block(title, ctx.chart, signs["lagna"],
                                                                                 signs)])]  # fmt: skip
        out += c.windows(ctx, chapter["windows"]["education"], c.label("subject", "education", lang))
    return out + _planet_table(ctx, "interests", ("interest", "nurture"), ("interest", "nurture"))


def build(ctx, cid: str):
    computed = c.result(ctx)
    chapter = computed["chapters"][cid]
    verdicts, places, lists = CHAPTERS[cid]
    blocks = c.provisional(ctx)
    if cid == "career":
        blocks.append(Note(text=_say(ctx, "adult_matters")))
    blocks += c.verdict_table(ctx, {k: computed["young"][k] for k in verdicts})
    if not computed["provisional"]:
        blocks += c.places(ctx, [(f"c{n}", ctx.chart.houses[n - 1].sign) for n in places],
                           _say(ctx, "label_detail_places"))  # fmt: skip
    if cid == "career":
        blocks += _studies(ctx, chapter)
    if cid == "income":
        blocks += _planet_table(ctx, "talents", ("talent", "do"), ("talent", "duty"))
    for name, count in lists:
        blocks.append(c.heading(_say(ctx, f"label_detail_{name}"), 3, keep=True))
        blocks += [Note(text=_say(ctx, f"{name}_{k}")) for k in range(1, count + 1)]
    trading = chapter["data"].get("trading", {}).get("weak_factors", [])
    unique = {f["condition_id"]: f for f in [*chapter["factors"], *trading]}
    return c.section(ctx, cid, blocks + c.factor_cards(ctx, list(unique.values())), ("young", cid))
