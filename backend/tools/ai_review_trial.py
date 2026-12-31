"""Try the AI check of premium reports on a fictional person (docs/AI_REVIEW.md).

    python -m backend.tools.ai_review_trial --lang mr --pack OUT          # free: writes the prompt and the report text
    python -m backend.tools.ai_review_trial --lang mr --model claude-haiku-5-5 --most-inr 10 [--mode api|cli]

The first form needs no key; its folder can be opened in one's own Claude to improve the texts themselves, which helps
every report at no price for each. The second spends money on the configured key: it refuses to start when the call
could cost more than --most-inr, and then prints what it found and what it cost.
"""

import argparse
import sys
from datetime import date
from pathlib import Path

from backend.app import service as kundli
from backend.app.ai_review import providers, service
from backend.app.ai_review.apply import apply
from backend.app.complete import builder as complete_builder
from backend.app.config import get_settings
from backend.app.detailed import builder as detailed_builder
from backend.app.detailed.contract import dump
from backend.app.schemas import ProfileData
from engine import compute_chart

AS_OF = date(2026, 12, 22)
# the fictional person of llm_smoke.py
BIRTH = {"birth_date": "1989-03-23", "birth_time": "07:45", "place_name": "Pune", "latitude": 18.5204,
         "longitude": 73.8567}  # fmt: skip


def sample(lang: str, report: str) -> tuple[dict, ProfileData]:
    profile = ProfileData(name="Sneha Patil", gender="female", birth=BIRTH,
                          karma={"activity": "job_private", "experience_years": 12},
                          complete={"marital_status": "married", "children_count": 1})  # fmt: skip
    ctx = detailed_builder.Ctx(
        chart=compute_chart(kundli.birth_input(profile.birth)), birth=profile.birth, name=profile.name, lang=lang,
        as_of=AS_OF, settings={"track": profile.karma.track_input(), "complete": profile.complete,
                               "gender": profile.gender})  # fmt: skip
    builder = complete_builder if report == "complete" else detailed_builder
    return dump(builder.build(ctx)), profile


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--lang", choices=("mr", "hi", "en"), default="mr")
    parser.add_argument("--report", choices=("complete", "detailed"), default="detailed")
    parser.add_argument("--pack", type=Path)
    parser.add_argument("--mode", choices=("api", "cli"), default="api")
    parser.add_argument("--model", choices=providers.MODELS, default=providers.MODELS[0])
    parser.add_argument("--effort", choices=providers.EFFORTS, default="medium")
    parser.add_argument("--most-inr", type=float, default=0.0)
    a = parser.parse_args()
    document, profile = sample(a.lang, a.report)
    given, users = service.prepare(document, profile, AS_OF)
    system = service.system_prompt(a.lang)
    rate = get_settings().usd_inr
    print(f"{len(given.lines)} sentences, {sum(map(len, users)):,} characters in {len(users)} request(s)")
    for model in providers.MODELS:
        most = providers.worst_cost_usd("api", model, system, users) * rate
        print(f"  {model}: at most ₹{most:.2f}, in batches ₹{most / 2:.2f}")
    if a.pack:
        a.pack.mkdir(parents=True, exist_ok=True)
        (a.pack / "PROMPT.md").write_text(system, encoding="utf-8")
        for n, user in enumerate(users, 1):
            (a.pack / f"report_{a.lang}_{n}.txt").write_text(user, encoding="utf-8")
        print(f"written to {a.pack}")
        return 0
    if not get_settings().anthropic_api_key:
        print("ANTHROPIC_API_KEY is not set.")
        return 2
    if providers.worst_cost_usd(a.mode, a.model, system, users) * rate > a.most_inr:
        print("Not started: it could cost more than --most-inr.")
        return 2
    ask = providers.ask_cli if a.mode == "cli" else providers.ask_api
    try:
        reply = ask(a.model, a.effort, system, users)
    except providers.ReviewError as error:
        print(f"failed: {error}")
        return 1
    for item in apply(document, given, reply.answers, a.lang)[1]:
        print(f"\n[{item['severity']}] {item['kind']}: {item['reason']} -> {item['outcome']}\n  - {item['before']}")
        if item["after"]:
            print(f"  + {item['after']}")
    print(f"\n{reply.input_tokens} tokens in, {reply.output_tokens} out: ₹{reply.cost_usd * rate:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
