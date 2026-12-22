"""Build 3 sample kundlis per language from the golden set, validate them and write the PDFs to docs/samples/.

    CHROMIUM_PATH=... python tools/make_samples.py [--check]     # --check validates without writing PDFs

The text comes from the fixed templates (no LLM), so the files are reproducible for a given date.
"""

import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.app.part1 import build_part1  # noqa: E402
from backend.app.pdf import render_pdf  # noqa: E402
from backend.app.schemas import KundliRequest  # noqa: E402
from backend.app.service import compute, person_of  # noqa: E402
from backend.narrator.template import TemplateNarrator  # noqa: E402
from backend.narrator.validator import validate  # noqa: E402
from tests.golden.charts import CITIES  # noqa: E402

AS_OF = date(2026, 12, 22)
# (golden chart date, time, city); fictional births
CHARTS = [("1942-09-01", "00:30", "pune"), ("1912-06-04", "08:30", "mumbai"), ("1932-02-29", "14:15", "hyderabad")]
NAMES = {
    "mr": ["आशा देशमुख", "विनायक जोशी", "मीरा कुलकर्णी"],
    "hi": ["सुनीता वर्मा", "रमेश गुप्ता", "कविता सिंह"],
    "en": ["Asha Rao", "Vinay Menon", "Meera Iyer"],
}
QUESTIONS = {
    "mr": [("money", "माझी बचत कशी वाढेल?"), ("education", "पुढील शिक्षणासाठी चांगला काळ कोणता?"),
           ("business", "नवीन व्यवसाय कधी सुरू करावा?")],
    "hi": [("money", "मेरी बचत कैसे बढ़ेगी?"), ("education", "आगे की पढ़ाई के लिए अच्छा समय कौन-सा है?"),
           ("business", "नया व्यवसाय कब शुरू करूँ?")],
    "en": [("money", "How can my savings grow?"), ("education", "When is a good time for further study?"),
           ("business", "When should I start a new business?")],
}  # fmt: skip
PROFILES = [
    {"activity": "homemaker", "goals": ["goal_finance", "goal_family"], "hours_per_day": 11},
    {"activity": "student", "goals": ["goal_education", "goal_skill"], "hours_per_day": 7},
    {"activity": "farming", "goals": ["goal_business", "goal_fitness"], "hours_per_day": 9},
]


def main() -> int:
    check = "--check" in sys.argv
    out = ROOT / "docs" / "samples"
    out.mkdir(parents=True, exist_ok=True)
    failures = 0
    for lang, names in NAMES.items():
        for i, ((day, at, city), name) in enumerate(zip(CHARTS, names, strict=True)):
            latitude, longitude = CITIES[city]
            category, question = QUESTIONS[lang][i]
            data = KundliRequest(
                name=name, lang=lang, consent_age=True, consent_storage=True, karma=PROFILES[i],
                questions=[{"category": category, "text": question}],
                birth={"birth_date": day, "birth_time": at, "place_name": city.title(), "latitude": latitude,
                       "longitude": longitude},
            )  # fmt: skip
            chart, transits, report = compute(data.birth, AS_OF)
            person = person_of(data)
            analysis = TemplateNarrator().narrate(chart, report, person, lang)
            problems = validate(analysis, lang, chart, transits, report, person)
            failures += bool(problems)
            print(f"{lang} {i + 1}: {problems or 'OK'}")
            if check:
                continue
            document = {
                "name": name, "birth": data.birth.model_dump(mode="json"),
                "sections": analysis.model_dump()["sections"], "part1": build_part1(chart, transits, report, lang),
            }  # fmt: skip
            theme = "dark" if i == 2 else "light"
            (out / f"sample_{lang}_{i + 1}_{theme}.pdf").write_bytes(render_pdf(document, lang, theme))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
