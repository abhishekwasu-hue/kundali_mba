"""S2.1-S2.3, S2.6: the text of one message in the user's language, and its checks.

The skeleton sentences are texts/compose.yaml (reviewed by the owner per kind and language). What an event means and
what to do come from the existing libraries: the classical dasha records (content/rules_classical), the transit
guidance (content/guidance), the factor cards (content/karma, change order 15) and the Tajika phrases of the annual
chart. The short form (WhatsApp, push) uses only the skeleton and a fixed topic vocabulary, so that no health or
partnership detail can reach it."""

import re
from datetime import date, timedelta
from functools import cached_property

from backend import i18n
from backend.app.detailed import rules as detailed
from backend.audience import Filter
from backend.findings.scoring import lord_of
from backend.i18n.inflect import fill
from backend.karma import contract as karma
from backend.karma import textcheck
from backend.narrator import guidance
from backend.narrator.transit_section import phrases as themes
from backend.narrator.wording import rank
from backend.updates import contract, whatsapp
from backend.updates.contract import Block, Event, Message
from backend.updates.events import Frame, birthdays, moon_based
from backend.updates.planner import Slot, month_end
from engine.audience import Audience, reader_of
from engine.constants import SIGN_LORDS
from engine.depth import rules as classical
from engine.depth.config import load_settings
from engine.depth.context import Context
from engine.depth.periods import sub_facts
from engine.detailed.gochara import NODE_PLACES, VEDHA
from engine.detailed.gochara import SOURCE as GOCHARA_SOURCE
from engine.models import Chart
from engine.varshaphal import varshaphal

NATAL_SOURCE = "BPHS ch. 3, 11"  # dignity of a planet and what each house speaks for; the joining of them is ours
OURS = "ours"  # our own advice: it is never put in a classical text's mouth
INTERPRETIVE = ("meaning", "action", "focus", "outline")
# never on WhatsApp, push or in a subject (S2.3): health of body or mind, partnership and children. A library sentence
# is private when its subject says so (record themes, transit topic) or when any of its three languages names one.
PRIVATE_TOPICS = ("health_routine",)
PRIVATE_THEMES = {"health", "marriage", "relationships", "children", "body", "digestion", "love", "recovery", "mind",
                  "emotions", "wellbeing", "heart", "eyes", "joints", "food"}  # fmt: skip
PRIVATE_SUBJECTS = {"marriage_partners", "relationship", "romance", "intimacy_shared", "partner_friction",
                    "partner_distance", "unusual_partners", "partnership", "bond_test", "wisdom_children",
                    "health_debt", "balance_health", "accident_care", "mood", "sensitivity",
                    "home_tension"}  # fmt: skip
_B, _E = "(?<![\u0900-\u097f])", "(?![\u0900-\u097f])"  # a whole Devanagari word
PRIVATE = {
    "en": re.compile(r"\b(health\w*|body|bodily|sleep\w*|illness\w*|disease\w*|medical\w*|medicine\w*|treatment\w*|"
                     r"hospital\w*|doctors?|check-?ups?|recover\w*|aches?|pain\w*|injur\w*|wounds?|accidents?|fever\w*|"
                     r"bile|bilious\w*|phlegm|digesti\w*|stomach\w*|skin|blood|teeth|tooth|eyesight|diet\w*|food|meals?|"
                     r"exercis\w*|yoga|eat|eats|eating|hydrat\w*|breath\w*|drink\w*|alcohol|addict\w*|smoking|fatigue\w*|tired\w*|exhaust\w*|"
                     r"weakness|stamina|vitality|hazards?|surger\w*|death|longevity|stress\w*|strain\w*|tension\w*|"
                     r"worry|worries|worried|worrying|anxi\w+|fears?|fearful|mental\w*|moods?|moody|sadness|grief|"
                     r"gloom\w*|restless\w*|"
                     r"partner\w*|spouse\w*|husbands?|wife|wives|marri\w+|wedding\w*|divorce\w*|separat\w*|widow\w*|"
                     r"relationship\w*|love|loved|romance|romantic|affection\w*|intima\w*|companion\w*|quarrel\w*|"
                     r"child|childless\w*|childbirth|children\w*|sons?|daughters?|kids?|offspring|progeny|pregnan\w+|"
                     r"womb)\b", re.I),
    "mr": re.compile("अंगदुखी|पित्त|कफ|डॉक्टर|व्यायाम|वैद्यकीय|औषध|उपचार|रुग्ण|आरोग्य|तब्येत|प्रकृती|आजार|शरीर|झोप|आहार"
                     "|पाणी प्या|श्वास|व्यसन|थकवा|थकव|थकून|दमछाक|अशक्त|ताण|तणाव|चिंता|भीती|मानसिक|दुःख|उदास|अस्वस्थ|इजा|जखम"
                     "|अपघात|दुखापत|वेदना|डोळ्|त्वचा|रक्त|हृदय|मृत्यू"
                     f"|{_B}(?:ताप|वात|दात|पोट){_E}|पोटा(?:च|ला|त|वर)"
                     "|विवाह|लग्नाच|लग्नाची|जोडीदार|नाते|नाती|नात्या|नातेसंबंध|प्रेम|वैवाहिक|घटस्फोट|दुरावा|भांडण|गर्भ"
                     f"|पती|पत्नी|मुलां|मुलगा|मुलगी|अपत्य|संतती|संतान|{_B}(?:मूल|मुले|बाळ){_E}"),
    "hi": re.compile("बदन-दर्द|पित्त|कफ|डॉक्टर|व्यायाम|चिकित्स|दवा|इलाज|रोगी|स्वास्थ्य|सेहत|तबीयत|बीमारी|रोग|शरीर|नींद|भोजन"
                     "|खान-पान|पानी पि|साँस|थकान|थकावट|थका|थकने|थकाने|तनाव|चिंता|मानसिक|उदास|बेचैन|चोट|घाव|दुर्घटना|दर्द|आँख|आंख"
                     "|दाँत|त्वचा|रक्त|हृदय|मृत्यु|बुखार"
                     f"|{_B}(?:लत|डर|भय|दुख|पेट|खून|वात){_E}"
                     "|विवाह|शादी|जीवनसाथी|रिश्त|प्रेम|वैवाहिक|तलाक|अलगाव|झगड़|गर्भ|पत्नी|बच्च|संतान|पुत्र|बेटे|बेटा"
                     f"|बेटी|{_B}पति{_E}"),
}  # fmt: skip
# the facts of a sub-period that do not depend on the lagna, for an uncertain birth time
MOON_SAFE = {"md", "ad", "md_dignity", "ad_dignity", "ad_house_from_md", "ad_combust"}


def say(key: str, lang: str, /, **values) -> str:
    return fill(contract.text("compose", key, lang), lang, **values)


def is_private(text: str, lang: str) -> bool:
    return bool(PRIVATE[lang].search(text))


def any_private(*texts: dict) -> bool:
    """Whether one of the languages of these library sentences names a private subject."""
    return any(is_private(str(t), lang) for by_lang in texts for lang, t in by_lang.items() if lang in PRIVATE)


def usable(text: str, lang: str) -> bool:
    return bool(text) and not textcheck.problems(text, lang) and not textcheck.PRACTICE_BANNED.search(text)


def cite(source: str, lang: str) -> str:
    return detailed.localise_source(source, lang)


def disclaimer(lang: str) -> str:
    return say("shared.disclaimer", lang)


def _span(e: Event, lang: str) -> str:
    return f"{_day(e.date, lang)} – {_day(e.end, lang)}" if e.end and e.end > e.date else _day(e.date, lang)


def finish_by(day: date, sent: date | None) -> date:
    """The day a to-do line names: `day` when it lies after the day the message goes out, else the end of that month
    (a week later when the month is nearly over). A task is never due on the day it is read."""
    return day if sent is None or day > sent else max(month_end(sent), sent + timedelta(days=7))


def _day(d: date, lang: str) -> str:
    return i18n.fmt_date(d, lang)


class Writer:
    """The blocks of one profile's messages. `seed` keeps the wording of a library choice stable for the profile."""

    def __init__(self, chart: Chart, lang: str, name: str = "", seed: str = "", person: str = "",
                 reader: Audience | None = None) -> None:  # fmt: skip
        """`person`: whose chart it is, named in the message when the account has more than one. `reader`: whom the text
        is for; without it only the age is known."""
        self.reader = reader or reader_of(chart.birth.birth_date, date.today())
        self.fit = Filter(self.reader, lang)
        self.chart, self.lang, self.name, self.seed, self.person = chart, lang, name, seed, person
        self.moon = moon_based(chart)
        self.sent: date | None = None  # the day the message being written goes out

    @cached_property
    def depth(self) -> Context:
        return Context(self.chart, date.today(), load_settings())

    @cached_property
    def frame(self) -> Frame:
        return Frame(self.chart, ())

    # -- building blocks ---------------------------------------------------------------------------------------

    def block(self, part: str, text: str, source: str = "", topics=(), private: bool | None = None,
              heading: str = "") -> Block:  # fmt: skip
        named = bool(set(topics) & set(PRIVATE_TOPICS))
        hidden = part != "disclaimer" and (bool(private) or named or is_private(text, self.lang))
        if source == OURS:
            source = say("shared.ours", self.lang)
        elif source == NATAL_SOURCE:
            source = say("shared.reading_after", self.lang, source=cite(source, self.lang))
        elif source and part != "outline" and not source.endswith(say("shared.reading_after", self.lang, source="")):
            source = cite(source, self.lang)
        return Block(part=part, text=text, source=source, topics=list(topics), private=hidden, heading=heading)

    def _houses(self, houses: list[int]) -> tuple[str, str]:
        """("5 and 8", "thinking ... as well as change ...") in the message's language."""
        lang = self.lang
        joiner = f" {say('shared.and', lang)} "
        return (joiner.join(i18n.num(h, lang) for h in houses),
                f" {say('shared.as_well', lang)} ".join(themes()["houses"][h][lang] for h in houses))  # fmt: skip

    def _theme(self, house: int) -> str:
        return themes()["houses"][house][self.lang]

    def _home(self, planet: str) -> int:
        return self.frame.occupied(planet)[0]

    def _linked(self, planet: str) -> int:
        """The second house the planet brings in: one it rules, else where the lord of its sign sits."""
        home = self._home(planet)
        lord = SIGN_LORDS[self.chart.planets[planet].sign]
        return next((h for h in [*self.frame.ruled(planet), self._home(lord)] if h != home), home)

    def facts(self, planet: str, topics=()) -> list[Block]:
        """Where the planet sits at birth, how it is placed there, and what else it brings with it: the houses it rules,
        or (for the nodes) where the lord of its sign sits."""
        lang = self.lang
        planet = planet or lord_of(self.chart, 1)
        natal = self.chart.planets[planet]
        lord = SIGN_LORDS[natal.sign]
        name, home = i18n.planet(planet, lang), self._home(planet)
        ruled = self.frame.ruled(planet)
        others = [h for h in ruled if h != home]  # a house is not named twice
        if ruled:
            if others:
                numbers, covered = self._houses(others)
                key = "shared.also_rules" if len(others) == 1 else "shared.also_rules_two"
                second = say(key, lang, houses=numbers, themes=covered)
            else:
                second = say("shared.rules_same", lang)
            placed = say(f"shared.dignity_{natal.dignity}", lang)
        else:  # Rahu and Ketu rule no house, and no dignity is claimed for them
            second = say("shared.sign_lord", lang, lord=i18n.planet(lord, lang), house=i18n.num(self._home(lord), lang),
                         theme=self._theme(self._home(lord)))  # fmt: skip
            placed = say("shared.in_sign", lang, sign=i18n.sign(natal.sign, lang))
        text = say("shared.fact", lang, planet=name, placed=placed, house=i18n.num(home, lang), theme=self._theme(home),
                   second=second)  # fmt: skip
        return [self.block("meaning", textcheck.ordinals(text, lang), NATAL_SOURCE, topics)]

    def plain_action(self, planet: str, day: date) -> str:
        """What to do before the change: one task from the house the planet sits in, one from the house it links."""
        planet = planet or lord_of(self.chart, 1)
        home, other = self._home(planet), self._linked(planet)
        key = "shared.plain_action" if home != other else "shared.plain_action_one"
        return say(key, self.lang, date=_day(finish_by(day, self.sent), self.lang), theme=self._theme(home),
                   other=self._theme(other))

    def _support(self, actions: list[tuple[str, bool]], planet: str,
                 key: str = "shared.why_dasha") -> list[tuple[str, bool]]:  # fmt: skip
        """The first action of a weakening factor's card, with the reason it applies to this chart."""
        return [(say(key, self.lang, action=t.rstrip(" .।"), planet=i18n.planet(planet, self.lang),
                     theme=self._theme(self._home(planet))), hidden) for t, hidden in actions[:1]]  # fmt: skip

    def title(self, e: Event) -> str:
        lang = self.lang
        values = {"lord": i18n.planet(e.planet, lang) if e.planet else "", "date": _day(e.date, lang),
                  "sign": "" if e.sign is None else i18n.sign(e.sign, lang)}  # fmt: skip
        key = f"{e.kind}.title"
        if e.kind == "ad_change" and e.level == "mahadasha":
            key += "_maha"
        if e.kind == "station":
            key += f"_{e.motion}"
        return say(key, lang, **values)

    def change(self, e: Event) -> str:
        """What changes and when, with the date span."""
        lang = self.lang
        lord = i18n.planet(e.planet, lang) if e.planet else ""
        sign = "" if e.sign is None else i18n.sign(e.sign, lang)
        day, end = _day(e.date, lang), _day(e.end, lang) if e.end else ""
        values = {"date": day, "end": end, "lord": lord, "sign": sign}
        key = f"{e.kind}.change"
        if e.kind == "ad_change":
            key += "_maha" if e.level == "mahadasha" else ""
            values |= {"maha": i18n.planet(e.maha, lang), "antar": i18n.planet(e.antar, lang)}
        elif e.kind == "pd_change":
            values |= {"antar": i18n.planet(e.antar, lang)}
        elif e.kind == "slow_ingress" and not e.end:
            key += "_open"
        elif e.kind == "natal_hit":
            point = e.point if e.point == "lagna" else i18n.planet(e.point, lang)
            values["point"] = say(f"natal_hit.point_{'lagna' if e.point == 'lagna' else 'planet'}", lang, planet=point)
        elif e.kind in ("sade_sati_phase", "ashtama_shani"):
            if e.edge == "end" or not e.end:
                key += "_end"
            elif e.kind == "sade_sati_phase":
                values["phase"] = say(f"sade_sati_phase.phase_{e.phase}", lang)
        elif e.kind == "station":
            key = f"station.{e.motion}"
        elif e.kind == "birthday":
            values["end"] = _day(_year_after(e.date), lang)
        return say(key, lang, **values)

    def _card(self, ids: list[str]) -> list[tuple[str, bool]]:
        """The guidance of a weakening factor (PROMPT 15): two actions and what improves it, each with whether it is
        private in any language."""
        cards = {}
        for lang in contract.LANGS:
            try:
                card = karma.card(ids, lang, {"source": ""})
            except karma.MissingGuidance:
                return []
            cards[lang] = [*card.actions[:2], card.improves]
        return [(t, any_private({lang: rows[n] for lang, rows in cards.items() if n < len(rows)}))
                for n, t in enumerate(cards[self.lang]) if usable(t, self.lang)]  # fmt: skip

    def _record(self, record: dict, topics, planet: str) -> list[Block]:
        """A classical record: what it means, then what to do; guidance directly under a weakening one."""
        lang = self.lang
        source = detailed.source_line(record)
        themed = bool(set(record.get("themes") or ()) & PRIVATE_THEMES)
        themed = themed or any_private(record["text"], record.get("action") or {})
        text = textcheck.standalone(record["text"][lang], lang)
        out = [self.block("meaning", text, source, topics, themed)] if usable(text, lang) else []
        if not out:
            return []
        card = self._card([record["id"]]) if record.get("polarity") != "good" else []
        actions = self._support(card, planet)
        own = (record.get("action") or {}).get(lang, "")
        if not actions and usable(own, lang):
            actions = [(own, False)]
        return out + [self.block("action", a, OURS, topics, themed or hidden) for a, hidden in actions]

    def _dasha(self, e: Event) -> list[Block]:
        if e.kind == "pd_change":
            found = classical.matching("pratyantar", {"ad": e.antar, "pd": e.planet})
        else:
            facts = sub_facts(self.depth, e.maha, e.antar, e.date, e.end or e.date + timedelta(days=30))
            if self.moon:
                facts = {k: v for k, v in facts.items() if k in MOON_SAFE}
            found = classical.matching("antardasha", facts)
        found = sorted(found, key=lambda r: (-len(r["when"]), rank(self.seed, r["id"])))
        good = next((r for r in found if r.get("polarity") == "good"), None)
        other = next((r for r in found if r.get("polarity") != "good"), None)
        out = []
        for record in (good, other):
            if record:
                out += self._record(record, e.topics, e.planet)
        return out

    def _transit(self, e: Event) -> list[Block]:
        """The place from the Moon by the transit rule, joined with what the sign is for this lagna (or, without a sure
        lagna, with where the planet sits at birth); then the library's text for that place."""
        lang, planet, house = self.lang, e.planet, e.house_from_moon
        record = guidance.record(f"tr.{planet}.h{house}")
        if record is None:
            return []
        places = NODE_PLACES if planet in ("rahu", "ketu") else VEDHA.get(planet, {})
        good = "good" if house in places else "hard"
        other = self._home(planet) if e.moon_based else e.house_from_lagna
        second = say("shared.from_birth" if e.moon_based else "shared.from_lagna", lang,
                     house=i18n.num(other, lang), theme=self._theme(other))  # fmt: skip
        fact = say(f"shared.gochara_{good}", lang, planet=i18n.planet(planet, lang), house=i18n.num(house, lang),
                   second=second)  # fmt: skip
        out = [self.block("meaning", textcheck.ordinals(fact, lang), say("shared.reading_after", lang,
               source=cite(GOCHARA_SOURCE, lang)), e.topics)]  # fmt: skip
        themed = record.get("topic") in PRIVATE_SUBJECTS
        chosen = {}
        for part, field in (("meaning", "alt"), ("action", "actions")):
            text = chosen[field] = guidance.choose(record, field, lang, self.seed)
            if usable(text, lang):
                hidden = themed or any_private(_in_all(record, field, text, lang))
                out.append(self.block(part, text, OURS, e.topics, hidden))
        if house not in places:
            card = [c for c in self._card([f"c.transit.{planet}.unfavourable"]) if c[0] != chosen["actions"]]
            out += [self.block("action", t, OURS, e.topics, themed or hidden)
                    for t, hidden in self._support(card, planet, "shared.why_transit")]  # fmt: skip
        return out

    def _saturn(self, e: Event) -> list[Block]:
        out = self._transit(e)
        if e.kind == "sade_sati_phase":
            found = detailed.phrases("saturn")["rules"]["not_bad"]
            out.insert(0, self.block("meaning", found["text"][self.lang], found["source"], e.topics))
        return out

    def event_blocks(self, e: Event, plain: bool = True) -> list[Block]:
        """`plain`: False when the message already holds the to-do line of this planet's houses."""
        lang = self.lang
        out = [self.block("change", self.change(e), heading=say("shared.change_heading", lang))]
        if e.kind in ("ad_change", "pd_change"):
            found = self.facts(e.planet, e.topics) + self._dasha(e)
        else:
            moving = self._saturn(e) if e.kind in ("sade_sati_phase", "ashtama_shani") else self._transit(e)
            found = moving + self.facts(e.planet, e.topics)
        if plain or not any(b.part == "action" for b in found):
            first_action = next((i for i, b in enumerate(found) if b.part == "action"), len(found))
            found.insert(first_action, self.block("action", self.plain_action(e.planet, e.date), OURS, e.topics))
        found.sort(key=lambda b: b.part != "meaning")  # stable: meaning first, then what to do
        for part in ("meaning", "action"):
            first = next((b for b in found if b.part == part), None)
            if first is None:
                continue
            first.heading = say(f"shared.{part}_heading", lang)
        return out + found

    def birthday_blocks(self, e: Event, later: list[Event]) -> list[Block]:
        """S2.6: the annual chart in brief and a month-by-month outline from the Mudda dasha."""
        lang, said = self.lang, detailed.phrases("varshaphal")
        year = next((y for y in (e.date.year, e.date.year - 1, e.date.year + 1)
                     if y > self.chart.birth.birth_date.year and _starts(self.chart, y, e.date)),
                    e.date.year)  # fmt: skip
        v = varshaphal(self.chart, year)
        out = [self.block("change", self.change(e), heading=say("shared.change_heading", lang))]
        if v.time_dependent or self.moon:
            out.append(self.block("note", say("birthday.no_time", lang)))
        actions: list[tuple[str, bool]] = []
        if not v.time_dependent and not self.moon:
            key = "muntha_good" if v.muntha_house in (1, 2, 3, 5, 9, 10, 11) else "muntha_care"
            found = said["rules"][key]
            text = fill(found["text"][lang], self.lang, house=i18n.num(v.muntha_house, lang),
                                              theme=themes()["houses"][v.muntha_house][lang])  # fmt: skip
            out.append(self.block("meaning", text, found["source"], heading=say("shared.meaning_heading", lang)))
            if key == "muntha_care":
                actions += self._card(["varshaphal.muntha.care"])
        found = said["rules"]["year_lord"]
        planets = themes()["planets"]
        gift = planets.get(v.year_lord, {}).get("gift", said["moon_gift"])[lang]
        text = fill(found["text"][lang], self.lang, planet=i18n.planet(v.year_lord, lang), gift=gift)
        out.append(self.block("meaning", text, found["source"]))
        out += self.facts(v.year_lord)
        own = planets.get(v.year_lord, {}).get("action", {}).get(lang, "")
        actions = self._support(actions, v.year_lord, "shared.why_year")
        actions.insert(0, (self.plain_action(v.year_lord, e.date), False))
        if usable(own, lang):
            actions.insert(1, (own, False))
        out += [self.block("action", t, OURS, private=hidden) for t, hidden in actions]
        out[-len(actions)].heading = say("shared.action_heading", lang)
        first = e.date.replace(day=1)
        for k in range(12):
            month = (first + timedelta(days=31 * k + 3)).replace(day=1)
            middle = max(month + timedelta(days=14), e.date)
            period = next((d for d in v.mudda if d.start <= middle < d.end), v.mudda[-1])
            gift = planets.get(period.lord, {}).get("gift", said["moon_gift"])[lang]
            house = self._home(period.lord)
            other = self._linked(period.lord)
            text = say("birthday.outline", lang, month=i18n.month_year(month, lang),
                       planet=i18n.planet(period.lord, lang), gift=gift, house=i18n.num(house, lang),
                       theme=self._theme(house), other=self._theme(other))  # fmt: skip
            if changes := [x for x in later if month <= x.date <= month_end(month) and x.kind != "birthday"]:
                top = max(changes, key=lambda x: x.importance)
                what = i18n.planet(top.planet or period.lord, lang)
                more = say("birthday.outline_more", lang, date=_day(top.date, lang), planet=what)
                text = f"{text.rstrip(' .।')}, {more}"
            text = textcheck.ordinals(text, lang)
            source = say("shared.ours_after", lang, source=cite("Tajika Neelakanthi (year lord)", lang))
            out.append(Block(part="outline", text=text, source=source, private=is_private(text, lang),
                             heading="" if k else say("birthday.outline_heading", lang)))  # fmt: skip
        return out

    def _focus(self, planet: str, topics) -> str:
        lang = self.lang
        planet = planet or lord_of(self.chart, 1)
        home, other = self._home(planet), self._linked(planet)
        names = [say(f"shared.topic_{t}", lang) for t in topics if t not in PRIVATE_TOPICS][:2]
        joined = f" {say('shared.and', lang)} ".join(names) or say("shared.topic_none", lang)
        text = say("shared.focus", lang, planet=i18n.planet(planet, lang), house=i18n.num(home, lang), topics=joined,
                   theme=self._theme(other))  # fmt: skip
        return textcheck.ordinals(text, lang)

    def digest_blocks(self, month: date, events: list[Event]) -> list[Block]:
        """S2.5: the month's sub-periods and transits, and what to focus on."""
        lang = self.lang
        name = i18n.month_year(month, lang)
        inside = sorted((e for e in events if month <= e.date <= month_end(month)), key=lambda e: (e.date, e.key))
        lead = say("monthly_digest.change" if inside else "monthly_digest.quiet", lang, month=name)
        out = [self.block("change", lead, heading=say("shared.change_heading", lang))]
        running = None if self.chart.time_dependent else next(
            ((m, a) for m in self.chart.timeline for a in m.children if a.start <= month < a.end), None)  # fmt: skip
        if running:
            m, a = running
            out.append(self.block("change", say("monthly_digest.running", lang, maha=i18n.planet(m.lord, lang),
                                                antar=i18n.planet(a.lord, lang), end=_day(a.end, lang))))  # fmt: skip
        out += [self.block("change", self.change(e), topics=e.topics) for e in inside]
        top = max(inside, key=lambda e: e.importance, default=None)
        topics = top.topics if top else []
        planet = top.planet if top and top.planet else (running[1].lord if running else "")
        out.append(self.block("focus", self._focus(planet, topics), OURS, topics,
                              heading=say("monthly_digest.focus_heading", lang)))  # fmt: skip
        actions = [b for b in self.event_blocks(top) if b.part == "action"] if top else []
        if actions:
            out.append(actions[0].model_copy(update={"heading": say("shared.action_heading", lang)}))
        else:
            out.append(self.block("action", self.plain_action(planet, month_end(month)), OURS))
        return out

    def _suited(self, blocks: list[Block]) -> list[Block]:
        """The blocks for this reader. What is left out gives its heading to the next block of its part; an action or a
        month with nothing left gets the advice of the reader's stage."""
        out: list[Block] = []
        heading: dict[str, str] = {}
        for b in blocks:
            if b.part in INTERPRETIVE:
                text, source = self.fit.clean(b.text, reading=b.part != "action"), b.source
                if text != b.text and textcheck.too_short(text, self.lang):
                    text = ""  # only a stump is left
                if not text and (b.part == "outline" or not any(x.part == b.part for x in out)):
                    text, source = self.fit.advice(), say("shared.ours", self.lang)
                if text != b.text:
                    b = b.model_copy(update={"text": text, "source": source,
                                             "private": b.private or is_private(text, self.lang)})  # fmt: skip
                if not text:
                    heading.setdefault(b.part, b.heading)
                    continue
                if not b.heading and heading.pop(b.part, ""):
                    b = b.model_copy(update={"heading": say(f"shared.{b.part}_heading", self.lang)})
            out.append(b)
        return out

    # -- the message -------------------------------------------------------------------------------------------

    def said(self, planet: str, day: date, e: Event | None = None) -> tuple[str, str]:
        """The meaning and the action that may go to WhatsApp and push (S2.3), each with its source. They come from a
        closed set only, the "short.*" lines of texts/compose.yaml filled with a planet, a date and one of its twelve
        neutral house phrases: never a library sentence, nor a house's full subject."""
        lang = self.lang
        planet = planet or lord_of(self.chart, 1)
        name = i18n.planet(planet, lang)

        def theme(house: int) -> str:
            return self.fit.terms(say(f"short.theme_{house}", lang))

        if e is not None and e.sign is not None:  # a transit: the place from the Moon by the transit rule
            places = NODE_PLACES if planet in ("rahu", "ketu") else VEDHA.get(planet, {})
            key = "short.transit_good" if e.house_from_moon in places else "short.transit_hard"
            touched = e.house_from_moon if e.moon_based else e.house_from_lagna
            source = cite(GOCHARA_SOURCE, lang)
        else:
            key, touched, source = "short.natal", self._home(planet), cite(NATAL_SOURCE, lang)
        meaning = say(key, lang, planet=name, theme=theme(touched))
        action = say("short.action", lang, date=_day(finish_by(day, self.sent), lang), theme=theme(self._home(planet)))
        return (f"{meaning} ({say('shared.reading_after', lang, source=source)})",
                f"{action} ({say('shared.ours', lang)})")  # fmt: skip

    def message(self, slot: Slot, events: list[Event], message_id: str) -> Message:
        """`events`: every event detected for the profile, for the digest and the birthday outline."""
        lang, kind = self.lang, slot.kind
        self.sent = slot.send_on
        month = slot.send_on.replace(day=1)
        blocks: list[Block] = []
        if self.person:
            whose = say("shared.whose", lang, name=self.person)
            blocks.append(Block(part="note", text=whose))
        if kind == "birthday":
            birthday = next(e for e in slot.events if e.kind == "birthday")
            blocks += self.birthday_blocks(birthday, events)
        if slot.digest:
            blocks += self.digest_blocks(month, events)
        planned: set[str] = set()  # planets whose to-do line is in the message
        for e in slot.events:
            if e.kind != "birthday":
                blocks += self.event_blocks(e, plain=e.planet not in planned)
                planned.add(e.planet)
        lead = slot.events[0] if slot.events else None
        moon = self.moon or any(e.moon_based for e in slot.events)
        note = say("shared.moon_note" if moon else "shared.lagna_note", lang)
        if moon:
            blocks.append(self.block("note", note))
        if self.chart.birth.time_accuracy == "approximate_15min" and any(e.kind == "ad_change" for e in slot.events):
            blocks.append(self.block("note", say("shared.date_note", lang)))
        blocks.append(self.block("disclaimer", disclaimer(lang)))
        blocks = self._suited(blocks)
        blocks = [b for i, b in enumerate(blocks) if (b.part, b.text) not in {(x.part, x.text) for x in blocks[:i]}]

        if kind == "monthly_digest":
            title = say("monthly_digest.title", lang, month=i18n.month_year(month, lang))
        else:
            title = say("birthday.title", lang) if kind == "birthday" else self.title(lead)
        if self.person:
            title = f"{self.person}: {title}"
        link_path = f"/updates/{message_id}"
        link = contract.app_link(link_path)
        if lead and lead.kind != "birthday":
            meaning, action = self.said(lead.planet, lead.date, lead)
        else:
            meaning, action = self.said("", lead.date if lead else month_end(month))
        if kind == "monthly_digest":
            first = say("monthly_digest.change", lang, month=i18n.month_year(month, lang))
        else:
            first = self.change(lead)
        if self.person:
            first = f"{say('shared.whose', lang, name=self.person)} {first}"
        more = say("shared.more", lang, n=i18n.num(len(slot.events) - 1, lang)) if len(slot.events) > 1 else ""
        tail = [say("shared.link", lang, link=link), disclaimer(lang)]
        parts = [first, meaning, action, more, note if moon else ""]
        for drop in (action, more, meaning):
            if len(" ".join([*filter(None, parts), *tail])) <= contract.config()["messages"]["short_max_chars"]:
                break
            parts = [p for p in parts if p != drop]
        short = " ".join([*filter(None, parts), *tail])

        lead_kinds = [kind] if slot.digest or kind == "birthday" else []
        kinds = list(dict.fromkeys(lead_kinds + [e.kind for e in slot.events]))
        if slot.digest and "monthly_digest" not in kinds:
            kinds.append("monthly_digest")
        # The digest and the birthday go by email and in the app (S2.5, S2.6). Changes merged into them still reach
        # WhatsApp, by the template of the most important one.
        told = next((e for e in slot.events if e.kind != "birthday"), None)
        whatsapp: dict[str, str] = {}
        if told:
            meant, todo = self.said(told.planet, told.date, told)
            whatsapp = {"name": self.person or self.name or "-", "dates": _span(told, lang),
                        "lord": i18n.planet(told.planet, lang), "meaning": meant, "action": todo,
                        "note": say("shared.moon_note" if self.moon or told.moon_based else "shared.lagna_note", lang),
                        "link": link}  # fmt: skip
        return Message(
            kind=kind, lang=lang, send_on=slot.send_on, events=slot.events,
            templates=sorted(f"update_{k}" for k in kinds), person=self.person,
            title=title, short=short[: contract.config()["messages"]["short_max_chars"]], blocks=blocks,
            whatsapp_template=f"update_{told.kind}" if told else "", whatsapp_vars=whatsapp, pdf=kind == "birthday",
            importance=max((e.importance for e in slot.events), default=0.0), link_path=link_path,
        )  # fmt: skip


def _in_all(record: dict, field: str, text: str, lang: str) -> dict:
    """The library sentence `text` in every language it is written in (the lists run in step)."""
    table = record.get(field) or {}
    n = next((i for i, t in enumerate(table.get(lang) or []) if str(t).strip() == text), None)
    return {x: rows[n] for x, rows in table.items() if n is not None and n < len(rows)}


def _year_after(day: date) -> date:
    try:
        return day.replace(year=day.year + 1) - timedelta(days=1)
    except ValueError:  # 29 February
        return day.replace(year=day.year + 1, day=28)


def _starts(chart: Chart, year: int, day: date) -> bool:
    return any(d == day for d, y in birthdays(chart, day, day) if y == year)


def validate(message: Message) -> list[str]:
    """S2.1, S8.4: every problem of one message. An empty list means it may go out."""
    lang, out = message.lang, []

    def bare_of(text: str) -> str:  # the person's name may be in another script: check a stand-in word instead
        return text.replace(message.person, "Asha" if lang == "en" else "आशा") if message.person else text

    for n, b in enumerate(message.blocks):
        where = f"block {n} ({b.part})"
        if b.part in INTERPRETIVE and not b.source:
            out.append(f"{where}: no source")
        if b.part != "disclaimer":
            out += [f"{where}: {p}" for p in textcheck.problems(bare_of(b.text), lang)]
        if textcheck.PRACTICE_BANNED.search(b.text) and b.part != "disclaimer":
            out.append(f"{where}: remedy or guarantee wording")
    if not message.blocks or message.blocks[-1].text != disclaimer(lang):
        out.append("no disclaimer at the end")
    if len(message.short) > contract.config()["messages"]["short_max_chars"]:
        out.append("short: too long")
    if not message.short.endswith(disclaimer(lang)):
        out.append("short: no disclaimer")
    bare = re.sub(r"\S*/updates/\S*", "", message.short.removesuffix(disclaimer(lang)))
    out += [f"short: {p}" for p in textcheck.problems(bare_of(bare), lang)]
    said = [(k, message.whatsapp_vars.get(k, "")) for k in ("meaning", "action", "note")]
    for where, text in (("title", message.title), ("short", bare), *said):
        if is_private(bare_of(text), lang):
            out.append(f"{where}: private detail")
    if name := message.whatsapp_template:  # Meta refuses a body over 1024 characters
        body = whatsapp.templates()[name]["body"][lang]
        for n, key in enumerate(whatsapp.templates()[name]["variables"], 1):
            body = body.replace(f"{{{{{n}}}}}", message.whatsapp_vars.get(key, ""))
        if len(body) > 1024:
            out.append("whatsapp: too long")
    return out
