"""Schema and duplicate check for content/guidance/*.yaml (docs/modules/guidance.md)."""

import re
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

from backend.narrator.validator import contains, word_list  # noqa: E402

LANGS = ("mr", "hi", "en")


def problems(paths) -> list[str]:
    out, keys, seen = [], Counter(), Counter()
    for path in paths:
        for r in yaml.safe_load(Path(path).read_text(encoding="utf-8")) or []:
            k = r.get("key", "?")
            keys[k] += 1
            if not isinstance(r.get("rule_ids"), list) or not r.get("topic") or not r.get("meaning_en"):
                out.append(f"{k}: rule_ids, topic and meaning_en are needed")
            for field, low, high in (("alt", 3, 9), ("actions", 1, 3)):
                value = r.get(field) or {}
                sizes = {len(value.get(lang) or []) for lang in LANGS}
                if len(sizes) != 1 or not low <= min(sizes) <= high:
                    out.append(f"{k}: {field} needs {low}-{high} items, the same number in mr, hi and en")
                for lang in LANGS:
                    for text in value.get(lang) or []:
                        # fear, death, disease, cure and guarantee words: the report's list and the stricter Vastu one
                        lists = word_list("banned", lang) + word_list("banned_vastu", lang)
                        bad = [w for w in lists if contains(str(text), w)]
                        if bad:
                            out.append(f"{k}: {field} {lang}: banned word {bad[0]}")
                        seen[(field, lang, re.sub(r"\W+", " ", str(text).lower()).strip())] += 1
    out += [f"{k}: key repeated" for k, n in keys.items() if n > 1]
    out += [f"{f} {lang}: same text {n} times: {t[:80]}" for (f, lang, t), n in seen.items() if n > 1]
    return out


if __name__ == "__main__":
    found = problems(sys.argv[1:] or sorted((ROOT / "content" / "guidance").glob("*.yaml")))
    print("\n".join(found[:60]) or "ok")
    sys.exit(1 if found else 0)
