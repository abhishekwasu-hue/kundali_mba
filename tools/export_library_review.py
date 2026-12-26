"""Write the Marathi and Hindi interpretation libraries as Markdown for a reader to mark, in docs/review/.

    python tools/export_library_review.py [--check]     # --check fails when the files are out of date
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import yaml  # noqa: E402

from backend.narrator.library import BANDS, expected_keys  # noqa: E402
from backend.narrator.library import ROOT as CONTENT  # noqa: E402
from engine.depth import rules  # noqa: E402

OUT = ROOT / "docs" / "review"
TITLES = {
    "planet_in_house": ("ग्रह भावात (planet in house)", "ग्रह भाव में (planet in house)"),
    "planet_in_sign": ("ग्रह राशीत (planet in sign)", "ग्रह राशि में (planet in sign)"),
    "house_lord": ("भावेश (house lord)", "भावेश (house lord)"),
    "condition": ("ग्रहस्थिती (dignity, combust, retrograde)", "ग्रह की स्थिति (dignity, combust, retrograde)"),
    "yoga": ("योग (yoga)", "योग (yoga)"),
    "dasha": ("दशा (dasha)", "दशा (dasha)"),
    "transit": ("गोचर (transit)", "गोचर (transit)"),
    "sav": ("सर्वाष्टकवर्ग (SAV)", "सर्वाष्टकवर्ग (SAV)"),
    "work": ("काम आणि दिनक्रम (work and habits)", "काम और दिनचर्या (work and habits)"),
    "topics": ("प्रश्नांचे विषय (question topics)", "प्रश्नों के विषय (question topics)"),
}
BAND_NAMES = {
    "mr": {"strong": "बलवान", "medium": "मध्यम", "weak": "दुर्बल"},
    "hi": {"strong": "बलवान", "medium": "मध्यम", "weak": "कमज़ोर"},
}
HEADER = {
    "mr": "# मराठी ग्रंथसंग्रह तपासणी\n\nकसे तपासायचे: `HOW_TO_REVIEW.md`.",
    "hi": "# हिंदी पाठ-संग्रह की जाँच\n\nजाँच कैसे करें: `HOW_TO_REVIEW.md`.",
}


def markdown(lang: str) -> str:
    lines = [HEADER[lang]]
    for name, keys in expected_keys().items():
        data = yaml.safe_load((CONTENT / lang / f"{name}.yaml").read_text(encoding="utf-8"))
        lines += ["", f"## {TITLES[name][0 if lang == 'mr' else 1]}"]
        for key in keys:
            lines += ["", f"### {key}"]
            for band in BANDS:
                lines += ["", f"**{BAND_NAMES[lang][band]} ({band})**", ""]
                lines += [f"- [{key}.{band}.{i}] {text}" for i, text in enumerate(data[key][band], 1)]
    return "\n".join(lines) + "\n"


CLASSICAL_HEADER = {
    "mr": "# शास्त्रीय नियम (क्रम ११) तपासणी\n\nप्रत्येक नियमाचा मजकूर आणि कृती; संदर्भ व वाचन-स्थिती कंसात.",
    "hi": "# शास्त्रीय नियम (क्रम ११) जाँच\n\nहर नियम का पाठ और कृति; संदर्भ और पढ़ने की स्थिति कोष्ठक में।",
}


def classical(lang: str) -> str:
    """The classical rule data (bhava lords, nakshatra, Jaimini, avastha, dasha results) in one language."""
    lines = [CLASSICAL_HEADER[lang]]
    for name in rules.FILES:
        lines += ["", f"## {name}", ""]
        for r in rules.load(name):
            src = r.get("source") or {}
            where = f"{src.get('work')} {src.get('chapter')}.{src.get('verses') or '-'}, {src.get('status')}"
            lines.append(f"- [{r['id']}] {r['text'][lang]} -> {(r.get('action') or {}).get(lang, '')} ({where})")
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    stale = []
    pages = [(f"library_{lang}.md", markdown(lang)) for lang in ("mr", "hi")]
    pages += [(f"classical_rules_{lang}.md", classical(lang)) for lang in ("mr", "hi")]
    for name, text in pages:
        path = OUT / name
        if "--check" in argv:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                stale.append(path.name)
        else:
            path.write_text(text, encoding="utf-8")
            print(f"wrote {path.name}")
    if stale:
        print(f"out of date: {', '.join(stale)} (run python tools/export_library_review.py)")
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
