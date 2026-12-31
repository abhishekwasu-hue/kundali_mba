"""FactorCard: a weakening factor with its guidance (change order 15, K2)."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from backend import i18n
from backend.i18n.inflect import fill
from backend.karma import library, textcheck


class Practice(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str
    source: str


class FactorCard(BaseModel):
    """A detailed-report block of type "factor" and a plain dict in part1. Every string is in the report's language."""

    model_config = ConfigDict(extra="forbid")
    type: Literal["factor"] = "factor"
    factor_id: str  # guidance entry
    rule_ids: list[str] = Field(min_length=1)  # rule ids, or condition ids for engine-only factors
    what: str
    why: str
    source: str  # "" when the factor is only a computation
    daily: str
    reduces: str
    actions: list[str]  # 2 to 4 full sentences; 0 to 4 when compact or already said
    practice: Practice | None = None
    improves: str
    closing: str
    mixed: bool = False  # the rule reads both ways: a softer heading than "What is weak"
    compact: bool = False  # a later card of the same guidance entry: only what is new here; "" is not printed
    said: list[str] = Field(default_factory=list)  # layers of a full card left out: an earlier point said them already

    @model_validator(mode="after")
    def _actions(self):
        low = 0 if self.compact or "actions" in self.said else 2
        if not low <= len(self.actions) <= 4:
            raise ValueError(f"{self.factor_id}: {len(self.actions)} actions, wanted {low} to 4")
        return self


# put before a rule text that is too short to stand alone (K1.4)
_SHORT_RULE = {
    "mr": "ग्रंथात या मुद्द्याबद्दल असे सांगितले आहे:",
    "hi": "ग्रंथ में इस बात के बारे में ऐसा कहा गया है:",
    "en": "The classical text says this about the point:",
}


class MissingGuidance(LookupError):
    pass


# "why the chart says so" for a quoted record, from the chart fact the record was matched on (K2.1)
_WHY = {
    ("planet", "sign"): {
        "mr": "तुमच्या कुंडलीत {planet} {sign} राशीत आहे आणि हा मुद्दा त्या स्थितीवरून वाचला आहे.",
        "hi": "आपकी कुंडली में {planet} {sign} राशि में है और यह बात उसी स्थिति से पढ़ी गई है।",
        "en": "In your chart {planet} stands in the sign {sign}, and this point is read from that.",
    },
    ("planet", "house"): {
        "mr": "तुमच्या कुंडलीत {planet} {house}व्या भावात आहे आणि हा मुद्दा त्या स्थितीवरून वाचला आहे.",
        "hi": "आपकी कुंडली में {planet} {house}वें भाव में है और यह बात उसी स्थिति से पढ़ी गई है।",
        "en": "In your chart {planet} sits in house {house}, and this point is read from that.",
    },
    ("in_house", "lord_of"): {
        "mr": "तुमच्या कुंडलीत {lord_of}व्या भावाचा स्वामी {in_house}व्या भावात आहे आणि हा मुद्दा त्यावरून वाचला आहे.",
        "hi": "आपकी कुंडली में {lord_of}वें भाव का स्वामी {in_house}वें भाव में है और यह बात उसी से पढ़ी गई है।",
        "en": "In your chart the ruler of house {lord_of} sits in house {in_house}, and this point is read from that.",
    },
}


def _placed_why(rule: dict | None, lang: str) -> str:
    when = (rule or {}).get("when")
    if not isinstance(when, dict):
        return ""
    template = next((v for k, v in _WHY.items() if set(k) == set(when)), None)
    if template is None:
        return ""
    values = {
        k: i18n.planet(v, lang) if k == "planet" else i18n.sign(v, lang) if k == "sign" else i18n.num(v, lang)
        for k, v in when.items()
    }
    return fill(template[lang], lang, **values)


def _localised(source: str, lang: str) -> str:
    from backend.app.detailed.rules import localise_source  # that package imports this module

    return localise_source(source, lang) if source else ""


def _source(source: dict | None) -> str:
    if not source:
        return ""
    text = f"{source.get('work', '')} {source.get('chapter', '')}".split("(")[0].strip()
    return f"{text}, v. {source['verses']}" if source.get("verses") else text


def card(rule_ids: list[str], lang: str, facts: dict | None = None) -> FactorCard:
    """The card of a weakening factor. `rule_ids`: the matched rule ids and/or condition ids of the factor.
    `facts` may give what, why, source (overrides, already in `lang`), compact (bool) and pointer (str)."""
    facts = facts or {}
    entry = library.find(rule_ids)
    if entry is None:
        raise MissingGuidance(", ".join(rule_ids))
    rule = next((r for i in rule_ids if (r := library.record(i))), None)

    def t(text: library.Text) -> str:
        return getattr(text, lang)

    said = rule["text"][lang] if rule else ""
    # an older text that breaks the wording rules (scale, safety, language) is not quoted
    if said and any(p not in ("short", "jargon") for p in textcheck.problems(said, lang)):
        said = ""
    if said and textcheck.too_short(said, lang):
        said = f"{_SHORT_RULE[lang]} {said}"
    what = textcheck.standalone(facts.get("what") or said, lang) or t(entry.term)
    why = facts.get("why") or _placed_why(rule, lang) or (t(entry.term) if said else i18n.t("karmaWhyComputed", lang))
    why = textcheck.ordinals(why, lang)
    source = facts.get("source")
    if source is None:
        source = _localised(_source(rule.get("source") if rule else entry.source and entry.source.model_dump()), lang)
    # a rule's own action is used only when it is a full, scale-neutral sentence in every language
    action = (rule or {}).get("action")
    usable = action and not any(textcheck.too_short(action[x], x) or textcheck.scale_words(action[x], x)
                                for x in textcheck.LANGS)  # fmt: skip
    own = [action[lang]] if usable else []
    actions = list(dict.fromkeys(own + [t(a) for a in entry.actions]))[:4]
    compact = bool(facts.get("compact"))
    practice = None
    if not compact and entry.practice_ref:
        r = library.record(entry.practice_ref)
        if r and r["source"]["status"] == "read":
            practice = Practice(text=r["text"][lang], source=_localised(_source(r["source"]), lang))
    return FactorCard(
        factor_id=entry.id,
        rule_ids=list(rule_ids),
        what=what,
        why=why,
        source=source,
        daily=t(entry.daily),
        reduces=t(entry.reduces),
        actions=actions[:1] if compact else actions,
        practice=practice,
        improves=t(entry.improves),
        closing=facts.get("pointer") or i18n.t("karmaCardPointer", lang) if compact else t(entry.closing),
        compact=compact,
        mixed=bool(rule) and rule.get("polarity") == "mixed",
    )
