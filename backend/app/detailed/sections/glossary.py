"""Section 18: the terms used, the method of calculation and the works quoted."""

from backend import i18n
from backend.narrator.partb_section import phrases as partb_phrases

from ..contract import KV, Heading, Section, Table
from .cover import ayanamsa_text, intro, phrases, say


def build(ctx) -> Section:
    lang, settings = ctx.lang, ctx.chart.settings
    t = lambda *p, **v: say("glossary", lang, *p, **v)  # noqa: E731
    terms = [[part.strip() for part in entry[lang].split(":", 1)] for entry in partb_phrases()["glossary"].values()]
    method = [
        (t("ephemeris"), t("ephemeris_value")),
        (t("ayanamsa"), ayanamsa_text(ctx)),
        (t("nodes"), t("true_node" if settings.true_node else "mean_node")),
        (t("houses"), t("houses_value")),
        (t("year"), t("year_value", days=i18n.num(f"{settings.dasha_year_days:g}", lang))),
    ]
    works = [[cell[lang] for cell in work] for work in phrases("glossary")["works"]]
    blocks = [
        Heading(text=t("terms")), Table(caption=t("terms"), head=[t("term"), t("meaning")], rows=terms),
        Heading(text=t("method")), KV(rows=method),
        Heading(text=t("sources")),
        Table(caption=t("sources"), head=[t("work"), t("edition")], rows=works),
    ]  # fmt: skip
    for block in blocks:
        block.dense = block.dense or 1
    return Section(id="glossary", title=t("title"), intro=intro("glossary", lang), blocks=blocks)
