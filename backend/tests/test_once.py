"""KUNDLI_RULES 14: each sentence at its first mention only, nothing distinct lost. Made-up births."""

import copy
import re
from datetime import date, time
from functools import cache

import pytest

from backend.app import once as said_once
from backend.app.complete import builder as complete
from backend.app.complete import validator as complete_validator
from backend.app.complete.share import shareable
from backend.app.detailed import builder as detailed
from backend.app.detailed import render
from backend.app.detailed import validator as detailed_validator
from backend.app.detailed.contract import dump
from backend.app.part1 import build_part1
from backend.app.schemas import BirthData, KundliRequest
from backend.app.service import birth_input, compute, person_of
from backend.narrator.composer import RulesNarrator
from backend.narrator.karma_cards import compact_document
from engine import compute_chart
from engine.complete import CompleteInputs

AS_OF = date(2026, 12, 31)
LANGS = ("mr", "hi", "en")
BIRTHS = {"a": (date(1986, 11, 5), time(11, 10), "exact"), "b": (date(1948, 2, 11), time(17, 25), "exact"),
          "c": (date(1994, 1, 14), time(12, 0), "unknown")}  # fmt: skip
QUESTIONS = {"mr": "मला बढती कधी मिळेल?", "hi": "मुझे पदोन्नति कब मिलेगी?", "en": "When will I be promoted?"}
MOST_TIMES, MOST_SHARE, MIN = 2, 0.10, 25
# What is not running text and may repeat: names of things. `said_once.running` leaves out tables, bars, legends,
# headings, titles, captions and ids. Safety lines need no exemption: each is printed once and none came a third time.


def birth(who: str) -> BirthData:
    day, at, accuracy = BIRTHS[who]
    return BirthData(birth_date=day, birth_time=at, time_accuracy=accuracy, place_name="Testgaon",
                     latitude=18.52, longitude=73.86)  # fmt: skip


@cache
def whole(kind: str, who: str, lang: str) -> dict:
    given = birth(who)
    settings = {"track": {"years_in_field": 12}} if kind == "detailed" else {
        "complete": CompleteInputs(marital_status="married", questions=[QUESTIONS[lang]])}
    ctx = detailed.Ctx(chart=compute_chart(birth_input(given)), birth=given, name="Sample", lang=lang, as_of=AS_OF,
                       settings=settings)  # fmt: skip
    document = (detailed.build if kind == "detailed" else complete.compose)(ctx, whole=True)
    return dump(document)


@cache
def standard(who: str, lang: str) -> dict:
    data = KundliRequest(name="Sample", lang=lang, consent_age=True, consent_storage=True,
                         birth=birth(who).model_dump(), karma={"activity": "job_private", "experience_years": 12},
                         questions=[{"category": "career", "text": QUESTIONS[lang]}])  # fmt: skip
    chart, transits, report = compute(data.birth, AS_OF)
    person = person_of(data)
    sections = RulesNarrator().narrate(chart, report, person, lang).model_dump()["sections"]
    part1 = build_part1(chart, transits, report, lang, person=person)
    compact_document(part1, sections, lang)
    return {"part1": part1, "sections": sections, "name": "Sample", "birth": data.birth.model_dump(mode="json")}


def repeated(sentences: list[str]) -> tuple[float, dict[str, int]]:
    """(share of the characters that repeat a sentence already printed, the sentences printed too often)."""
    count: dict[str, int] = {}
    for s in sentences:
        count[s] = count.get(s, 0) + 1
    extra = sum(len(s) * (n - 1) for s, n in count.items())
    return extra / sum(map(len, sentences)), {s: n for s, n in count.items() if n > MOST_TIMES}


def text_of(document: dict) -> list[str]:
    return [s for section in document["sections"] for s in said_once.running([section["intro"], section["blocks"]])]


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("who", BIRTHS)
@pytest.mark.parametrize("kind", ["detailed", "complete"])
def test_a_patrika_says_everything_once_and_loses_nothing(kind, who, lang):
    before = whole(kind, who, lang)
    after = said_once.once(before)
    share, often = repeated(text_of(after))
    assert not often
    assert share <= MOST_SHARE
    assert said_once.problems(before, after) == []
    if kind == "detailed":
        assert detailed_validator.validate(after, private=("Sample", "Testgaon")) == []
    else:
        assert complete_validator.validate(after, private=("Sample", "Testgaon", QUESTIONS[lang])) == []
    assert said_once.once(after) == after


def test_the_stored_document_is_whole_and_the_measure_sees_its_repeats():
    share, often = repeated(text_of(whole("detailed", "a", "mr")))
    assert often and share > 0.3  # the measure finds what the reader complained about


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("who", BIRTHS)
def test_the_cards_of_a_standard_report_repeat_nothing(who, lang):
    data = standard(who, lang)
    words = [s for _, cards, notes in said_once._groups(data["part1"], data["sections"])
             for s in said_once.running([cards, notes])]  # fmt: skip
    share, often = repeated(words)
    assert not often and share <= MOST_SHARE
    paragraphs = [s for lines, _, _ in said_once._groups(data["part1"], data["sections"]) for s in
                  said_once.running(lines)]  # fmt: skip
    assert repeated(paragraphs + words)[0] <= MOST_SHARE


def test_the_shared_copy_has_its_own_first_mentions():
    """A point first explained in a chapter that the shared copy leaves out is explained in full where it is kept."""
    before = whole("complete", "a", "en")
    copy_ = said_once.once(shareable(before))
    assert detailed_validator.card_problems(copy_) == []
    assert said_once.problems(shareable(before), copy_) == []
    kept = {s["id"] for s in copy_["sections"]}
    linked = {i for s in copy_["sections"] for b in s["blocks"] for i in b.get("sections") or b.get("see") or []}
    assert linked <= kept
    first = {}
    for section in said_once.once(before)["sections"]:
        for card in said_once.cards_of(section):
            first.setdefault(card["factor_id"], section["id"])
    moved = {c["factor_id"] for c in said_once.cards_of(copy_["sections"]) if first[c["factor_id"]] not in kept}
    assert moved  # there are such points, so the test tests something


def test_the_validator_wants_a_complete_first_mention():
    document = copy.deepcopy(said_once.once(whole("detailed", "a", "en")))
    cards = [c for c in said_once.cards_of(document["sections"]) if not c["compact"] and c["daily"]]
    cards[0]["daily"] = ""
    assert any("card without guidance" in p for p in detailed_validator.card_problems(document))
    cards[0]["said"].append("daily")
    assert detailed_validator.card_problems(document) == []
    # naming it is not enough: the sentence itself must stand somewhere
    assert any("sentence lost" in p for p in said_once.problems(whole("detailed", "a", "en"), document))
    cards[1]["compact"] = True
    assert any("short card before the full one" in p for p in detailed_validator.card_problems(document))


def card(factor_id: str, **more) -> dict:
    return {"type": "factor", "factor_id": factor_id, "rule_ids": ["c.x"],
            "what": f"This is the weak point {factor_id}.",
            "why": f"This is the reason of {factor_id}, from the chart.", "source": "BPHS 1, 1",
            "daily": "For example, a long task may tire you.", "reduces": "This can make the results come later.",
            "actions": [f"You can split {factor_id} into small steps.", "You can write down a fixed timetable."],
            "practice": None, "improves": "With practice this side grows stronger.", "mixed": False, "compact": False,
            "closing": "Keep taking steady steps every day.", "said": [], "id": None, "keep": False,
            "page_break": False, "dense": 0} | more  # fmt: skip


def rule(text: str, detail: str | None = None) -> dict:
    return {"type": "rule", "text": text, "rule_ids": ["r.1"], "source": "BPHS 1, 1", "polarity": "good",
            "detail": detail}  # fmt: skip


def heading(text: str) -> dict:
    return {"type": "heading", "text": text, "level": 2}


def made(*sections: list[dict]) -> dict:
    return {"kind": "detailed", "name": "Sample", "lang": "en", "as_of": "2026-12-31", "chart_style": "north",
            "modules": {}, "sections": [{"id": f"s{k}", "title": f"Title {k}", "intro": [], "system": None,
                                         "blocks": blocks} for k, blocks in enumerate(sections)]}  # fmt: skip


def test_a_later_card_keeps_only_what_is_new():
    own = card("g.a", what="Another rule is read at this place.", why="A new chart fact is named at this place.",
               actions=["You can follow the step of this rule.", "You can write down a fixed timetable."])  # fmt: skip
    blocks = said_once.once(made([card("g.a"), card("g.b"), own, card("g.a")]))["sections"][0]["blocks"]
    first, other, later = blocks[:3]
    assert first["said"] == [] and first["source"] == "[1]"
    assert other["what"] and not other["compact"] and other["said"] == ["daily", "reduces", "actions", "improves",
                                                                         "closing"]  # fmt: skip
    assert later["compact"] and later["what"] == own["what"] and later["why"] == own["why"]
    assert later["actions"] == own["actions"][:1] and not later["daily"] and not later["closing"]
    # the last card has nothing new and is not printed again: the source list follows
    assert [b["type"] for b in blocks[3:]] == ["heading", "note", "legend"]
    assert blocks[-1]["items"] == [["[1]", "BPHS 1, 1"]]


def test_what_keeps_nothing_links_to_the_section_that_explains_it():
    told = [heading("One"), rule("A supported house gives ease in this matter.")]
    claim = {"type": "claim", "title": "Later", "status": "met", "for": [told[1]], "against": [], "net": "",
             "label": None, "notes": []}  # fmt: skip
    empty = [heading("Two"), told[1], heading("Three"), claim]
    document = said_once.once(made(told, empty))
    blocks = document["sections"][1]["blocks"]
    assert [b["type"] for b in blocks[:4]] == ["heading", "see", "heading", "claim"]
    assert blocks[1]["sections"] == ["s0"] and blocks[3]["see"] == ["s0"]
    html = render.render_html(document)
    assert html.count('<a href="#sec-s0">Title 0</a>') == 2


def test_a_place_without_a_window_still_says_so_and_a_list_keeps_counting():
    none = "No single span ahead meets every condition of the method for this matter."
    lines = ["1. Write down the plan of the month.", "2. Keep one promise to yourself daily.",
             "3. Review it on Sunday."]  # fmt: skip
    document = said_once.once(made([{"type": "note", "text": lines[1][3:]}, heading("Work"),
                                    {"type": "note", "text": none}, heading("Home"), {"type": "note", "text": none},
                                    heading("Steps"), *({"type": "note", "text": x} for x in lines)]))  # fmt: skip
    texts = [b.get("text") for b in document["sections"][0]["blocks"]]
    assert texts[4] == "No such span ahead."
    assert texts[6:8] == ["1. Write down the plan of the month.", "2. Review it on Sunday."]


def test_an_older_stored_report_still_opens_in_the_pdf():
    """A document stored before this rule: short cards with a pointer, no `said`, `once` or `see`."""
    pointer = "The full guidance for this point appears earlier in this report."
    old = {k: v for k, v in card("g.a", compact=True, closing=pointer, actions=["One step is kept in a short card."])
           .items() if k != "said"}  # fmt: skip
    first = {k: v for k, v in card("g.a").items() if k != "said"}
    html = render.render_html(made([first, old]))
    assert pointer not in html and "One step is kept in a short card." in html
    assert not re.search(r'class="lbl">[^<]*</span>\s*(<span class="lbl">|</p>)', html)  # no heading without its text


def test_what_a_replaced_answer_had_said_first_is_said_again():
    """choose_topic swaps one answer: a point that a later answer had left to it comes back in full."""
    def answer(k: int, *cards: dict) -> dict:
        return {"id": f"question_{k}", "paragraphs": [{"text": f"This is the answer number {k}.", "cards": list(cards),
                                                       "notes": []}]}  # fmt: skip

    part1 = {"partb": {"blocks": []}}
    composed = [answer(1, card("g.a")), answer(2, card("g.a"))]
    sections = copy.deepcopy(composed)
    said_once.once_report(part1, sections, "en")
    assert len(sections[0]["paragraphs"][0]["cards"]) == 1 and not sections[1]["paragraphs"][0]["cards"]
    changed = answer(1)
    sections = [changed, sections[1]]
    said_once.refill(sections, [copy.deepcopy(changed), composed[1]], "en")
    said_once.once_report(part1, sections, "en")
    kept = sections[1]["paragraphs"][0]["cards"]
    assert [c["compact"] for c in kept] == [False] and kept[0]["daily"] and kept[0]["said"] == []
