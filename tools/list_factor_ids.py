"""Every weakening factor id the engine and the libraries can emit (change order 15, K2.2). Each emitter holds its
own constant FACTOR_IDS; the rule records are those with a weakening, care or mixed polarity.

python tools/list_factor_ids.py            # counts by group
python tools/list_factor_ids.py --all      # every id
"""

import importlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.karma import library  # noqa: E402

WEAKENING = ("weakening", "care", "mixed")
EMITTERS = {
    name: importlib.import_module(path) for name, path in (
        ("personality", "engine.karma.personality"), ("career_facts", "engine.career.facts"),
        ("career_yogas", "engine.career.yogas"), ("strength", "engine.depth.strength"),
        ("houses", "engine.depth.houses"), ("yogas", "engine.partb.yogas"), ("doshas", "engine.partb.doshas"),
        ("timeline", "engine.depth.timeline"), ("saturn", "engine.detailed.saturn"),
        ("gochara", "engine.detailed.gochara"), ("birth", "engine.detailed.birthflags"),
        ("findings", "backend.findings.builder"), ("report_cards", "backend.narrator.karma_cards"),
        ("patrika", "backend.app.detailed.cards"),
        ("complete", "engine.complete.income"),
    )
}  # fmt: skip
# the narrator's question conditions are read from its source: the kinds are literals there
QA_SOURCE = ROOT / "backend" / "narrator" / "qa.py"


def rule_factor_ids() -> list[str]:
    """Practices (rm.*) are not factors."""
    return sorted(i for i, r in library._records().items()
                  if r.get("polarity") in WEAKENING and not i.startswith("rm."))  # fmt: skip


def qa_factor_ids() -> list[str]:
    kinds = set(re.findall(r'"(c_[a-z_]+)"', QA_SOURCE.read_text(encoding="utf-8")))
    return sorted(f"c.qa.{k}" for k in kinds)


def groups() -> dict[str, list[str]]:
    out = {"rules": rule_factor_ids(), "qa": qa_factor_ids()}
    out |= {name: list(module.FACTOR_IDS) for name, module in EMITTERS.items()}
    return out


def condition_ids() -> list[str]:
    return sorted({i for name, ids in groups().items() if name != "rules" for i in ids})


def main() -> int:
    found = groups()
    for name, ids in found.items():
        if "--all" in sys.argv:
            print("\n".join(ids))
        else:
            print(f"{name}: {len(ids)}")
    if "--all" not in sys.argv:
        print(f"distinct: {len({i for ids in found.values() for i in ids})}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
