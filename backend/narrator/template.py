"""Deterministic narrator: composes the analysis from findings and hand-written sentences, with no network call.

Used when LLM_PROVIDER=template (offline, tests, samples)."""

from functools import lru_cache
from pathlib import Path

import yaml

from backend import i18n
from backend.findings import Finding, Report
from backend.findings.scoring import config
from backend.narrator.schema import Analysis, Paragraph, Person, Section, section_ids
from backend.narrator.transit_section import transit_section
from engine.models import Chart


@lru_cache(maxsize=1)
def phrases() -> dict:
    return yaml.safe_load((Path(__file__).parent / "phrases.yaml").read_text(encoding="utf-8"))


def reason(finding: Finding, lang: str) -> str:
    planets = "-".join(i18n.planet(p, lang) for p in finding.basis.planets[:3])
    if finding.basis.yoga:
        label = i18n.name("yogas", finding.basis.yoga, lang)
        return f"({label}: {planets})"
    houses = ", ".join(i18n.house(n, lang) for n in finding.basis.houses)
    return f"({planets}{' - ' if houses else ''}{houses})"


def _with_reason(sentence: str, finding: Finding, lang: str) -> str:
    end = "।" if sentence.endswith("।") else "."
    return f"{sentence.rstrip('.।')} {reason(finding, lang)}{end}"


def _periods(finding: Finding, tone: str, lang: str, limit: int = 3) -> str:
    """Back-to-back periods are shown as one; stubs under two months are left out."""
    merged: list[list] = []
    for t in sorted((t for t in finding.timing if t.tone == tone), key=lambda t: t.start):
        if merged and (t.start - merged[-1][1]).days <= 31:
            merged[-1][1] = max(merged[-1][1], t.end)
        else:
            merged.append([t.start, t.end])
    spans = [f"{i18n.month_year(a, lang)} - {i18n.month_year(b, lang)}" for a, b in merged if (b - a).days >= 60]
    return ", ".join(spans[:limit])


class TemplateNarrator:
    name = "template"

    def narrate(self, chart: Chart, report: Report, person: Person, lang: str, only: list[str] | None = None):
        p = phrases()
        findings = report.by_id()

        def say(*path) -> str:
            node = p
            for key in path:
                node = node[key]
            return node[lang]

        context = say("text", "long_hours") if person.hours_per_day >= 10 else ""

        def area_paragraphs(area: str) -> list[Paragraph]:
            main = findings[f"{area}_overall"]
            out = [
                Paragraph(
                    text=_with_reason(say("areas", area, main.polarity).format(name=person.first_name), main, lang),
                    basis_refs=[main.id],
                )
            ]
            yogas = [f for f in report.findings if f.area == area and f.basis.yoga and not f.supporting]
            # one paragraph per kind of yoga, so the same sentence is not printed twice
            by_kind = {f.plain_key: f for f in sorted(yogas, key=lambda f: f.strength)}
            for f in sorted(by_kind.values(), key=lambda f: -f.strength)[:2]:
                out.append(
                    Paragraph(text=_with_reason(say("yoga", f.plain_key.split(".")[1]), f, lang), basis_refs=[f.id])
                )
            if best := _periods(main, "support", lang):
                out.append(Paragraph(text=say("text", "best_periods").format(periods=best), basis_refs=[main.id]))
            action = say("areas", area, "action").format(context=context if area == "career" else "")
            out.append(Paragraph(text=action, basis_refs=[main.id]))
            return out

        sections = []
        for sid in section_ids(person):
            if only and sid not in only:
                continue
            if sid == "planets_now":
                sections.append(transit_section(chart, report, person, lang))
                continue
            if sid.startswith("question_"):
                question = person.questions[int(sid.split("_")[1]) - 1]
                area = config()["question_areas"][question.category]
                main = findings[f"{area}_overall"]
                tone = report.months[0].tone
                paragraphs = [
                    Paragraph(text=say("text", f"answer_{tone}"), basis_refs=[main.id]),
                    Paragraph(text=_with_reason(say("areas", area, main.polarity).format(name=person.first_name),
                                                main, lang), basis_refs=[main.id]),
                ]  # fmt: skip
                for tone_name, key in (("support", "best_periods"), ("prepare", "slow_periods")):
                    if spans := _periods(main, tone_name, lang):
                        paragraphs.append(Paragraph(text=say("text", key).format(periods=spans), basis_refs=[main.id]))
                paragraphs += [
                    Paragraph(text=say("text", "steps"), basis_refs=[main.id]),
                    Paragraph(text=say("text", "example"), basis_refs=[]),
                ]
                title = f"{say('titles', 'question')}: {question.text}"
            else:
                title = say("titles", sid)
                if sid == "family":
                    paragraphs = area_paragraphs("family") + area_paragraphs("relationships")
                elif sid == "plan_12m":
                    paragraphs = []
                    for month in report.months:
                        lord = month.dasha[-1]
                        line = say("text", "month_line").format(
                            month=i18n.month_year(month.start, lang), tone=say("tone", month.tone),
                            focus=say("focus", lord), habit=say("habit", lord),
                        )  # fmt: skip
                        paragraphs.append(Paragraph(text=line))
                elif sid == "coming_years":
                    paragraphs = [
                        Paragraph(
                            text=say("text", "phase_line").format(
                                start=i18n.month_year(ph.start, lang),
                                end=i18n.month_year(ph.end, lang),
                                tone=say("tone", ph.tone),
                                focus=say("focus", ph.dasha[-1]),
                            )  # fmt: skip
                        )
                        for ph in report.phases
                    ]
                elif sid == "closing":
                    paragraphs = [Paragraph(text=say("text", "closing").format(name=person.first_name))]
                else:
                    paragraphs = area_paragraphs(sid)
                    if sid == "health_mind":
                        for f in report.findings:
                            if f.id.startswith("saturn_"):
                                kind = f.plain_key.split(".")[1]
                                span = f.timing[0]
                                label = i18n.name("terms", kind, lang)
                                dates = f"{i18n.month_year(span.start, lang)} - {i18n.month_year(span.end, lang)}"
                                sentence = say("saturn", kind).rstrip(".।")
                                end = "।" if lang == "hi" else "."
                                paragraphs.insert(
                                    -1, Paragraph(text=f"{sentence} ({label}: {dates}){end}", basis_refs=[f.id])
                                )
                                break
                    if sid == "personality" and chart.time_dependent:
                        paragraphs.insert(0, Paragraph(text=say("text", "unknown_time")))
                    if sid == "personality" and chart.lagna.near_border:
                        paragraphs.append(Paragraph(text=say("text", "near_border")))
            sections.append(Section(id=sid, title=title, paragraphs=paragraphs))
        return Analysis(sections=sections)
