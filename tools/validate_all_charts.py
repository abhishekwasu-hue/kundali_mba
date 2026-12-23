"""The all-charts validator: the rules report of EVERY golden chart, in three languages, through the validator.

    python tools/validate_all_charts.py [YYYY-MM-DD]      # report date, default 2026-12-22

tools/make_samples.py builds the nine review samples; this covers the whole golden set, border lagnas included,
and writes nothing. Exit code 1 when a report has a problem or cannot be built.
"""

import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.app.schemas import KundliRequest  # noqa: E402
from backend.app.service import compute, person_of  # noqa: E402
from backend.narrator.composer import RulesNarrator  # noqa: E402
from backend.narrator.validator import validate  # noqa: E402
from tests.golden.charts import rows  # noqa: E402
from tools.make_samples import NAMES, PROFILES, QUESTIONS  # noqa: E402


def main() -> int:
    as_of = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date(2026, 12, 22)
    # engine-only rows born after the report date are not births a report can be written for
    charts = [r for r in rows() if date.fromisoformat(r["date"]) <= as_of]
    skipped, checked, failed = len(rows()) - len(charts), 0, 0
    for number, row in enumerate(charts):
        for lang, names in NAMES.items():
            category, question = QUESTIONS[lang][number % 3]
            birth = {"birth_date": row["date"], "birth_time": row["time"], "place_name": row["place"].title(),
                     "latitude": row["lat"], "longitude": row["lon"]}  # fmt: skip
            checked += 1
            try:
                data = KundliRequest(name=names[number % 3], lang=lang, consent_age=True, consent_storage=True,
                                     karma=PROFILES[number % 3], birth=birth,
                                     questions=[{"category": category, "text": question}])  # fmt: skip
                chart, transits, report = compute(data.birth, as_of)
                person = person_of(data)
                analysis = RulesNarrator().narrate(chart, report, person, lang)
                problems = validate(analysis, lang, chart, transits, report, person)
            except Exception as error:  # noqa: BLE001 - report every chart, do not stop at the first
                problems = [f"{type(error).__name__}: {error}"]
            if problems:
                failed += 1
                print(row["id"], lang, problems[:3])
    print(f"{len(charts)} charts x {len(NAMES)} languages = {checked} reports, {failed} with problems;"
          f" {skipped} future-dated charts skipped")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
