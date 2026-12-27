"""Chart factors as {condition_id, rule_ids}, shared by capacity and personality."""

from functools import lru_cache
from pathlib import Path

import yaml

from engine.career.facts import war
from engine.constants import SIGNS
from engine.depth import rules
from engine.depth.conditions import matches
from engine.depth.config import load_settings
from engine.depth.context import Context
from engine.models import Chart

DETAILED = Path(__file__).resolve().parents[2] / "content" / "rules_detailed"


@lru_cache
def _detailed(name: str) -> tuple[dict, ...]:
    path = DETAILED / f"{name}.yaml"
    return tuple(yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)) if path.is_file() else ()


def detailed_ids(name: str, facts: dict) -> list[str]:
    return [r["id"] for r in _detailed(name) if matches(r["when"], facts)]


def factor(condition_id: str, rule_ids=()) -> dict:
    return {"condition_id": condition_id, "rule_ids": list(rule_ids)}


class Facts:
    def __init__(self, chart: Chart, as_of) -> None:
        self.chart = chart
        self.ctx = Context(chart, as_of, load_settings())
        self.war = war(chart)
        self.timed = not chart.time_dependent  # houses, lagna and D9 lagna are claimed only with a birth time
        self.yogas = {}
        for y in chart.yogas:
            if y.status == "present":
                self.yogas.setdefault(y.id, []).append(y)

    def verdict(self, planet: str) -> str:
        return self.ctx.strengths[planet]["verdict"]

    def lord(self, house: int) -> str:
        return self.chart.houses[house - 1].lord

    def strength(self, planet: str) -> dict:
        return factor(f"c.{planet}.strength.{self.verdict(planet)}")

    def sign(self, planet: str) -> dict:
        s = self.chart.planets[planet].sign
        return factor(f"c.{planet}.sign.{SIGNS[s]}", detailed_ids("planets_sign", {"planet": planet, "sign": s}))

    def in_house(self, planet: str) -> dict:
        h = self.chart.planets[planet].house
        return factor(f"c.{planet}.house.{h}", detailed_ids("planets_house", {"planet": planet, "house": h}))

    def lord_in(self, house: int) -> dict:
        placed = self.chart.planets[self.lord(house)].house
        found = rules.matching("bhava_lords", {"lord_of": house, "in_house": placed})
        return factor(f"c.house.{house}.lord_in.{placed}", [r["id"] for r in found])

    def debilitated(self, planet: str) -> bool:
        """Debilitated and not cancelled (neecha bhanga)."""
        cancelled = any(y.planets and y.planets[0] == planet for y in self.yogas.get("neecha_bhanga", []))
        return self.chart.planets[planet].dignity == "debilitated" and not cancelled

    def weaknesses(self, planet: str) -> list[dict]:
        c = f"c.{planet}"
        out = []
        if self.chart.planets[planet].combust:
            out.append(factor(f"{c}.combust"))
        if self.war.get(planet) == "lost":
            out.append(factor(f"{c}.war.lost"))
        if self.debilitated(planet):
            out.append(factor(f"{c}.dignity.debilitated"))
        if self.timed and self.verdict(planet) == "mild":
            out.append(factor(f"{c}.strength.mild"))
        return out
