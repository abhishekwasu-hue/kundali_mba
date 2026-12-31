"""K3A: the personality chapter, followed by resilience, track record and the experience curve (change order 15).

`chapter()` turns engine.karma.personality() and capacity() into blocks both report formats can print. All wording
comes from content/rules_personality, the cited rule records and the guidance library (cards)."""

from datetime import date
from functools import lru_cache

import yaml

from backend import i18n
from backend.i18n.inflect import fill
from backend.karma import contract, library
from backend.narrator.transit_section import phrases as transit_phrases
from engine.constants import PLANETS, SIGN_LORDS, SIGNS, VIMSHOTTARI
from engine.karma import capacity as build_capacity
from engine.karma import personality as build_personality
from engine.karma.factors import Facts
from engine.karma.personality import SYNTHESIS
from engine.models import Chart
from engine.positions import dignity

FOLDER = library.CONTENT / "rules_personality"
SECTION_IDS = ("lagna", "nakshatra", "moon", "sun_ak", "lagna_planets", "special", "d9", "arudha", "panchang",
               "synthesis", "manage", "forward", "resilience", "track", "experience")  # fmt: skip
TIMED_ONLY = ("lagna", "nakshatra", "lagna_planets", "arudha")
RESILIENCE_THEMES = {"lagna_sav": "health", "third_house": "effort", "sixth_house": "obstacle"}
SYSTEMS = {
    "savings": "karmaTrackSavings",
    "written_records": "karmaTrackRecords",
    "fixed_routine": "karmaTrackRoutine",
    "risk_limit": "karmaTrackRiskLimit",
    "mentor": "karmaTrackMentor",
}


@lru_cache
def _file(name: str):
    return yaml.load((FOLDER / f"{name}.yaml").read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)


@lru_cache
def _by_id(name: str) -> dict:
    return {r["id"]: r for r in _file(name)}


class _Writer:
    def __init__(self, chart: Chart, lang: str, as_of: date, found: dict, cap: dict, make_card) -> None:
        self.chart, self.lang, self.as_of = chart, lang, as_of
        self.cap, self.make_card = cap, make_card
        self.items = found["items"]
        self.timed = not chart.time_dependent
        self.printed: set[str] = set()  # guidance entries already given in full
        self.said: set[str] = set()  # conditions already explained: a later paragraph does not repeat them
        self.told_rule = False  # the weak-planet rule (BPHS 24.145-148) is given in full once
        self.cap_ak = chart.jaimini.karakas["atmakaraka"]

    # -- small helpers
    def p(self, key: str, **values) -> str:
        return fill(_file("phrases")[key][self.lang], self.lang, **values)

    def num(self, value) -> str:
        return i18n.num(value, self.lang)

    def planet(self, p: str) -> str:
        return i18n.planet(p, self.lang)

    def sign(self, name: str) -> str:
        return i18n.sign(SIGNS.index(name), self.lang)

    def quality(self, p: str) -> str:
        return _by_id("planets")[f"pers.planet.{p}"]["quality"][self.lang]

    def theme(self, house: int | None) -> str:
        """The everyday matters of a house; without a birth time no house is claimed."""
        if house is None or not self.timed:
            return self.p("anywhere")
        return transit_phrases()["houses"][house][self.lang]

    def near(self, planet: str) -> str:
        return self.theme(self.chart.planets[planet].house if self.timed else None)

    def ruled(self, house: int) -> str:
        """Where the ruler of a house sits, as everyday matters."""
        return self.near(self.chart.houses[house - 1].lord) if self.timed else self.p("anywhere")

    def about(self, planet: str) -> dict:
        return {"planet": self.planet(planet), "quality": self.quality(planet), "theme": self.near(planet)}

    def daily(self, key: str, planet: str) -> str:
        return self.p(f"daily.{key}", quality=self.quality(planet), theme=self.near(planet))

    def cite(self, source: dict) -> str:
        work = _file("phrases").get(f"works.{source['work']}", {}).get(self.lang, source["work"])
        chapter = str(source.get("chapter", "")).split(" ")[0].strip("(),")
        verses = str(source.get("verses") or "")
        verses = verses if verses[:1].isdigit() else ""
        return f"{work} {self.num(chapter)}" + (f".{self.num(verses)}" if verses else "")

    def para(self, pid: str, sentences: list[str], *, factors=(), records=(), title=None, tendency=False) -> dict:
        """`records`: rule records quoted, for the source tag and the rule ids."""
        tags = list(dict.fromkeys(self.cite(r["source"]) for r in records if r.get("source")))
        source = "; ".join(tags)
        text = " ".join(s.strip() for s in sentences if s)
        if source:  # inside the last sentence, so that the tag is not read as a sentence of its own
            end = text[-1] if text[-1] in ".।!?" else ""
            text = f"{text[: len(text) - len(end)]} ({source}){end}"
        if tendency and pid.startswith("synthesis."):  # K3A: the two-factor rule is the synthesis's
            text += " " + self.p("tendency")
        rule_ids = [r["id"] for r in records] + [i for f in factors for i in f["rule_ids"]]
        return {"type": "paragraph", "id": pid, "title": title, "text": text, "source": source, "tendency": tendency,
                "factors": [f["condition_id"] for f in factors], "rule_ids": list(dict.fromkeys(rule_ids))}  # fmt: skip

    def records(self, factor: dict, limit: int = 2) -> list[dict]:
        return [r for i in factor["rule_ids"][:limit] if (r := library.record(i))]

    def cancelled(self, planet: str) -> bool:
        return any(
            y.id == "neecha_bhanga" and y.status == "present" and y.planets[0] == planet for y in self.chart.yogas
        )

    def weakness(self, cid: str) -> bool:
        parts = cid.split(".")
        if cid.endswith((".combust", ".war.lost", ".strength.mild")):
            return True
        return cid.endswith(".dignity.debilitated") and not self.cancelled(parts[1])

    def beneath(self, blocks: list[dict]) -> list[dict]:
        """K2: the guidance directly under each weakening factor a paragraph names. A chart weakness gets the short
        card (its full one is under the sides to manage); a quoted rule record with a care side gets its own."""
        out, seen = [], set()
        for block in blocks:
            out.append(block)
            if block["type"] != "paragraph":
                continue
            for cid in block["factors"]:
                if cid not in seen and self.weakness(cid):
                    seen.add(cid)
                    facts = {"why": self.sentence({"condition_id": cid, "rule_ids": []})[0], "compact": True,
                             "pointer": self.p("f.weak")}  # fmt: skip
                    out.append(self.make_card([cid], self.lang, facts).model_dump())
            for rule_id in block["rule_ids"]:
                record = library.record(rule_id)
                if rule_id not in seen and record and record.get("polarity") in ("weakening", "care", "mixed"):
                    seen.add(rule_id)
                    out.append(self.card(rule_id, ""))
        return out

    # -- cards
    def card(self, condition_id: str, why: str) -> dict:
        facts = {"why": why} if why else {}
        made = self.make_card([condition_id], self.lang, facts)
        if made.factor_id in self.printed:
            made = self.make_card([condition_id], self.lang, {**facts, "compact": True})
        self.printed.add(made.factor_id)
        return made.model_dump()

    def theme_card(self, theme: str, rule_ids: list[str], what: str, why: str, source: str = "") -> dict:
        """A card for a temperament point the guidance library does not key (classical trait, house support)."""
        t = _by_id("themes")[theme]
        factor_id = f"pers.theme.{theme}"
        compact = factor_id in self.printed
        self.printed.add(factor_id)
        actions = [a[self.lang] for a in t["actions"]]
        return contract.FactorCard(
            factor_id=factor_id, rule_ids=rule_ids, what=what, why=why, source=source,
            daily=t["daily"][self.lang], reduces=t["reduces"][self.lang], actions=actions[:1] if compact else actions,
            improves=t["improves"][self.lang], compact=compact,
            closing=i18n.t("karmaCardPointer", self.lang) if compact else t["closing"][self.lang],
        ).model_dump()  # fmt: skip

    # -- one sentence per chart factor
    def sentence(self, factor: dict) -> tuple[str, list[dict]]:
        """(plain sentences, rule records quoted) for one condition id."""
        cid = factor["condition_id"]
        parts = cid.split(".")[1:]
        head, records = parts[0], []
        if cid.startswith("c.lagna.sign."):
            sign = SIGNS.index(parts[-1])
            return self.p("f.lagna_sign", sign=self.sign(parts[-1]), planet=self.planet(SIGN_LORDS[sign]),
                          quality=self.quality(SIGN_LORDS[sign])), []  # fmt: skip
        if head == "lagna" and parts[1] == "vargottama":
            return self.p("f.lagna_vargottama"), []
        if head == "house" and parts[2] == "lord_in":
            n, placed = int(parts[1]), int(parts[3])
            records = self.records(factor)
            lord = self.chart.houses[n - 1].lord
            lead = self.p("f.lord_in", house=self.num(n), placed=self.num(placed), placed_theme=self.theme(placed),
                          planet=self.planet(lord), quality=self.quality(lord))  # fmt: skip
            return " ".join([lead, *(r["text"][self.lang] for r in records)]), records
        if head == "house" and parts[2] == "aspected_by":
            return self.p("f.aspect", **self.about(parts[3])), []
        if head == "nakshatra":
            return self._star(parts), []
        if head == "yoga":
            if parts[1] == "neecha_bhanga":
                return self.p("f.neecha", **self.about(parts[2])), []
            other = next(y for y in self.chart.yogas if y.id == "parivartana" and parts[2] in y.planets)
            a, b = other.planets[:2]
            return self.p("f.parivartana", a=self.planet(a), b=self.planet(b), theme_a=self.near(a),
                          theme_b=self.near(b)), []  # fmt: skip
        if head == "d9":
            sign = SIGNS.index(parts[-1])
            if parts[1] == "lagna":
                lord = SIGN_LORDS[sign]
                return self.p("f.d9_lagna", sign=self.sign(parts[-1]), planet=self.planet(lord),
                              quality=self.quality(lord)), []  # fmt: skip
            state = dignity(parts[1], sign, None)
            state = {"own": "own", "moolatrikona": "own", "exalted": "exalted", "debilitated": "debilitated"}.get(state)
            if SIGN_LORDS[sign] == parts[1]:
                return self.p("f.d9_own", planet=self.planet(parts[1]), sign=self.sign(parts[-1]),
                              quality=self.quality(parts[1])), []  # fmt: skip
            lead = self.p("f.d9_planet", planet=self.planet(parts[1]), sign=self.sign(parts[-1]),
                          quality=self.quality(parts[1]), lord_quality=self.quality(SIGN_LORDS[sign]))  # fmt: skip
            return f"{lead} {self.p(f'd9.{state}')}" if state else lead, []
        if head == "jaimini":
            if parts[1] == "atmakaraka":
                records = self.records(factor)
                lead = self.p("f.ak", **self.about(parts[2]))
                return " ".join([lead, *(r["text"][self.lang] for r in records)]), records
            if parts[1] == "karakamsha":
                records = self.records(factor)
                lead = self.p("f.karakamsha", sign=self.sign(parts[-1]))
                return f"{lead}: " + " ".join(r["text"][self.lang] for r in records), records
        return self._planet_sentence(head, parts[1:], factor)

    def _star(self, parts: list[str]) -> str:
        who = parts[1]
        x = self.chart.lagna if who == "lagna" else self.chart.planets[who]
        star = {"star": i18n.nakshatra(x.nakshatra, self.lang), "pada": self.num(x.pada)}
        if who != "lagna":
            return self.p("f.moon_star", **star)
        lord = VIMSHOTTARI[x.nakshatra % 9][0]
        return self.p("f.lagna_star", lord=self.planet(lord), quality=self.quality(lord), **star)

    def _planet_sentence(self, planet: str, rest: list[str], factor: dict) -> tuple[str, list[dict]]:
        name, kind = self.planet(planet), rest[0]
        if kind == "strength":
            if rest[1] != "mild":
                return self.p(f"f.strength.{rest[1]}", **self.about(planet)), []
            record = _by_id("strength")["pers.strength.proportion"]
            if self.told_rule:
                return self.p("f.weak_again", **self.about(planet)), [record]
            self.told_rule = True
            return self.p("f.weak_first", **self.about(planet)), [record]
        if kind == "dignity":
            if rest[1] == "debilitated":
                key = "f.neecha" if self.cancelled(planet) else "f.debilitated"
                return self.p(key, **self.about(planet)), []
            return self.p("f.dignity", dignity=i18n.dignity_name(rest[1], self.lang),
                          effect=self.p(f"eff.{rest[1]}"), **self.about(planet)), []  # fmt: skip
        if kind in ("sign", "house"):
            records = self.records(factor)
            said = " ".join(r["text"][self.lang] for r in records)
            if kind == "sign":
                lead = self.p("f.sign", planet=name, sign=self.sign(rest[1]))
                return (f"{lead.rstrip('.।')}: {said}" if said else lead), records
            h = int(rest[1])
            if planet in ("rahu", "ketu") and not records:
                return self.p("f.node", planet=name, house=self.num(h), quality=self.quality(planet)), []
            lead = self.p("f.house", planet=name, house=self.num(h), theme=self.theme(h), quality=self.quality(planet))
            return f"{lead} {said}".strip(), records
        if kind == "avastha":
            record = library.record(f"av.{rest[1]}")  # quoted for its card and source tag
            text = self.p(f"f.avastha.{rest[1]}", state=i18n.name("baladi", rest[1], self.lang), **self.about(planet))
            return text, [record] if record else []
        if kind == "paksha":
            lord = SIGN_LORDS[self.chart.planets["moon"].sign]
            return self.p(f"f.paksha.{rest[1]}", lord_quality=self.quality(lord)), []
        if kind == "combust":
            return self.p("f.combust", **self.about(planet)), []
        if kind == "war":
            advice = _by_id("planets")[f"pers.planet.{planet}"]
            if rest[1] == "won":
                return self.p("f.war_won", planet=name, way=advice["way"][self.lang]), []
            return self.p("f.war_lost", planet=name, risk=advice["risk"][self.lang], way=advice["way"][self.lang]), []
        if kind == "vargottama":
            return self.p("f.vargottama", **self.about(planet)), []
        raise ValueError(f"no sentence for {factor['condition_id']}")

    def joined(self, factors: list[dict]) -> tuple[list[str], list[dict]]:
        texts, records = [], []
        for f in factors:
            if f["condition_id"] in self.said:
                continue
            self.said.add(f["condition_id"])
            text, found = self.sentence(f)
            if text not in texts:  # two conditions may say the same thing (a cancelled debilitation)
                texts.append(text)
            records += found
        return texts, records

    # -- sections
    def found(self, section: str) -> list[dict]:
        return [i for i in self.items if i["section"] == section]

    def sign_item(self, item: dict, kind: str, sign: int, section: str) -> list[dict]:
        """The cited lagna-sign or Moon-sign statement, with its care point as a card."""
        name = "lagna_sign" if kind == "lagna" else "moon_sign"
        record = _by_id(name)[f"pers.{kind}.{SIGNS[sign]}"]
        texts, records = self.joined(item["factors"])
        driver = "moon" if kind == "moon" else SIGN_LORDS[sign]
        out = [self.para(item["trait_id"], [*texts, record["text"][self.lang], self.daily(section, driver)],
                         factors=item["factors"], records=[*records, record], tendency=item["tendency"])]  # fmt: skip
        care = record.get("care")
        if care:
            theme = _by_id("themes")[care["theme"]]
            what = care["text"][self.lang]
            systems = self.cap["track"]["facts"].get("systems", [])
            if theme["answered_by"] in systems:
                system = i18n.t(SYSTEMS[theme["answered_by"]], self.lang)
                what = f"{what} {self.p('contradicted', system=system)}"
            why = self.sentence(item["factors"][0])[0]
            out.append(self.theme_card(care["theme"], [record["id"]], what, why, self.cite(record["source"])))
        return out

    def plain_items(self, section: str) -> list[dict]:
        out = []
        for item in self.found(section):
            texts, records = self.joined(item["factors"])
            key = item["trait_id"] if item["trait_id"] == "karakamsha" else section
            key = "ak" if item["trait_id"] == "atmakaraka" else key
            driver = self.cap_ak if key == "karakamsha" else self.driver(item)
            out.append(self.para(item["trait_id"], [*texts, self.daily(key, driver)],
                                 factors=item["factors"], records=records, tendency=item["tendency"]))  # fmt: skip
        return out

    def driver(self, item: dict) -> str:
        """The planet a paragraph is about: the first one its conditions name, else the Moon."""
        for f in item["factors"]:
            for part in f["condition_id"].split(".")[1:]:
                if part in PLANETS:
                    return part
        if item["trait_id"].startswith("vargottama"):
            return self.chart.houses[0].lord
        return "moon"

    def lagna(self) -> list[dict]:
        out = []
        for item in self.found("lagna"):
            if item["trait_id"] == "lagna.sign":
                out += self.sign_item(item, "lagna", self.chart.lagna.sign, "lagna")
            else:
                texts, records = self.joined(item["factors"])
                daily = self.daily("lord", self.chart.houses[0].lord)
                out.append(self.para(item["trait_id"], [*texts, daily], factors=item["factors"],
                                     records=records, tendency=item["tendency"]))  # fmt: skip
        return out

    def nakshatra(self) -> list[dict]:
        out = []
        for item in self.found("nakshatra"):
            star = self.sentence(item["factors"][0])[0]
            self.said.add(item["factors"][0]["condition_id"])
            out.append(self.para(item["trait_id"], [star], factors=item["factors"]))
        return out

    def moon(self) -> list[dict]:
        out = [self.para("moon.provisional", [self.p("time_moon")])] if "moon" in self.chart.time_sensitive else []
        moon = self.chart.planets["moon"]
        for item in self.found("moon"):
            if item["trait_id"] == "moon.sign":
                out += self.sign_item(item, "moon", moon.sign, "moon")
            elif item["trait_id"] == "moon.nakshatra":
                record = _by_id("nakshatra_work")[f"pers.nak.{moon.nakshatra + 1}"]
                rule = self.records(item["factors"][0])
                self.said.add(item["factors"][0]["condition_id"])
                star = self.sentence(item["factors"][0])[0].rstrip(".।")
                lord = VIMSHOTTARI[moon.nakshatra % 9][0]
                sentences = [f"{star}: " + " ".join(r["text"][self.lang] for r in rule),
                             self.p("nak_work", work=record["text"][self.lang]),
                             self.daily("moon_star", lord)]  # fmt: skip
                out.append(self.para(item["trait_id"], sentences, factors=item["factors"], records=[*rule, record],
                                     tendency=item["tendency"]))  # fmt: skip
            else:
                texts, records = self.joined(item["factors"])
                out.append(self.para(item["trait_id"], [*texts, self.daily("moon_strength", "moon")],
                                     factors=item["factors"],
                                     records=records, tendency=item["tendency"]))  # fmt: skip
        return out

    def special(self) -> list[dict]:
        return self.plain_items("special") or [self.para("special.none", [self.p("none.special")])]

    def d9(self) -> list[dict]:
        return self.plain_items("d9")

    def arudha(self) -> list[dict]:
        out = []
        for item in self.found("arudha"):
            sign_id, house_id = (f["condition_id"] for f in item["factors"][:2])
            house = int(house_id.rsplit(".", 1)[1])
            lead = self.p("f.arudha", sign=self.sign(sign_id.rsplit(".", 1)[1]), house=self.num(house),
                          theme=self.theme(house))  # fmt: skip
            records = [r for f in item["factors"] for r in self.records(f)]
            lord = SIGN_LORDS[SIGNS.index(sign_id.rsplit(".", 1)[1])]
            out.append(self.para(item["trait_id"], [lead, *(r["text"][self.lang] for r in records),
                                 self.daily("arudha", lord)], factors=item["factors"], records=records,
                                 tendency=item["tendency"]))  # fmt: skip
        return out

    def panchang(self) -> list[dict]:
        x = self.chart.panchang
        tithi = x.tithi if x.tithi == 30 else (x.tithi - 1) % 15 + 1
        parts = (("vara", "weekdays", x.vara), ("tithi", "tithis", tithi),
                 ("yoga", "nitya_yogas", x.yoga), ("karana", "karanas", x.karana))  # fmt: skip
        values = {key: i18n.name(group, value, self.lang) for key, group, value in parts}
        paksha = i18n.name("terms", f"{x.paksha}_paksha", self.lang)
        values["tithi"] = f"{paksha} {values['tithi']}"
        return [self.para("panchang", [self.p("panchang", **values)])]

    # -- synthesis
    def _driver(self, key: str, strong: dict) -> str:
        if key == "strengths" and strong:
            return next(iter(strong))
        if key in ("work", "relationship", "learning", "money") and self.timed:
            return self.chart.houses[{"work": 10, "relationship": 7, "learning": 5, "money": 2}[key] - 1].lord
        return {"decision": "mercury", "stress": "moon", "relationship": "venus", "learning": "mercury",
                "money": "jupiter"}.get(key, "moon")  # fmt: skip

    def listed(self, planets) -> dict:
        return {"list": ", ".join(self.planet(p) for p in planets),
                "qualities": ", ".join(self.quality(p) for p in planets)}  # fmt: skip

    def _lead(self, key: str, strengths: dict) -> list[str]:
        if key == "strengths":
            return [self.p("s.strengths", **self.listed(strengths))]
        if key == "work":
            if not self.timed:
                return [self.p("s.thin")]
            lord = self.chart.houses[9].lord
            return [self.p("s.work", planet=self.planet(lord), quality=self.quality(lord))]
        if key == "decision":
            values = {"a": self.near("mercury"), "b": self.near("moon")}
            extra = []
            if strengths:
                extra = [self.p("s.decision.data" if "mild" in strengths.values() else "s.decision.ok", **values)]
            return [self.p("s.decision", **values), *extra]
        if key == "stress":
            moon = strengths.get("moon")
            theme = self.near("moon")
            extra = [] if moon is None else [self.p(f"s.stress.{'strong' if moon == 'strong' else 'care'}",
                                                    theme=self.ruled(6))]  # fmt: skip
            return [self.p("s.stress", theme=theme), *extra]
        if key == "money":
            return [self.p("s.money", a=self.ruled(2), b=self.ruled(11))]
        return [self.p(f"s.{key}", theme=self.ruled(7 if key == "relationship" else 5))]

    def synthesis(self) -> list[dict]:
        out = []
        for key in SYNTHESIS:
            title = self.p(f"t.{key}")
            items = self.found(f"synthesis.{key}")
            if not items:
                text = self.p("s.strengths.none") if key == "strengths" else self.p("s.thin")
                daily = self.daily(key, self._driver(key, {}))
                out.append(self.para(f"synthesis.{key}", [text, daily], title=title, tendency=True))
                continue
            item = items[0]
            strengths = {f["condition_id"].split(".")[1]: f["condition_id"].rsplit(".", 1)[1]
                         for f in item["factors"] if ".strength." in f["condition_id"]}  # fmt: skip
            if key == "strengths":
                texts, records = [], []  # the lead already names them
            else:
                texts, records = self.joined(item["factors"])
            sentences = [*self._lead(key, strengths), *texts, self.daily(key, self._driver(key, strengths))]
            out.append(self.para(item["trait_id"], sentences, factors=item["factors"], records=records, title=title,
                                 tendency=item["tendency"]))  # fmt: skip
        return out

    def manage(self) -> list[dict]:
        """A card for every weakness of the temperament planets and of any other weak planet."""
        wanted = {f["condition_id"]: f for i in self.found("manage") for f in i["factors"]}
        covered = {cid.split(".")[1] for cid in wanted}
        mild = {
            c.split(".")[1]
            for i in self.cap["resilience"]["indicators"]
            if i["value"] == "mild"
            for c in i["condition_ids"]
        }
        facts = Facts(self.chart, self.as_of)
        for row in self.cap["maturity"]:
            p = row["planet"]
            if (row["weak"] or p in mild) and p not in covered:
                x = self.chart.planets[p]
                cid = (
                    f"c.{p}.strength.mild"
                    if self.timed or p in mild
                    else f"c.{p}.combust"
                    if x.combust
                    else f"c.{p}.dignity.debilitated"
                )
                wanted[cid] = {"condition_id": cid, "rule_ids": []}
        # every weakness another section shows in short ("given under the sides to manage") has its full card here
        for p in PLANETS:
            for f in facts.weaknesses(p):
                wanted.setdefault(f["condition_id"], f)
        for p in mild:  # without a birth time the resilience part still names a planet of low strength
            cid = f"c.{p}.strength.mild"
            wanted.setdefault(cid, {"condition_id": cid, "rule_ids": []})
        cards = [self.card(cid, self.sentence(f)[0]) for cid, f in wanted.items()]
        return cards or [self.para("manage.none", [self.p("none.manage")])]

    def forward(self) -> list[dict]:
        item = self.found("forward")[0]
        ids = [f["condition_id"] for f in item["factors"]]
        strong = [i.split(".")[1] for i in ids if i.endswith(".strength.strong")]
        theme = self.near("moon")
        lead = self.p("forward.strong", **self.listed(strong)) if strong else self.p("forward.plain", theme=theme)
        track = self.cap["track"]
        if track["level"] in ("strong", "some"):
            record = self.p("forward.record")
        else:
            record = self.p("forward.build", theme=self.ruled(1))
        return [self.para("forward", [lead, record], factors=item["factors"],
                          tendency=item["tendency"])]  # fmt: skip

    def resilience(self) -> list[dict]:
        r = self.cap["resilience"]
        level = i18n.t(f"karmaResilience{r['level'].title()}", self.lang)
        groups: dict[str, list[str]] = {"good": [], "mid": [], "weak": []}
        cards, factors, no_yoga = [], [], False
        for i in r["indicators"]:
            name, points = i["id"], i["points"]
            factors += [{"condition_id": c, "rule_ids": []} for c in i["condition_ids"]]
            if name == "recovery_yogas" and not i["value"]:
                no_yoga = True
                continue
            label = self.p(f"r.name.{name}")
            if isinstance(i["value"], int) and name != "recovery_yogas":
                label = f"{label} ({self.p('r.points', value=self.num(i['value']))})"
            groups["good" if points > 0 else "weak" if points < 0 else "mid"].append(label)
            if name in RESILIENCE_THEMES and points < 0:
                cards.append(self.theme_card(RESILIENCE_THEMES[name], i["condition_ids"],
                                             self.p("r.care", name=self.p(f"r.name.{name}")),
                                             i18n.t("karmaWhyComputed", self.lang)))  # fmt: skip
        good = groups.pop("good")
        sentences = [self.p("r.summary_good", level=level, list=", ".join(good)) if good
                     else self.p("r.summary", level=level)]  # fmt: skip
        sentences += [self.p(f"r.{key}", list=", ".join(v)) for key, v in groups.items() if v]
        if no_yoga:
            sentences.append(self.p("r.recovery_none", theme=self.ruled(1)))
        return [self.para("resilience.level", sentences, factors=factors), *cards]

    def track(self) -> list[dict]:
        track = self.cap["track"]
        if not track["given"]:
            return [self.para("track.none", [i18n.t("karmaTrackNotGiven", self.lang)])]
        facts, sentences = track["facts"], []
        if "years_in_field" in facts:
            sentences.append(self.p("k.years", value=self.num(facts["years_in_field"])))
        if "past_results" in facts:
            sentences.append(self.p(f"k.results.{facts['past_results']}"))
        if facts.get("systems"):
            names = ", ".join(i18n.t(SYSTEMS[s], self.lang) for s in facts["systems"])
            sentences.append(self.p("k.systems", list=names))
        if "hard_times" in facts:
            sentences.append(self.p(f"k.hard.{facts['hard_times']}"))
        # only a free-text note was given: nothing to report from it
        return [self.para("track", sentences or [i18n.t("karmaTrackNotGiven", self.lang)])]

    def experience(self) -> list[dict]:
        cap, out = self.cap, []
        if not self.timed:
            out.append(self.para("experience.no_time", [self.p("x.no_time")]))
        elif "years_in_field" not in cap["track"]["facts"]:
            out.append(self.para("experience.no_years", [self.p("x.no_years")]))
        else:
            for row in cap["experience"]:
                period = i18n.dasha_label([row["md"], row["ad"]], self.lang)
                values = {"period": period, "years": self.num(row["years_of_practice"])}
                if row["start"] <= self.as_of:
                    text = self.p("x.now", **values)
                else:
                    text = self.p("x.start", when=i18n.month_year(row["start"], self.lang), **values)
                out.append(self.para(f"experience.{row['md']}.{row['ad']}.{row['start']}", [text]))
        phase = cap["naisargika"]
        record = _by_id("strength")["pers.naisargika"]
        text = self.p("x.phase", low=self.num(phase["from_age"]), high=self.num(phase["to_age"]),
                      **self.about(phase["lord"]))  # fmt: skip
        out.append(self.para("experience.naisargika", [text, record["text"][self.lang]],
                             records=[record], title=i18n.t("karmaNaisargikaTitle", self.lang)))  # fmt: skip
        ages = ", ".join(f"{self.planet(r['planet'])} {self.num(r['age'])}" for r in cap["maturity"])
        sentences = [self.p("x.ages", list=ages), i18n.t("karmaMaturityNote", self.lang)]
        sentences += [self.p("x.passed" if r["passed"] else "x.coming", age=self.num(r["age"]),
                             **self.about(r["planet"])) for r in cap["maturity"] if r["weak"]]  # fmt: skip
        out.append(self.para("experience.maturity", sentences, title=i18n.t("karmaMaturityTitle", self.lang)))
        return out


def chapter(chart: Chart, lang: str, as_of: date, track=None, *, make_card=contract.card) -> dict:
    """{"title", "provisional", "sections": [{"id", "heading", "blocks"}]}: the sections of SECTION_IDS, in order,
    each with at least one block. Blocks: paragraph {type, id, title|None, text, source, tendency, factors, rule_ids}
    (`text` already carries the bracketed source and the tendency sentence) and FactorCard dicts (type "factor").
    `track`: TrackRecord-shaped or None. `make_card` raises contract.MissingGuidance for an uncovered weakness."""
    w = _Writer(chart, lang, as_of, build_personality(chart, as_of), build_capacity(chart, as_of, track), make_card)

    def lagna_planets() -> list[dict]:
        empty = [w.para("lagna_planets.none", [w.p("none.lagna_planets", quality=w.quality(chart.houses[0].lord))])]
        return w.plain_items("lagna_planets") or empty

    build = {
        "lagna": w.lagna, "nakshatra": w.nakshatra, "moon": w.moon, "sun_ak": lambda: w.plain_items("sun_ak"),
        "lagna_planets": lagna_planets,
        "special": w.special, "d9": w.d9, "arudha": w.arudha, "panchang": w.panchang, "synthesis": w.synthesis,
        "manage": w.manage, "forward": w.forward, "resilience": w.resilience, "track": w.track,
        "experience": w.experience,
    }  # fmt: skip
    headings = {"resilience": "karmaResilienceTitle", "track": "karmaTrackTitle"}
    sections = []
    for key in SECTION_IDS:
        hidden = key in TIMED_ONLY and not w.timed
        heading = i18n.t(headings[key], lang) if key in headings else w.p(f"h.{key}")
        blocks = [w.para(f"{key}.no_time", [w.p("no_time", part=heading)])] if hidden else build[key]()
        if key != "manage":
            blocks = w.beneath(blocks)
        sections.append({"id": key, "heading": heading, "blocks": blocks})
    return {"title": i18n.t("karmaNatureTitle", lang), "provisional": not w.timed, "sections": sections}


__all__ = ["SECTION_IDS", "chapter"]
