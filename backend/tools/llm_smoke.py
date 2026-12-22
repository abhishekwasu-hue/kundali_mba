"""One real report with the Claude narrator: validator, PDF and cost. It spends money on the configured key.

    python -m backend.tools.llm_smoke --lang mr [--out docs/samples/llm]

Exit codes: 0 = report written and every section passed, 1 = something failed, 2 = no API key.
"""

import argparse
import sys
from datetime import date
from pathlib import Path

from backend.app import service
from backend.app.config import get_settings
from backend.app.part1 import build_part1
from backend.app.pdf import render_pdf
from backend.app.schemas import KundliRequest
from backend.narrator.llm import LLMNarrator, NarrationError
from backend.narrator.template import TemplateNarrator
from backend.narrator.validator import validate

ROOT = Path(__file__).resolve().parents[2]
AS_OF = date(2026, 12, 22)
# golden chart 1989-03-23_pune (tests/golden/oracle/); the person is fictional
BIRTH = {"birth_date": "1989-03-23", "birth_time": "07:45", "place_name": "Pune", "latitude": 18.5204,
         "longitude": 73.8567}  # fmt: skip
PEOPLE = {
    "mr": ("स्नेहा पाटील", "कामात प्रगतीसाठी मी काय करावे?"),
    "hi": ("नेहा शर्मा", "काम में तरक्की के लिए मैं क्या करूँ?"),
    "en": ("Asha Rao", "What should I do to grow at work?"),
}


def request_for(lang: str) -> KundliRequest:
    name, question = PEOPLE[lang]
    return KundliRequest(
        name=name, lang=lang, consent_age=True, consent_storage=True, birth=BIRTH,
        karma={"activity": "job_private", "hours_per_day": 9, "goals": ["goal_career"]},
        questions=[{"category": "career", "text": question}],
    )  # fmt: skip


def main(argv: list[str] | None = None, narrator=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--lang", required=True, choices=sorted(PEOPLE))
    parser.add_argument("--out", type=Path, default=ROOT / "docs" / "samples" / "llm")
    args = parser.parse_args(argv)

    settings = get_settings()
    if narrator is None:
        if not settings.anthropic_api_key:
            print("ANTHROPIC_API_KEY is not set: nothing was sent and nothing was spent. "
                  "Put the key in .env (or export it) and run again.", file=sys.stderr)  # fmt: skip
            return 2
        narrator = LLMNarrator(settings.llm_model_analysis, settings.llm_model_simple, settings.llm_effort,
                               api_key=settings.anthropic_api_key)  # fmt: skip
    data = request_for(args.lang)
    chart, transits, report = service.compute(data.birth, AS_OF)
    person = service.person_of(data)
    try:
        narration = narrator.narrate(chart, transits, report, person, args.lang, fallback=TemplateNarrator())
    except NarrationError as error:
        print(f"the narrator failed: {error} ({error.__cause__ or 'no further detail'})", file=sys.stderr)
        return 1

    problems = validate(narration.analysis, args.lang, chart, transits, report, person)
    document = {
        "name": data.name, "birth": data.birth.model_dump(mode="json"),
        "sections": narration.analysis.model_dump()["sections"],
        "part1": build_part1(chart, transits, report, args.lang),
    }  # fmt: skip
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / f"llm_{args.lang}.pdf"
    path.write_bytes(render_pdf(document, args.lang, "light"))

    total = 0.0
    for row in service.usage_by_model(narration.usage, settings.usd_inr):
        total += row["cost_inr"]
        print(f"{row['model']}: input {row['input_tokens']}, output {row['output_tokens']}, "
              f"cached {row['cached_tokens']} tokens, INR {row['cost_inr']:.2f}")  # fmt: skip
    print(f"total cost: INR {total:.2f} (at {settings.usd_inr} INR per USD)")
    print(f"PDF: {path}")
    if narration.replaced_sections:
        print(f"replaced by template text after failing twice: {', '.join(narration.replaced_sections)}")
    print(f"validator: {problems or 'all sections pass'}")
    return 1 if problems or narration.replaced_sections else 0


if __name__ == "__main__":
    sys.exit(main())
