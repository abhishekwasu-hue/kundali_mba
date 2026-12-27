"""FactorCard: a weakening factor with its guidance (change order 15, K2)."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from backend import i18n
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
    actions: list[str]  # 2 to 4 full sentences; exactly 1 when compact
    practice: Practice | None = None
    improves: str
    closing: str
    mixed: bool = False  # the rule reads both ways: a softer heading than "What is weak"
    compact: bool = False  # a repeat of a card already printed: what, one action, a pointer (in `closing`)

    @model_validator(mode="after")
    def _actions(self):
        low, high = (1, 1) if self.compact else (2, 4)
        if not low <= len(self.actions) <= high:
            raise ValueError(f"{self.factor_id}: {len(self.actions)} actions, wanted {low} to {high}")
        return self


# put before a rule text that is too short to stand alone (K1.4)
_SHORT_RULE = {
    "mr": "ग्रंथात या मुद्द्याबद्दल असे सांगितले आहे:",
    "hi": "ग्रंथ में इस बात के बारे में ऐसा कहा गया है:",
    "en": "The classical text says this about the point:",
}


class MissingGuidance(LookupError):
    pass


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
    what = facts.get("what") or said or t(entry.term)
    why = facts.get("why") or (t(entry.term) if said else i18n.t("karmaWhyComputed", lang))
    source = facts.get("source")
    if source is None:
        source = _source(rule.get("source") if rule else entry.source and entry.source.model_dump())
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
            practice = Practice(text=r["text"][lang], source=_source(r["source"]))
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
