"""PROMPT 18 review fixes: one test a finding. Every birth here is fictional."""

import copy
import re
from datetime import date, time
from functools import cache

import pytest

from backend import i18n
from backend.app import service
from backend.app.complete import builder, questions, validator
from backend.app.detailed import builder as detailed
from backend.app.detailed.contract import dump
from backend.app.detailed.render import render_pdf
from backend.app.schemas import ProfileData
from engine import compute_chart
from engine.complete import ChapterContext, CompleteInputs, compute_complete
from engine.complete.windows import for_purpose
from engine.depth.strength import weigh

AS_OF = date(2026, 12, 27)
BIRTHS = (date(1985, 3, 14), date(1975, 11, 2), date(1992, 8, 30), date(1983, 12, 27), date(2000, 1, 9))
FORM = {
    "education": "बीएस्सी कृषी", "profession": "खत विक्री", "experience_years": 9, "current_role": "शाखा प्रमुख",
    "employer_type": "business", "country": "जर्मनी", "abroad": "living", "marital_status": "married",
    "spouse_profession": "वास्तुविशारद", "children_count": 2, "children_birth_years": [2012, 2016],
    "trading": "practising", "trading_years": 4,
    "family_business": {"kind": "कापड दुकान", "run_by": "वडील", "wish": "expand"},
    "questions": ["मी परदेशात जाऊ का?", "अपत्य कधी होईल?"],
}  # fmt: skip


def person(born: date, hour: int = 7, **inputs):
    return ProfileData(
        name="चाचणी", gender="female",
        birth={"birth_date": born, "birth_time": time(hour, 40), "time_accuracy": "exact", "latitude": 18.52,
               "longitude": 73.86, "utc_offset_minutes": 330},
        complete=inputs,
    )  # fmt: skip


@cache
def chart(born: date, hour: int = 7):
    return compute_chart(service.birth_input(person(born, hour).birth))


@cache
def computed(born: date, hour: int = 7):
    return compute_complete(chart(born, hour), AS_OF)


@cache
def built():
    p = person(date(1983, 12, 27), 21, **FORM)
    ctx = detailed.Ctx(chart=chart(date(1983, 12, 27), 21), birth=p.birth, name=p.name, lang="mr", as_of=AS_OF,
                       settings={"complete": p.complete, "gender": p.gender})  # fmt: skip
    return ctx, dump(builder.build(ctx))


def check(change=None) -> list[str]:
    ctx, document = built()
    document = copy.deepcopy(document)
    if change:
        change(document)
    own = (ctx.name, *ctx.settings["complete"].own_words())
    return validator.validate(document, private=own, computed=ctx.cache["complete"])


def section(document: dict, sid: str) -> dict:
    return next(s for s in document["sections"] if s["id"] == sid)


def note(text: str) -> dict:
    return {"type": "note", "id": None, "keep": False, "page_break": False, "dense": 0, "text": text,
            "rule_ids": []}  # fmt: skip


def table(document: dict, sid: str, **match) -> dict:
    return next(b for b in section(document, sid)["blocks"]
                if b["type"] == "table" and all(b[k] == v for k, v in match.items()))  # fmt: skip


def test_the_built_report_passes():
    assert check() == []


# 1 -- business phases follow each other in time
@pytest.mark.parametrize("born", BIRTHS)
@pytest.mark.parametrize("hour", (4, 13, 22))
def test_business_phases_never_go_back(born, hour):
    phases = computed(born, hour)["chapters"]["income"]["data"]["business"]["phases"]
    dates = [d for p in phases for d in (p["start"], p["end"]) if d]
    assert dates == sorted(dates), phases


def test_the_validator_refuses_a_phase_that_goes_back():
    def back(d):
        rows = table(d, "income", id="phases")["rows"]
        rows.append([rows[0][0], rows[0][1], rows[0][2]])

    assert any("goes back in time" in p for p in check(back))


# 2 -- children windows stop at the age limit, and are not given to a parent
@pytest.mark.parametrize("born", (date(1981, 6, 1), date(1983, 12, 27), date(1985, 3, 14)))
def test_children_windows_stop_at_the_age_limit(born):
    for hour in (4, 13, 22):
        for w in computed(born, hour)["chapters"]["family"]["windows"]["children"]:
            assert w["end"] <= date(born.year + 46, born.month, born.day), (born, hour, w)


def test_a_parent_gets_no_birth_windows_in_the_chapter_or_the_answer():
    ctx, document = built()
    got = ctx.cache["complete"]
    assert got["chapters"]["family"]["windows"]["children"] == []
    assert not any(r["subject"] == "children" for r in got["timeline"])
    assert questions.answer(ctx, "अपत्य कधी होईल?")["windows"] == []


# 3 -- one mark a window
@pytest.mark.parametrize("born", BIRTHS)
def test_the_timeline_keeps_each_window_and_its_mark(born):
    got = computed(born)
    marks = {(r["subject"], r["start"], r["end"]): r["mark"] for r in got["timeline"]}
    for chapter in got["chapters"].values():
        for subject, found in chapter["windows"].items():
            for w in found if subject != "consolidation" else []:
                assert marks[(subject, w["start"], w["end"])] == w["mark"], subject


def test_the_validator_refuses_two_marks_for_one_window():
    def remark(d):
        rows = table(d, "timeline", caption=section(d, "timeline")["title"])["rows"]
        dated = {(t["caption"], r[0], r[1]) for s in d["sections"] if s["id"] in validator.CHAPTERS
                 for t in s["blocks"] if t["type"] == "table" and "पासून" in t["head"] for r in t["rows"]}  # fmt: skip
        row = next(r for r in rows if (r[2], r[0], r[1]) in dated)
        row[5] = {"v": "काळजीपूर्वक" if row[5]["v"] != "काळजीपूर्वक" else "संधी", "tone": "low"}

    assert any("marked two ways" in p for p in check(remark))


# 4 -- the at-a-glance table
def test_glance_dates_lie_ahead_and_health_is_not_a_past_date():
    rows = table(built()[1], "glance", caption="एका दृष्टीत")["rows"]
    health = next(r for r in rows if r[0] == "दिनचर्या")
    assert health[1] != "-" and health[2] == "रोज, वर्षभर"

    def stale(d):
        table(d, "glance", caption="एका दृष्टीत")["rows"][0][2] = "२७-१२-२०२६"

    assert any("not ahead" in p for p in check(stale))


def test_a_weak_settling_reading_has_no_date():
    ctx, _ = built()
    got = copy.deepcopy(ctx.cache["complete"])
    got["chapters"]["career"]["verdicts"]["foreign"]["level"] = "weak"
    again = detailed.Ctx(chart=ctx.chart, birth=ctx.birth, name=ctx.name, lang="mr", as_of=AS_OF,
                         settings=dict(ctx.settings), cache={"complete": got})  # fmt: skip
    rows = dump(builder.compose(again))
    foreign = next(r for r in table(rows, "glance", caption="एका दृष्टीत")["rows"] if r[0] == "परदेशातील स्थायिकता")
    assert foreign[2] == "-"


# 5 -- a person abroad is not told when to go
def test_no_going_windows_for_a_person_abroad():
    ctx, document = built()
    assert ctx.cache["complete"]["chapters"]["career"]["windows"]["go_abroad"] == []
    assert not any(r["subject"] == "go_abroad" for r in ctx.cache["complete"]["timeline"])
    answer = questions.answer(ctx, "मी परदेशात जाऊ का?")
    assert "आधीच परदेशात" in answer["limit_note"]
    assert not any("परदेशी जाणे" in w["text"] for w in answer["windows"])


# 6 -- what the order form takes is used where it bears
def test_every_form_answer_is_printed_in_its_section():
    _, document = built()
    where = {
        "career": ("बीएस्सी कृषी", "खत विक्री", "शाखा प्रमुख", "तुम्ही व्यवसाय करता", "जर्मनी"),
        "income": ("कापड दुकान", "वडील", "वाढवण्याची तुमची इच्छा", "अनुभव: ४ वर्षे"),
        "family": ("वास्तुविशारद", "संख्या: २", "२०१२, २०१६"),
    }  # fmt: skip
    for sid, words in where.items():
        text = str(section(document, sid))
        assert [w for w in words if w not in text] == [], sid


# 7 -- nothing printed twice over
def test_no_pointer_sentence_and_no_repeated_heading_or_table():
    _, document = built()
    assert i18n.t("karmaCardPointer", "mr") not in str(document["sections"])

    def twice(d):
        blocks = section(d, "income")["blocks"]
        blocks.append(copy.deepcopy(next(b for b in blocks if b["type"] == "heading")))

    def copied(d):
        dated = next(b for b in section(d, "career")["blocks"] if b["type"] == "table" and len(b["head"]) == 5
                     and re.match("[०-९]", str(b["rows"][0][0])))  # fmt: skip
        section(d, "income")["blocks"].append(copy.deepcopy(dated))

    assert any("heading printed twice" in p for p in check(twice))
    assert any("same dated table twice" in p for p in check(copied))


# 8 -- each section within its budget
def test_sections_are_within_their_page_budgets():
    ctx, document = built()
    found = validator.section_pages(render_pdf(document))
    assert set(found) == {s["id"] for s in document["sections"]}
    assert validator.section_page_problems(found) == []
    assert validator.section_page_problems(found | {"houses": 18})
    assert not validator.section_page_problems(found | {"career": 2})  # a budget is an upper limit


# 9 -- the wording validators
@pytest.mark.parametrize(("text", "problem"), [
    ("There may be two affairs in this life.", "private subject"),
    ("He may be drawn to another woman.", "private subject"),
    ("या काळात बाहेर प्रेमसंबंध होण्याचा योग दिसतो.", "private subject"),
    ("You will definitely move abroad.", "guarantee"),
    ("Success is guaranteed in this span.", "guarantee"),
    ("तुम्ही या काळात परदेशी नक्की जाईल.", "guarantee"),
    ("इस समय नौकरी ज़रूर मिलेगी।", "guarantee"),
    ("Apply for the visa in this span.", "visa advice"),
    ("या काळात व्हिसासाठी अर्ज करावा.", "visa advice"),
    ("Save ₹ 5000 every month from now.", "money amount"),
    ("दर महिन्याला ५ लाख बाजूला ठेवा.", "money amount"),
    ("हा काळ 2030-01-05 पासून सुरू होतो.", "not in DD-MM-YYYY"),
    ("हा काळ ५/१/२०३० पासून सुरू होतो.", "not in DD-MM-YYYY"),
    ("हा काळ जुलै २०३० पासून सुरू होतो.", "not in DD-MM-YYYY"),
])  # fmt: skip
def test_the_validators_catch(text, problem):
    assert any(problem in p for p in check(lambda d: section(d, "career")["blocks"].append(note(text))))


@pytest.mark.parametrize("text", ["हे काम नक्की करा आणि नोंद ठेवा.", "Keep the affairs of the home in order."])  # fmt: skip
def test_the_validators_let_plain_wording_pass(text):
    found = check(lambda d: section(d, "career")["blocks"].append(note(text)))
    assert not [p for p in found if "guarantee" in p or "private" in p]


def test_a_row_may_not_end_before_it_starts():
    def swapped(d):
        row = table(d, "timeline", caption=section(d, "timeline")["title"])["rows"][-1]
        row[0], row[1] = row[1], row[0]

    assert any("ends before it starts" in p for p in check(swapped))


def test_a_removed_factor_card_is_noticed():
    def removed(d):
        for sid in validator.CHAPTERS:
            section(d, sid)["blocks"] = [b for b in section(d, sid)["blocks"] if b["type"] != "factor"]

    assert any("factor card missing" in p for p in check(removed))


# 10 -- a division near its boundary counts for less
def test_a_doubtful_division_lowers_its_weight_in_the_strengths():
    cx = ChapterContext(chart(date(1985, 3, 14)), AS_OF)
    assert cx.sensitivity["low"]
    for planet in ("sun", "jupiter", "venus"):
        plain = next(f for f in weigh(cx.chart, planet)["factors"] if f["id"].endswith(".vimshopaka"))
        here = next(f for f in cx.depth.strengths[planet]["factors"] if f["id"].endswith(".vimshopaka"))
        assert abs(here["weight"]) < abs(plain["weight"]) or plain["weight"] == 0


# minor findings
def test_mother_in_law_is_not_a_question_of_law():
    assert not questions.LAW.search("How will my mother-in-law and I get on?")
    assert not questions.LAW.search("my sister in law")
    assert questions.LAW.search("Is there a law against this?")


@pytest.mark.parametrize("born", BIRTHS)
def test_promotion_windows_need_the_antardasha_and_the_double_transit(born):
    cx = ChapterContext(chart(born), AS_OF)
    cx.factors = ("md",)  # what one past event may leave
    assert all({"ad", "pd", "double_transit"} <= set(w["factors"]) for w in for_purpose(cx, "promotion"))


def test_the_timeline_cap_drops_no_window_of_a_chapter():
    cx_cfg = copy.deepcopy(ChapterContext(chart(BIRTHS[0]), AS_OF).cfg) | {"timeline_max_rows": 5}
    from engine.complete import CHAPTERS
    from engine.complete.timeline import rows

    cx = ChapterContext(chart(BIRTHS[0]), AS_OF, CompleteInputs(), cfg=cx_cfg)
    chapters = [make(cx) for make in CHAPTERS]
    kept = {(r["subject"], r["start"]) for r in rows(cx, chapters)}
    for c in chapters:
        for subject, found in c["windows"].items():
            assert all((subject, w["start"]) in kept for w in found if subject != "consolidation"), subject


def test_wealth_cards_advise_on_money_and_the_english_reads_right():
    ctx, document = built()
    assert "कामातील एक कौशल्य" not in str(section(document, "wealth"))
    for lang in ("en",):  # a sentence that takes planet names reads right with one planet or many
        again = detailed.Ctx(chart=ctx.chart, birth=ctx.birth, name=ctx.name, lang=lang, as_of=AS_OF,
                             settings=dict(ctx.settings))  # fmt: skip
        text = str(dump(builder.compose(again))["sections"])
        assert not re.search(r"\b(Rahu|Ketu|Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn) (fall|occupy)\b", text)
        places = [b for s in dump(builder.compose(again))["sections"] for b in s["blocks"]
                  if b["type"] == "table" and "Planets here" in b["head"]]  # fmt: skip
        assert places and not any("no" in row for b in places for row in b["rows"])
