"""Section 10: chara karakas, Karakamsha and Swamsha, arudha padas and the verified karakamsha results."""

import re

from backend import i18n
from backend.narrator.depth_section import phrases as depth_phrases
from engine.constants import PLANETS
from engine.depth import natal, rules
from engine.depth.config import load_settings
from engine.depth.context import Context

from ..contract import KV, Grid, Heading, Note, Rule, Section, Table
from .charts import chart_block
from .cover import degrees, intro, say


def _karaka_name(key: str, lang: str) -> str:
    return depth_phrases()["value"][key][lang]


def _rule(rule: dict, lang: str) -> Rule:
    source = rule["source"]
    number = lambda v: i18n.num(re.sub(r"\s*\(.*\)$", "", str(v)), lang)  # noqa: E731
    text = say("jaimini", lang, "source", work=source["work"], chapter=number(source["chapter"]),
               verses=number(source.get("verses", "-")))  # fmt: skip
    polarity = rule.get("polarity") if rule.get("polarity") in ("good", "mixed", "care") else "mixed"
    return Rule(text=rule["text"][lang], detail=(rule.get("action") or {}).get(lang), rule_ids=[rule["id"]],
                source=text, polarity=polarity)  # fmt: skip


def build(ctx) -> Section:
    lang, chart = ctx.lang, ctx.chart
    t = lambda *p, **v: say("jaimini", lang, *p, **v)  # noqa: E731
    layer = natal.jaimini_layer(Context(chart, ctx.as_of, load_settings()))
    num = lambda v: i18n.num(v, lang)  # noqa: E731
    rows = [[_karaka_name(k["karaka"], lang), i18n.planet(k["planet"], lang), i18n.sign(k["sign"], lang),
             "-" if chart.time_dependent else num(k["house"]), degrees(k["degree"], lang)]
            for k in layer["karakas"]]  # fmt: skip
    head = [t("karaka"), t("planet"), t("sign"), t("house"), t("degree")]
    blocks = [Note(text=t("unsure"))] if chart.time_dependent else []
    blocks += [Heading(text=t("karakas")), Table(caption=t("karakas"), head=head, rows=rows)]

    ak = layer["karakas"][0]["planet"]
    kk = chart.vargas["D9"][ak]
    facts = [(t("sign_row"), i18n.sign(kk, lang))]
    if not chart.time_dependent:
        facts += [(t("from_d1"), num((kk - chart.lagna.sign) % 12 + 1)),
                  (t("from_d9"), num((kk - chart.vargas["D9"]["lagna"]) % 12 + 1))]  # fmt: skip
    items = [chart_block(t("chart_d1"), chart, kk, {p: chart.planets[p].sign for p in PLANETS}),
             chart_block(t("chart_d9"), chart, kk, chart.vargas["D9"])]  # fmt: skip
    blocks += [Heading(text=t("karakamsha")), Note(text=t("basis")), KV(rows=facts), Grid(columns=2, items=items),
               Heading(text=t("arudhas"))]  # fmt: skip

    if chart.time_dependent:
        blocks.append(Note(text=t("no_time")))
    else:
        rows = []
        for n in range(1, 13):
            sign = chart.jaimini.arudhas[n]
            label = t("arudha_lagna", n=num(n)) if n == 1 else t("upapada", n=num(n)) if n == 12 else f"A{num(n)}"
            rows.append([label, i18n.sign(sign, lang), num((sign - chart.lagna.sign) % 12 + 1)])
        blocks.append(Table(caption=t("arudhas"), head=[t("pada"), t("sign"), t("house")], rows=rows))

    found = [i for x in [*layer["karakas"], *layer["points"].values()] for i in x["rule_ids"]]
    blocks.append(Heading(text=t("results")))
    blocks += [_rule(rules.get(i), lang) for i in dict.fromkeys(found)] or [Note(text=t("no_results"))]
    for block in blocks:
        block.dense = block.dense or 1
    return Section(id="jaimini", title=t("title"), intro=intro("jaimini", lang), blocks=blocks)
