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
from backend.findings.scoring import lord_of
from backend.karma import contract as karma
from backend.karma import textcheck
from backend.narrator import guidance
from backend.narrator.transit_section import phrases as themes
from backend.narrator.wording import rank
from backend.updates import contract, whatsapp
from backend.updates.contract import Block, Event, Message
from backend.updates.events import Frame, birthdays, moon_based
from backend.updates.planner import Slot, month_end
from engine.depth import rules as classical
from engine.depth.config import load_settings
from engine.depth.context import Context
from engine.depth.periods import sub_facts
from engine.detailed.gochara import NODE_PLACES, VEDHA
from engine.detailed.gochara import SOURCE as GOCHARA_SOURCE
from engine.models import Chart
from engine.varshaphal import varshaphal

HOUSE_SOURCE = "BPHS ch. 11"  # what each house speaks for
OURS = "ours"  # our own advice: it is never put in a classical text's mouth
INTERPRETIVE = ("meaning", "action", "focus", "outline")
# never on WhatsApp, push or in a subject (S2.3): the topic that is left out, and words that mark a private block
PRIVATE_TOPICS = ("health_routine",)
PRIVATE_THEMES = {"health", "marriage", "relationships", "children", "body", "digestion", "love", "recovery"}
PRIVATE = {
    "en": re.compile(r"\b(health|body|sleep|illness|disease|medical|partner\w*|spouse|marri\w+|relationship\w*|love|"
                     r"romance|children|pregnan\w+|husband|wife|check-?ups?|doctor|aches?|bilious|diet|exercise|anxiety|"
                     r"stress|surgery|injur\w+)\b", re.I),
    "mr": re.compile("अंगदुखी|पित्त|डॉक्टर|व्यायाम|वैद्यकीय तपासणी|आरोग्य|तब्येत|आजार|शरीर|झोप|विवाह"
                     "|जोडीदार|नाते|नात्या|नातेसंबंध|प्रेम|वैवाहिक|गर्भ|पती|पत्नी|मुलां"),
    "hi": re.compile("बदन-दर्द|पित्त|डॉक्टर|व्यायाम|स्वास्थ्य|सेहत|बीमारी|रोग|शरीर|नींद"
                     "|विवाह|शादी|जीवनसाथी|रिश्त|प्रेम|वैवाहिक|गर्भ|पत्नी|बच्चों"),
}  # fmt: skip
# the facts of a sub-period that do not depend on the lagna, for an uncertain birth time
MOON_SAFE = {"md", "ad", "md_dignity", "ad_dignity", "ad_house_from_md", "ad_combust"}


def say(key: str, lang: str, /, **values) -> str:
    return contract.text("compose", key, lang).format(**values)


def is_private(text: str, lang: str) -> bool:
    return bool(PRIVATE[lang].search(text))


def usable(text: str, lang: str) -> bool:
    return bool(text) and not textcheck.problems(text, lang) and not textcheck.PRACTICE_BANNED.search(text)


def cite(source: str, lang: str) -> str:
    return detailed.localise_source(source, lang)


def disclaimer(lang: str) -> str:
    return say("shared.disclaimer", lang)


def _span(e: Event, lang: str) -> str:
    return f"{_day(e.date, lang)} – {_day(e.end, lang)}" if e.end and e.end > e.date else _day(e.date, lang)


def _day(d: date, lang: str) -> str:
    return i18n.fmt_date(d, lang)


class Writer:
    """The blocks of one profile's messages. `seed` keeps the wording of a library choice stable for the profile."""

    def __init__(self, chart: Chart, lang: str, name: str = "", seed: str = "", person: str = "") -> None:
        """`person`: whose chart it is, named in the message when the account has more than one."""
        self.chart, self.lang, self.name, self.seed, self.person = chart, lang, name, seed, person
        self.moon = moon_based(chart)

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
        elif source:
            source = cite(source, self.lang)
        return Block(part=part, text=text, source=source, topics=list(topics), private=hidden, heading=heading)

    def facts(self, planet: str, topics=()) -> list[Block]:
        """Where the planet sits and what it rules at birth, with what those houses speak for."""
        lang = self.lang
        planet = planet or lord_of(self.chart, 1)
        name = i18n.planet(planet, lang)

        def house(h: int) -> dict:
            return {"house": i18n.num(h, lang), "theme": themes()["houses"][h][lang]}

        out = [textcheck.ordinals(say("shared.fact_sits", lang, planet=name, **house(h)), lang)
               for h in self.frame.occupied(planet)[:1]]  # fmt: skip
        ruled = [textcheck.ordinals(say("shared.ruled_house", lang, **house(h)), lang)
                 for h in self.frame.ruled(planet)]  # fmt: skip
        if ruled:
            joined = f" {say('shared.and', lang)} ".join(ruled)
            out.append(say("shared.fact_rules", lang, planet=name, houses=joined))
        return [self.block("meaning", t, HOUSE_SOURCE, topics) for t in out]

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

    def _card(self, ids: list[str]) -> list[str]:
        """The guidance of a weakening factor (PROMPT 15): two actions and what improves it."""
        try:
            card = karma.card(ids, self.lang, {"source": ""})
        except karma.MissingGuidance:
            return []
        return [t for t in (*card.actions[:2], card.improves) if usable(t, self.lang)]

    def _record(self, record: dict, topics) -> list[Block]:
        """A classical record: what it means, then what to do; guidance directly under a weakening one."""
        lang = self.lang
        source, themed = detailed.source_line(record), bool(set(record.get("themes") or ()) & PRIVATE_THEMES)
        text = textcheck.standalone(record["text"][lang], lang)
        out = [self.block("meaning", text, source, topics, themed)] if usable(text, lang) else []
        if not out:
            return []
        actions = self._card([record["id"]]) if record.get("polarity") != "good" else []
        own = (record.get("action") or {}).get(lang, "")
        if not actions and usable(own, lang):
            actions = [own]
        return out + [self.block("action", a, OURS, topics, themed) for a in actions]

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
                out += self._record(record, e.topics)
        return out

    def _transit(self, e: Event) -> list[Block]:
        lang, planet, house = self.lang, e.planet, e.house_from_moon
        record = guidance.record(f"tr.{planet}.h{house}")
        if record is None:
            return []
        places = NODE_PLACES if planet in ("rahu", "ketu") else VEDHA.get(planet, {})
        key = "shared.gochara_good" if house in places else "shared.gochara_hard"
        fact = say(key, lang, planet=i18n.planet(planet, lang), house=i18n.num(house, lang))
        out = [self.block("meaning", textcheck.ordinals(fact, lang), GOCHARA_SOURCE, e.topics)]
        text = guidance.choose(record, "alt", lang, self.seed)
        if usable(text, lang):
            out.append(self.block("meaning", text, OURS, e.topics))
        action = guidance.choose(record, "actions", lang, self.seed)
        if usable(action, lang):
            out.append(self.block("action", action, OURS, e.topics))
        if house not in places:
            out += [self.block("action", t, OURS, e.topics)
                    for t in self._card([f"c.transit.{planet}.unfavourable"]) if t != action]  # fmt: skip
        return out

    def _saturn(self, e: Event) -> list[Block]:
        out = self._transit(e)
        if e.kind == "sade_sati_phase":
            found = detailed.phrases("saturn")["rules"]["not_bad"]
            out.insert(0, self.block("meaning", found["text"][self.lang], found["source"], e.topics))
        return out

    def _house(self, e: Event) -> list[Block]:
        house = e.house_from_moon if e.moon_based else e.house_from_lagna
        if not house:
            return []
        text = say("shared.house", self.lang, house=i18n.num(house, self.lang),
                   theme=themes()["houses"][house][self.lang])  # fmt: skip
        return [self.block("meaning", textcheck.ordinals(text, self.lang), HOUSE_SOURCE, e.topics)]

    def event_blocks(self, e: Event) -> list[Block]:
        lang = self.lang
        out = [self.block("change", self.change(e), heading=say("shared.change_heading", lang))]
        if e.kind in ("ad_change", "pd_change"):
            found = self.facts(e.planet, e.topics) + self._dasha(e)
        else:
            moving = self._saturn(e) if e.kind in ("sade_sati_phase", "ashtama_shani") else self._transit(e)
            found = self._house(e) + moving + self.facts(e.planet, e.topics)
        if not any(b.part == "action" for b in found):
            found.append(self.block("action", say("shared.plain_action", lang), OURS, e.topics))
        if not any(b.part == "meaning" for b in found):
            found.insert(0, self.block("meaning", self._focus(e.topics), OURS, e.topics))
        found.sort(key=lambda b: b.part != "meaning")  # stable: meaning first, then what to do
        for part in ("meaning", "action"):
            first = next(b for b in found if b.part == part)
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
        actions: list[str] = []
        if not v.time_dependent and not self.moon:
            key = "muntha_good" if v.muntha_house in (1, 2, 3, 5, 9, 10, 11) else "muntha_care"
            found = said["rules"][key]
            text = found["text"][lang].format(house=i18n.num(v.muntha_house, lang),
                                              theme=themes()["houses"][v.muntha_house][lang])  # fmt: skip
            out.append(self.block("meaning", text, found["source"], heading=say("shared.meaning_heading", lang)))
            if key == "muntha_care":
                actions += self._card(["varshaphal.muntha.care"])
        found = said["rules"]["year_lord"]
        planets = themes()["planets"]
        gift = planets.get(v.year_lord, {}).get("gift", said["moon_gift"])[lang]
        text = found["text"][lang].format(planet=i18n.planet(v.year_lord, lang), gift=gift)
        out.append(self.block("meaning", text, found["source"]))
        out += self.facts(v.year_lord)
        own = planets.get(v.year_lord, {}).get("action", {}).get(lang, "")
        actions.insert(0, own if usable(own, lang) else say("shared.plain_action", lang))
        out += [self.block("action", t, OURS) for t in actions]
        out[-len(actions)].heading = say("shared.action_heading", lang)
        first = e.date.replace(day=1)
        for k in range(12):
            month = (first + timedelta(days=31 * k + 3)).replace(day=1)
            middle = max(month + timedelta(days=14), e.date)
            period = next((d for d in v.mudda if d.start <= middle < d.end), v.mudda[-1])
            gift = planets.get(period.lord, {}).get("gift", said["moon_gift"])[lang]
            house = (self.frame.occupied(period.lord) or [1])[0]
            text = say("birthday.outline", lang, month=i18n.month_year(month, lang),
                       planet=i18n.planet(period.lord, lang), gift=gift, house=i18n.num(house, lang))  # fmt: skip
            text = textcheck.ordinals(text, lang)
            if changes := [x for x in later if month <= x.date <= month_end(month) and x.kind != "birthday"]:
                top = max(changes, key=lambda x: x.importance)
                text += " " + say("birthday.outline_more", lang, date=_day(top.date, lang), what=self.title(top))
            source = say("shared.ours_after", lang, source=cite("Tajika Neelakanthi (year lord)", lang))
            out.append(Block(part="outline", text=text, source=source, private=is_private(text, lang),
                             heading="" if k else say("birthday.outline_heading", lang)))  # fmt: skip
        return out

    def _focus(self, topics) -> str:
        names = [say(f"shared.topic_{t}", self.lang) for t in topics if t not in PRIVATE_TOPICS][:2]
        joined = f" {say('shared.and', self.lang)} ".join(names) or say("shared.topic_none", self.lang)
        return say("shared.focus", self.lang, topics=joined)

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
        out.append(self.block("focus", self._focus(topics), OURS, topics,
                              heading=say("monthly_digest.focus_heading", lang)))  # fmt: skip
        actions = [b for b in self.event_blocks(top) if b.part == "action"] if top else []
        if actions:
            out.append(actions[0].model_copy(update={"heading": say("shared.action_heading", lang)}))
        else:
            out.append(self.block("action", say("shared.plain_action", lang), OURS))
        return out

    # -- the message -------------------------------------------------------------------------------------------

    def said(self, e: Event) -> tuple[str, str]:
        """The meaning and the action of one event that may go to WhatsApp and push: nothing private (S2.3). Each
        carries its source."""
        found = [b for b in self.event_blocks(e) if not b.private and b.part in ("meaning", "action")]
        limit = contract.config()["messages"]["short_part_max_chars"]

        def pick(part: str, fallback: str) -> str:
            rows = [f"{b.text} ({b.source})" for b in found if b.part == part]
            # what the library says of the event comes before the facts of the chart
            rows.sort(key=lambda t: t.endswith(f"({cite(HOUSE_SOURCE, self.lang)})"))
            return next((t for t in rows if len(t) <= limit), f"{fallback} ({say('shared.ours', self.lang)})")

        return pick("meaning", self._focus(e.topics)), pick("action", say("shared.plain_action", self.lang))

    def message(self, slot: Slot, events: list[Event], message_id: str) -> Message:
        """`events`: every event detected for the profile, for the digest and the birthday outline."""
        lang, kind = self.lang, slot.kind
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
        for e in slot.events:
            if e.kind != "birthday":
                blocks += self.event_blocks(e)
        lead = slot.events[0] if slot.events else None
        moon = self.moon or any(e.moon_based for e in slot.events)
        note = say("shared.moon_note" if moon else "shared.lagna_note", lang)
        if moon:
            blocks.append(self.block("note", note))
        blocks.append(self.block("disclaimer", disclaimer(lang)))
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
            meaning, action = self.said(lead)
        else:
            ours = say("shared.ours", lang)
            meaning = f"{self._focus(lead.topics if lead else [])} ({ours})"
            action = f"{say('shared.plain_action', lang)} ({ours})"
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
            meant, todo = self.said(told)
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
