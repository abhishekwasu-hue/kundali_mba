"""Generate backend/i18n/{mr,hi,en}.json and app/lib/l10n/app_{mr,hi,en}.arb from backend/i18n/strings.yaml.

    python backend/tools/gen_i18n.py [--check]
"""

import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
LANGS = ("mr", "hi", "en")


def outputs() -> dict[Path, str]:
    source = yaml.safe_load((ROOT / "backend/i18n/strings.yaml").read_text(encoding="utf-8"))
    result = {}
    for index, lang in enumerate(LANGS):
        plain, arb = {}, {"@@locale": lang}
        for key, values in source.items():
            if len(values) != len(LANGS) or not all(str(v).strip() for v in values):
                raise SystemExit(f"{key}: needs a non-empty value in all of {LANGS}")
            plain[key] = arb[key] = values[index]
            if names := re.findall(r"\{(\w+)\}", values[2]):
                if sorted(names) != sorted(re.findall(r"\{(\w+)\}", values[index])):
                    raise SystemExit(f"{key}: placeholders differ in {lang}")
                arb[f"@{key}"] = {"placeholders": {n: {"type": "String"} for n in names}}
        result[ROOT / f"backend/i18n/{lang}.json"] = json.dumps(plain, ensure_ascii=False, indent=1) + "\n"
        result[ROOT / f"app/lib/l10n/app_{lang}.arb"] = json.dumps(arb, ensure_ascii=False, indent=1) + "\n"
    return result


def main() -> int:
    check = "--check" in sys.argv
    stale = [p for p, text in outputs().items() if not p.exists() or p.read_text(encoding="utf-8") != text]
    for path in stale:
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(outputs()[path], encoding="utf-8")
        print(("out of date: " if check else "wrote ") + str(path.relative_to(ROOT)))
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(main())
