"""C2.10: dhana, raja, penury, lunar, nabhasa and trade yogas.

The classical list and its strength come from engine.partb.yogas. The extra penury and trade combinations below are
structural checks whose verses have not been read in this work: they are marked unverified, never count in a verdict
and are for the astrologer's view until a rule record in content/rules_career covers them (B444).
"""

from engine.depth.conditions import associated, lord
from engine.depth.context import Context
from engine.partb.yogas import rated_yogas

_STATUS = {"present": "formed", "cancelled": "partly", "absent": "not"}


def _extra(ctx: Context) -> list[tuple[str, str, list[bool]]]:
    chart = ctx.chart

    def house(n: int) -> int:
        return chart.planets[lord(chart, n)].house

    def linked(a: int, b: int) -> bool:
        x, y = lord(chart, a), lord(chart, b)
        return x == y or associated(chart, x, y)

    mercury = chart.planets["mercury"]
    return [
        ("penury_eleventh_lord_hidden", "penury", [house(11) in (6, 8, 12)]),
        ("penury_lagna_twelfth_exchange", "penury", [house(1) == 12, house(12) == 1]),
        ("penury_wealth_lords_hidden", "penury", [house(2) in (6, 8, 12), house(11) in (6, 8, 12)]),
        ("trade_seventh_eleventh_link", "trade", [linked(7, 11)]),
        ("trade_second_seventh_eleventh", "trade", [linked(2, 7), linked(7, 11), linked(2, 11)]),
        ("trade_mercury_placed", "trade", [mercury.house in (1, 4, 7, 10, 11), not mercury.combust,
                                           mercury.dignity != "debilitated"]),
    ]  # fmt: skip


def career_yogas(ctx: Context) -> list[dict]:
    out = []
    for y in rated_yogas(ctx.chart):
        out.append(
            {
                "id": y.id, "status": _STATUS[y.status], "strength": y.strength if y.status == "present" else None,
                "cancelled": y.status == "cancelled", "nature": y.nature, "planets": y.planets, "houses": y.houses,
                "source": y.source, "verified": True,
                "condition_ids": [f"c.career.yoga.{y.id}.{_STATUS[y.status]}"], "rule_ids": [],
            }
        )  # fmt: skip
    if ctx.chart.time_dependent:
        return out
    for name, group, parts in _extra(ctx):
        status = "formed" if all(parts) else "partly" if any(parts) else "not"
        out.append(
            {
                "id": name, "status": status, "strength": None, "cancelled": False,
                "nature": "adverse" if group == "penury" else "good", "planets": [], "houses": [], "source": None,
                "verified": False, "condition_ids": [f"c.career.yoga.{name}.{status}"], "rule_ids": [],
            }
        )  # fmt: skip
    return out


# the weakening factor ids this module can emit, for the guidance coverage check (tools/list_factor_ids.py)
FACTOR_IDS = tuple(
    [f"c.career.yoga.{y}.formed" for y in ("kemadruma", "shakata")]
    + [f"c.career.yoga.{y}.{s}" for y in ("penury_eleventh_lord_hidden", "penury_lagna_twelfth_exchange",
                                          "penury_wealth_lords_hidden") for s in ("formed", "partly")]
)  # fmt: skip
