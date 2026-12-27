"""K3A: the personality chapter, followed by resilience, track record and the experience curve (change order 15).

`chapter()` turns engine.karma.personality() and capacity() into blocks both report formats can print. All wording
comes from content/rules_personality, the cited rule records and the guidance library (cards)."""

from datetime import date
from functools import lru_cache

import yaml

from backend import i18n
from backend.karma import contract, library
from engine.constants import SIGNS
from engine.karma import capacity as build_capacity
from engine.karma import personality as build_personality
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

    # -- small helpers
    def p(self, key: str, **values) -> str:
        return _file("phrases")[key][self.lang].format(**values)

    def num(self, value) -> str:
        return i18n.num(value, self.lang)

    def planet(self, p: str) -> str:
        return i18n.planet(p, self.lang)

    def sign(self, name: str) -> str:
        return i18n.sign(SIGNS.index(name), self.lang)

    def quality(self, p: str) -> str:
        return _by_id("planets")[f"pers.planet.{p}"]["quality"][self.lang]

    def topic(self, house: int) -> str:
        return i18n.house(house, self.lang)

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
        if source:
            text += f" ({source})"
        if tendency:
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
            return self.p("f.lagna_sign", sign=self.sign(parts[-1])), []
        if head == "lagna" and parts[1] == "vargottama":
            return self.p("f.lagna_vargottama"), []
        if head == "house" and parts[2] == "lord_in":
            n, placed = int(parts[1]), int(parts[3])
            records = self.records(factor)
            lead = self.p("f.lord_in", house=self.num(n), topic=self.topic(n), placed=self.num(placed),
                          placed_topic=self.topic(placed))  # fmt: skip
            return " ".join([lead, *(r["text"][self.lang] for r in records)]), records
        if head == "house" and parts[2] == "aspected_by":
            return self.p("f.aspect", planet=self.planet(parts[3])), []
        if head == "nakshatra":
            return self._star(parts), []
        if head == "yoga":
            if parts[1] == "neecha_bhanga":
                return self.p("f.neecha", planet=self.planet(parts[2])), []
            other = next(y for y in self.chart.yogas if y.id == "parivartana" and parts[2] in y.planets)
            a, b = (self.planet(x) for x in other.planets[:2])
            return self.p("f.parivartana", a=a, b=b), []
        if head == "d9":
            sign = SIGNS.index(parts[-1])
            if parts[1] == "lagna":
                return self.p("f.d9_lagna", sign=self.sign(parts[-1])), []
            state = dignity(parts[1], sign, None)
            state = {"own": "own", "moolatrikona": "own", "exalted": "exalted", "debilitated": "debilitated"}.get(
                state, "plain"
            )
            lead = self.p("f.d9_planet", planet=self.planet(parts[1]), sign=self.sign(parts[-1]))
            return f"{lead} {self.p(f'd9.{state}')}", []
        if head == "jaimini":
            if parts[1] == "atmakaraka":
                records = self.records(factor)
                lead = self.p("f.ak", planet=self.planet(parts[2]))
                return " ".join([lead, *(r["text"][self.lang] for r in records)]), records
            if parts[1] == "karakamsha":
                records = self.records(factor)
                lead = self.p("f.karakamsha", sign=self.sign(parts[-1]))
                return " ".join([lead, *(r["text"][self.lang] for r in records)]), records
        return self._planet_sentence(head, parts[1:], factor)

    def _star(self, parts: list[str]) -> str:
        who = parts[1]
        x = self.chart.lagna if who == "lagna" else self.chart.planets[who]
        key = "f.lagna_star" if who == "lagna" else "f.moon_star"
        return self.p(key, star=i18n.nakshatra(x.nakshatra, self.lang), pada=self.num(x.pada))

    def _planet_sentence(self, planet: str, rest: list[str], factor: dict) -> tuple[str, list[dict]]:
        name, kind = self.planet(planet), rest[0]
        if kind == "strength":
            if rest[1] == "mild":
                weak = i18n.t("karmaWeakPlanet", self.lang).format(planet=name)
                record = _by_id("strength")["pers.strength.proportion"]
                return weak, [record]
            return self.p(f"f.strength.{rest[1]}", planet=name), []
        if kind == "dignity":
            if rest[1] == "debilitated":
                if self.cancelled(planet):
                    return self.p("f.neecha", planet=name), []
                return self.p("f.debilitated", planet=name), []
            return self.p("f.dignity", planet=name, dignity=i18n.dignity_name(rest[1], self.lang),
                          effect=self.p(f"eff.{rest[1]}")), []  # fmt: skip
        if kind in ("sign", "house"):
            records = self.records(factor)
            if kind == "sign":
                lead = self.p("f.sign", planet=name, sign=self.sign(rest[1]))
            else:
                h = int(rest[1])
                if planet in ("rahu", "ketu") and not records:
                    return self.p("f.node", planet=name, house=self.num(h), quality=self.quality(planet)), []
                lead = self.p("f.house", planet=name, house=self.num(h), topic=self.topic(h))
            return " ".join([lead, *(r["text"][self.lang] for r in records)]), records
        if kind == "avastha":
            record = library.record(f"av.{rest[1]}")
            lead = self.p("f.avastha", planet=name, state=i18n.name("baladi", rest[1], self.lang))
            return f"{lead} {record['text'][self.lang]}" if record else lead, [record] if record else []
        if kind == "paksha":
            return self.p(f"f.paksha.{rest[1]}"), []
        if kind == "combust":
            return self.p("f.combust", planet=name), []
        if kind == "war":
            advice = _by_id("planets")[f"pers.planet.{planet}"]
            if rest[1] == "won":
                return self.p("f.war_won", planet=name, way=advice["way"][self.lang]), []
            return self.p("f.war_lost", planet=name, risk=advice["risk"][self.lang], way=advice["way"][self.lang]), []
        if kind == "vargottama":
            return self.p("f.vargottama", planet=name), []
        raise ValueError(f"no sentence for {factor['condition_id']}")

    def joined(self, factors: list[dict]) -> tuple[list[str], list[dict]]:
        texts, records = [], []
        for f in factors:
            text, found = self.sentence(f)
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
        out = [self.para(item["trait_id"], [*texts, record["text"][self.lang], self.p(f"daily.{section}")],
                         factors=item["factors"], records=[*records, record], tendency=item["tendency"])]  # fmt: skip
        care = record.get("care")
        if care:
            theme = _by_id("themes")[care["theme"]]
            why = self.cite(record["source"])
            what = care["text"][self.lang]
            systems = self.cap["track"]["facts"].get("systems", [])
            if theme["answered_by"] in systems:
                system = i18n.t(SYSTEMS[theme["answered_by"]], self.lang)
                what = f"{what} {self.p('contradicted', system=system)}"
            why = " ".join([self.sentence(item["factors"][0])[0], f"({why})"])
            out.append(self.theme_card(care["theme"], [record["id"]], what, why, self.cite(record["source"])))
        return out

    def plain_items(self, section: str) -> list[dict]:
        out = []
        for item in self.found(section):
            texts, records = self.joined(item["factors"])
            out.append(self.para(item["trait_id"], [*texts, self.p(f"daily.{section}")], factors=item["factors"],
                                 records=records, tendency=item["tendency"]))  # fmt: skip
        return out

    def lagna(self) -> list[dict]:
        out = []
        for item in self.found("lagna"):
            if item["trait_id"] == "lagna.sign":
                out += self.sign_item(item, "lagna", self.chart.lagna.sign, "lagna")
            else:
                texts, records = self.joined(item["factors"])
                lead = self.p("f.lagna_lord", planet=self.planet(self.chart.houses[0].lord))
                out.append(self.para(item["trait_id"], [lead, *texts, self.p("daily.lagna")], factors=item["factors"],
                                     records=records, tendency=item["tendency"]))  # fmt: skip
        return out

    def nakshatra(self) -> list[dict]:
        out = []
        for item in self.found("nakshatra"):
            star = self.sentence(item["factors"][0])[0]
            out.append(self.para(item["trait_id"], [star, self.p("lagna_star_note")], factors=item["factors"]))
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
                sentences = [self.sentence(item["factors"][0])[0], *(r["text"][self.lang] for r in rule),
                             self.p("nak_work", work=record["text"][self.lang]), self.p("daily.moon")]  # fmt: skip
                out.append(self.para(item["trait_id"], sentences, factors=item["factors"], records=[*rule, record],
                                     tendency=item["tendency"]))  # fmt: skip
            else:
                texts, records = self.joined(item["factors"])
                out.append(self.para(item["trait_id"], [*texts, self.p("daily.moon")], factors=item["factors"],
                                     records=records, tendency=item["tendency"]))  # fmt: skip
        return out

    def special(self) -> list[dict]:
        return self.plain_items("special") or [self.para("special.none", [self.p("none.special")])]

    def d9(self) -> list[dict]:
        out = self.plain_items("d9")
        return [*out, self.para("d9.note", [self.p("d9.note")])]

    def arudha(self) -> list[dict]:
        out = []
        for item in self.found("arudha"):
            sign_id, house_id = (f["condition_id"] for f in item["factors"][:2])
            lead = self.p("f.arudha", sign=self.sign(sign_id.rsplit(".", 1)[1]),
                          house=self.num(house_id.rsplit(".", 1)[1]))  # fmt: skip
            records = [r for f in item["factors"] for r in self.records(f)]
            out.append(self.para(item["trait_id"], [lead, *(r["text"][self.lang] for r in records),
                                 self.p("daily.arudha")], factors=item["factors"], records=records,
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
    def _lead(self, key: str, item: dict) -> list[str]:
        ctx_strength = {f["condition_id"].split(".")[1]: f["condition_id"].rsplit(".", 1)[1]
                        for f in item["factors"] if ".strength." in f["condition_id"]}  # fmt: skip
        if key == "strengths":
            names = ", ".join(f"{self.planet(p)} ({self.quality(p)})" for p in ctx_strength)
            return [self.p("s.strengths", list=names)]
        if key == "work":
            if not self.timed:
                return [self.p("s.thin")]
            lord = self.chart.houses[9].lord
            return [self.p("s.work", planet=self.planet(lord), quality=self.quality(lord))]
        if key == "decision":
            extra = (
                []
                if not ctx_strength
                else [self.p("s.decision.data" if "mild" in ctx_strength.values() else "s.decision.ok")]
            )
            return [self.p("s.decision"), *extra]
        if key == "stress":
            moon = ctx_strength.get("moon")
            extra = [] if moon is None else [self.p("s.stress.strong" if moon == "strong" else "s.stress.care")]
            return [self.p("s.stress"), *extra]
        return [self.p(f"s.{key}")]

    def synthesis(self) -> list[dict]:
        out = []
        for key in SYNTHESIS:
            title = self.p(f"t.{key}")
            items = self.found(f"synthesis.{key}")
            if not items:
                text = self.p("s.strengths.none") if key == "strengths" else self.p("s.thin")
                out.append(self.para(f"synthesis.{key}", [text, self.p(f"daily.{key}")], title=title, tendency=True))
                continue
            item = items[0]
            texts, records = self.joined(item["factors"])
            if key == "strengths":
                texts = []  # the lead already names them
            sentences = [*self._lead(key, item), *texts, self.p(f"daily.{key}")]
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
        cards = [self.card(cid, self.sentence(f)[0]) for cid, f in wanted.items()]
        return cards or [self.para("manage.none", [self.p("none.manage")])]

    def forward(self) -> list[dict]:
        item = self.found("forward")[0]
        ids = [f["condition_id"] for f in item["factors"]]
        strong = [i.split(".")[1] for i in ids if i.endswith(".strength.strong")]
        names = ", ".join(f"{self.planet(p)} ({self.quality(p)})" for p in strong)
        lead = self.p("forward.strong", list=names) if strong else self.p("forward.plain")
        track = self.cap["track"]
        record = self.p("forward.record" if track["level"] in ("strong", "some") else "forward.build")
        return [self.para("forward", [lead, record, self.p("forward.close")], factors=item["factors"],
                          tendency=item["tendency"])]  # fmt: skip

    def resilience(self) -> list[dict]:
        r = self.cap["resilience"]
        level = i18n.t(f"karmaResilience{r['level'].title()}", self.lang)
        out = [self.para("resilience.level", [self.p("r.level", level=level), self.p("r.daily")])]
        for i in r["indicators"]:
            name, points = i["id"], i["points"]
            key = f"r.{name}"
            if name == "recovery_yogas" and not i["value"]:
                key = "r.recovery_none"
            if name in ("lagna_lord", "moon", "atmakaraka"):
                view = self.p(f"pview.{i['value']}")
            else:
                view = self.p("view.good" if points > 0 else "view.weak" if points < 0 else "view.mid")
            value = self.num(i["value"]) if isinstance(i["value"], int) else ""
            text = self.p(key, value=value, view=view)
            extra = []
            if i["value"] == "mild":
                planet = i["condition_ids"][0].split(".")[1]
                extra = [i18n.t("karmaWeakPlanet", self.lang).format(planet=self.planet(planet))]
            factors = [{"condition_id": c, "rule_ids": []} for c in i["condition_ids"]]
            out.append(self.para(f"resilience.{name}", [text, *extra], factors=factors))
            if name in RESILIENCE_THEMES and points < 0:
                out.append(self.theme_card(RESILIENCE_THEMES[name], i["condition_ids"], text,
                                           i18n.t("karmaWhyComputed", self.lang)))  # fmt: skip
        return out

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
        text = self.p("x.phase", planet=self.planet(phase["lord"]), low=self.num(phase["from_age"]),
                      high=self.num(phase["to_age"]))  # fmt: skip
        out.append(self.para("experience.naisargika", [text, record["text"][self.lang], self.p("x.phase.daily")],
                             records=[record], title=i18n.t("karmaNaisargikaTitle", self.lang)))  # fmt: skip
        ages = ", ".join(f"{self.planet(r['planet'])} {self.num(r['age'])}" for r in cap["maturity"])
        sentences = [self.p("x.ages", list=ages), i18n.t("karmaMaturityNote", self.lang)]
        sentences += [self.p("x.passed" if r["passed"] else "x.coming", planet=self.planet(r["planet"]),
                             age=self.num(r["age"])) for r in cap["maturity"] if r["weak"]]  # fmt: skip
        out.append(self.para("experience.maturity", sentences, title=i18n.t("karmaMaturityTitle", self.lang)))
        return out


def chapter(chart: Chart, lang: str, as_of: date, track=None, *, make_card=contract.card) -> dict:
    """{"title", "provisional", "sections": [{"id", "heading", "blocks"}]}: the sections of SECTION_IDS, in order,
    each with at least one block. Blocks: paragraph {type, id, title|None, text, source, tendency, factors, rule_ids}
    (`text` already carries the bracketed source and the tendency sentence) and FactorCard dicts (type "factor").
    `track`: TrackRecord-shaped or None. `make_card` raises contract.MissingGuidance for an uncovered weakness."""
    w = _Writer(chart, lang, as_of, build_personality(chart, as_of), build_capacity(chart, as_of, track), make_card)

    def lagna_planets() -> list[dict]:
        return w.plain_items("lagna_planets") or [w.para("lagna_planets.none", [w.p("none.lagna_planets")])]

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
        blocks = [w.para(f"{key}.no_time", [w.p("no_time")])] if hidden else build[key]()
        heading = i18n.t(headings[key], lang) if key in headings else w.p(f"h.{key}")
        if key != "manage":
            blocks = w.beneath(blocks)
        sections.append({"id": key, "heading": heading, "blocks": blocks})
    return {"title": i18n.t("karmaNatureTitle", lang), "provisional": not w.timed, "sections": sections}


__all__ = ["SECTION_IDS", "chapter"]
