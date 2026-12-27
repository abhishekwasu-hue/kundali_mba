"""Change order 10 Part B as the reader gets it (B1-B10): on golden charts, the dummy profiles, the edge cases and
the random births of the regression set, in all three languages."""

import os
from concurrent.futures import ProcessPoolExecutor

import pytest

from backend import i18n
from backend.app import pdf
from backend.app.part1 import build_part1
from backend.narrator import audit, partb_section
from backend.narrator.composer import RulesNarrator, _Composer, window_text
from backend.narrator.schema import Person
from backend.narrator.wording import variants
from engine.partb import compute_part_b
from engine.partb.yogas import rule_ids
from tests.regression_set import cases
from tools.report_audit import LANGS, computed

NEEDS_TIME = {"vargas", "dasha_life"}
ALWAYS = {"summary", "panchang", "houses", "doshas", "remedies", "glossary"}


def blocks(part1: dict) -> dict:
    return {b["id"]: b for b in part1["partb"]["blocks"]}


def lines(block: dict) -> list[str]:
    return [*block["lines"], *(x for g in block["groups"] for x in g["lines"])]


def check_case(job: tuple[int, dict]) -> list[str]:
    """Every problem of one case's Part B, in the three languages."""
    index, case = job
    if case["birth"]["birth_date"].year > 2050:  # outside the ephemeris and the scope
        return []
    birth, chart, transits, report = computed(case)
    out = []
    for lang in LANGS:
        where = f"{case['id']} {lang}"
        part1 = build_part1(chart, transits, report, lang)
        sections = RulesNarrator().narrate(chart, report, Person(first_name="x"), lang).model_dump()["sections"]
        doc = audit.Doc(lang, chart, transits, report, Person(first_name="x"), part1, sections)
        out += [f"{where} {i.code} {i.where}: {i.text}" for i in audit.check_partb(doc)]
        got = blocks(part1)
        missing = ALWAYS - set(got) - ({"remedies"} if chart.time_dependent else set())
        if not chart.time_dependent:
            missing |= NEEDS_TIME - set(got)
        out += [f"{where} missing {m}" for m in sorted(missing)]
        if "vastu" in got:
            out.append(f"{where} vastu block with the module off")
        # the running periods are rows of a table (change order 12), the rest lines
        said = [x for g in got["summary"]["groups"] for x in g["lines"]]
        if len(said) + sum(len(t["rows"]) for t in got["summary"]["tables"]) < 9:
            out.append(f"{where} summary too short")
        groups = {g["heading"]: g["lines"] for g in got["summary"]["groups"]}
        actions = groups[partb_section.phrases()["summary"]["actions_head"][lang]]
        if len(actions) != 3:
            out.append(f"{where} {len(actions)} actions")
    return out


def test_whole_regression_set():
    jobs = list(enumerate(cases()))
    assert len(jobs) >= 300
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as pool:
        problems = [p for found in pool.map(check_case, jobs, chunksize=4) for p in found]
    assert not problems, "\n".join(problems[:30])


@pytest.fixture(scope="module")
def rohan():
    birth, chart, transits, report = computed(cases()[0])
    return chart, transits, report


def test_every_phrase_has_three_languages():
    def walk(node, path):
        if isinstance(node, str):
            return  # a mantra is the same in every language
        if isinstance(node, list):
            for i, x in enumerate(node):
                walk(x, f"{path}.{i}")
        elif set(node) & set(LANGS):
            assert set(node) == set(LANGS) and all(node.values()), path
        else:
            for key, x in node.items():
                walk(x, f"{path}.{key}")

    walk(partb_section.phrases(), "")


def test_every_yoga_has_a_name_topic_and_line():
    yogas = partb_section.phrases()["yogas"]
    for yoga in rule_ids():
        assert yoga in yogas["topics"], yoga
        for lang in LANGS:
            assert i18n.name("yogas", yoga, lang)


@pytest.mark.parametrize("lang", LANGS)
def test_b1_to_b3_match_the_computation(rohan, lang):
    chart, transits, report = rohan
    computed_b = compute_part_b(chart, report.as_of)
    part1 = build_part1(chart, transits, report, lang)
    got = blocks(part1)
    table = dict(got["panchang"]["tables"][0]["rows"])
    say = lambda key: partb_section.phrases()["panchang"][key][lang]  # noqa: E731
    assert table[say("nakshatra")].startswith(i18n.nakshatra(computed_b.panchang.nakshatra, lang))
    assert table[say("yoga")] == i18n.name("nitya_yogas", computed_b.panchang.yoga, lang)
    assert table[say("vaar")] == i18n.name("weekdays", computed_b.panchang.vaar, lang)
    # B3: every Mahadasha with its own dates, the three running periods marked
    life = got["dasha_life"]["tables"]
    assert len(life[0]["rows"]) == len(computed_b.dashas.mahadashas) >= 9
    assert len(life) == 3 and len(life[1]["rows"]) == len(life[2]["rows"]) == 9
    assert len(life[0]["marked"]) == 1 and len(life[1]["marked"]) == 1
    # B2: the running periods' own end dates, each named by its level
    cells = [c for table_ in got["summary"]["tables"] for r in table_["rows"] for c in r]  # change order 12
    summary = " ".join([*lines(got["summary"]), *cells])
    for level, row in zip(i18n.DASHA_LEVELS, computed_b.dashas.current, strict=True):
        assert i18n.period_name(row.lord, level, lang) in summary
        assert i18n.fmt_date(row.end, lang) in summary


@pytest.mark.parametrize("lang", LANGS)
def test_b2_window_is_the_one_the_body_prints(rohan, lang):
    chart, transits, report = rohan
    writer = partb_section._Writer(chart, report, lang, compute_part_b(chart, report.as_of))
    _, matter, dates = writer.next_window()
    body = " ".join(p.text for s in RulesNarrator().narrate(chart, report, Person(first_name="x"), lang).sections
                    for p in s.paragraphs)  # fmt: skip
    assert dates.split(",")[0] in body and matter
    assert window_text  # the same formatter


def test_b4_b5_b6_statements(rohan):
    chart, transits, report = rohan
    part1 = build_part1(chart, transits, report, "en")
    got, b = blocks(part1), compute_part_b(chart, report.as_of)
    assert i18n.sign(b.divisional.d9.lagna, "en") in got["vargas"]["groups"][0]["lines"][0]
    assert i18n.sign(b.divisional.d10.lagna, "en") in got["vargas"]["groups"][1]["lines"][0]
    mangal, kalsarpa = got["doshas"]["groups"]
    key = {"present": "present", "present_cancelled": "cancelled", "not_present": "absent"}[b.mangal.status]
    said = variants()[f"mangal_{key}"]["en"]
    assert mangal["lines"][0].startswith(tuple(x.rstrip(".") + " (" for x in said))  # meaning first, then why
    assert "later-tradition" in kalsarpa["lines"][-1]
    present = {y.id for y in b.yogas if y.status == "present"}
    assert present <= {r["id"] for r in part1["yogas"]} | {"parivartana"}
    for row in part1["yogas"]:
        assert row["strength"] in ("strong", "moderate", "weak") and row["source"]
        if row["strength"] == "weak":
            assert "faint" in row["line"]


def test_b7_note_and_lower_confidence():
    for case in cases(30):
        birth, chart, transits, report = computed(case)
        doubt = compute_part_b(chart, report.as_of).sensitivity
        if not doubt.confirm_birth_time or not doubt.lower_confidence:
            continue
        got = blocks(build_part1(chart, transits, report, "en"))
        assert "confirm" in got["birth_time"]["lines"][0] or "second look" in " ".join(got["birth_time"]["lines"])
        sections = RulesNarrator().narrate(chart, report, Person(first_name="x"), "en").sections
        marked = {s.id for s in sections if "birth time still to be confirmed" in s.paragraphs[-1].text}
        assert marked == partb_section.confidence_sections(doubt) & {s.id for s in sections}
        return
    pytest.fail("no case in the sample needs the note")


@pytest.mark.parametrize("lang", LANGS)
def test_b8_practices(rohan, lang):
    chart, transits, report = rohan
    block = blocks(build_part1(chart, transits, report, lang))["remedies"]
    assert 2 <= len(block["groups"]) <= 3
    b = compute_part_b(chart, report.as_of)
    for group, row in zip(block["groups"], b.dashas.current[:2], strict=False):
        assert group["heading"].startswith(i18n.planet(row.lord, lang))
    assert partb_section.phrases()["remedies"]["footer"][lang] in block["lines"]
    assert not block["link"]
    text = " ".join(lines(block)).lower()
    assert not any(w in text for w in ("price", "buy", "₹", "gemstone", "रत्न", "खरेदी", "खरीद"))


def test_b9_b10(rohan):
    chart, transits, report = rohan
    got = blocks(build_part1(chart, transits, report, "en", vastu=True))
    assert len(got["houses"]["lines"]) == 12 and len(got["glossary"]["lines"]) >= 30
    assert got["vastu"]["link"]["route"] == "/vastu"


@pytest.mark.parametrize("lang", LANGS)
def test_reports_stored_before_part_b_still_print(rohan, lang):
    chart, transits, report = rohan
    part1 = build_part1(chart, transits, report, lang)
    new = {"name": "Rohan", "lang": lang, "part1": part1, "sections": [],
           "birth": chart.birth.model_dump(mode="json")}  # fmt: skip
    title = part1["partb"]["blocks"][0]["title"]
    assert title in pdf.render_html(new, lang)
    old = {k: v for k, v in part1.items() if k != "partb"}
    old["yogas"] = [{k: v for k, v in y.items() if k not in ("strength", "strength_label")} for y in old["yogas"]]
    assert title not in pdf.render_html({**new, "part1": old}, lang)


def _writer(case: dict, lang: str = "en"):
    _, chart, _, report = computed(case)
    return chart, report, partb_section._Writer(chart, report, lang, compute_part_b(chart, report.as_of))


@pytest.fixture(scope="module")
def some():
    return [c for c in cases() if c["birth"]["birth_date"].year <= 2050][:200]


def test_b2_rules_that_keep_the_summary_and_statements_consistent(some):
    """On many charts: a begun window is not "next", a strength is not a house that needs effort, a Mangal dosha
    that is present never prints an unqualified cancelling rule."""
    seen = set()
    for case in some:
        chart, report, writer = _writer(case)
        if window := writer.next_window():
            matter_dates = " ".join(lines(writer.summary()))
            running = window[0] == "window_running"
            assert running == ("already begun" in matter_dates), case["id"]
            assert not (running and "next favourable" in matter_dates), case["id"]
            seen.add(window[0])
        weak = sum(partb_section.needs_effort(chart, h) for h in range(1, 13))
        picked = sorted(range(1, 13), key=lambda h: (partb_section.needs_effort(chart, h),
                                                     -report.house_scores[h - 1], h))[:3]  # fmt: skip
        assert weak > 9 or not any(partb_section.needs_effort(chart, h) for h in picked), case["id"]
        mangal = writer.doshas()["groups"][0]["lines"]
        if writer.b.mangal.status == "present":
            assert not any(x.startswith("The cancelling rule that applies") for x in mangal), case["id"]
    assert seen == {"window", "window_running"}


def test_unknown_time_summary_names_only_what_holds_all_day():
    checked = 0
    for case in cases():
        if case["birth"]["time_accuracy"] != "unknown" or case["birth"]["birth_date"].year > 2050:
            continue
        _, _, writer = _writer(case)
        first, x = writer.birth_line(), writer.b.panchang
        if x.nakshatra is None:
            assert not any(i18n.nakshatra(n, "en") in first for n in range(27)), case["id"]
        if x.moon_sign is None:
            assert not any(i18n.sign(n, "en") in first for n in range(12)), case["id"]
        assert "lagna is not checked" in " ".join(writer.doshas()["groups"][0]["lines"]) or not writer.b.mangal.status
        checked += 1
        if checked == 25:
            break
    assert checked


def test_a_break_in_a_saturn_period_is_not_told_as_none(some):
    for case in some:
        _, report, writer = _writer(case)
        for f in report.findings:
            spans = f.timing
            if (f.id.startswith("saturn_") and spans[0].start <= report.as_of < spans[-1].end
                    and not any(t.start <= report.as_of < t.end for t in spans)):  # fmt: skip
                assert "in a break" in writer.saturn()
                return
    pytest.fail("no case in the sample is in a break")


def test_b6_weak_yoga_is_not_a_major_promise_in_the_body(some):
    weak_told = 0
    for case in some:
        _, chart, _, report = computed(case)
        composer = _Composer(chart, report, Person(first_name="x"), "en")
        for f in report.findings:
            if f.basis.yoga and not f.supporting and (f.basis.yoga, frozenset(f.basis.planets)) in composer.weak_yogas:
                item = next(i for i in composer.yoga_items(f.area) if i.ref == f.id)
                assert item.band == "weak" and item.rank > 1, case["id"]
                weak_told += 1
    assert weak_told
