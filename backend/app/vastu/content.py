"""Texts and data of content/vastu, the engine behind them, and the wording check on what leaves the server."""

import importlib
from functools import lru_cache
from pathlib import Path

import yaml
from fastapi import HTTPException

from backend import i18n
from backend.narrator.validator import vastu_problems

ROOT = Path(__file__).resolve().parents[3] / "content" / "vastu"


def engine():
    """engine.vastu, loaded when first needed."""
    try:
        return importlib.import_module("engine.vastu")
    except ModuleNotFoundError as error:
        raise HTTPException(503, "busy") from error


@lru_cache(maxsize=1)
def library():
    return engine().load_library(str(ROOT))


@lru_cache(maxsize=16)
def _yaml(path: str):
    file = ROOT / path
    return yaml.safe_load(file.read_text(encoding="utf-8")) if file.is_file() else {}


def text(text_id: str | None, lang: str) -> str:
    """The text of an id in `lang`; English while a translation is missing."""
    if not text_id:
        return ""
    return _yaml(f"text/{lang}.yaml").get(text_id) or _yaml("text/en.yaml").get(text_id) or ""


def disclaimer(lang: str) -> str:
    return i18n.t("vastuDisclaimer", lang)


def clean_basis(basis, lang: str = "en"):
    """A citation as it may leave the server: never a variant marked `internal`, nor words that the wording check
    refuses (a source may state a fear). What was not checked in the source carries no chapter, verse or pages, so
    that it can be shown as a traditional guideline only. The source's own words (`quote`) are English, so only an
    English reply has them. `says` of a variant stays `{mr, hi, en}`."""
    if not isinstance(basis, dict):
        return basis

    def ok(value, language: str = "en") -> bool:
        return not (isinstance(value, str) and vastu_problems(value, language))

    unread = ("chapter", "verse", "page", "pages", "quote")
    out = {k: v for k, v in basis.items() if k != "variants" and ok(v)}
    if not basis.get("verified", True):
        out = {k: v for k, v in out.items() if k not in unread}
    if lang != "en":
        out.pop("quote", None)
        if not str(out.get("verse") or "0")[0].isdigit():
            out.pop("verse")
    variants = []
    for item in basis.get("variants") or []:
        if item.get("internal") or item.get("text") == "open_point":
            continue
        kept = {k: v for k, v in item.items() if k in ("text", "ref", "pages", "verified") and ok(v)}
        if item.get("verified") is False:
            kept = {k: v for k, v in kept.items() if k not in ("ref", "pages")}
        says = item.get("says")
        if isinstance(says, dict):
            kept["says"] = {language: words for language, words in says.items() if ok(words, language)}
        variants.append(kept)
    return out | {"variants": variants}


def resolve(value, lang: str):
    """A copy of an engine reply with `text` beside every `text_id` (and the like) and the citations checked."""
    if isinstance(value, list):
        return [resolve(v, lang) for v in value]
    if not isinstance(value, dict):
        return value
    out = {k: clean_basis(v, lang) if k == "basis" else resolve(v, lang) for k, v in value.items()}
    for key, to in (("text_id", "text"), ("step_text_id", "step_text"), ("fear_rewrite", "fear_rewrite_text")):
        if value.get(key):
            out[to] = text(value[key], lang)
    if value.get("step_text_id") and value.get("step_text_id") == value.get("fear_rewrite"):
        out.pop("fear_rewrite_text")  # the practical step is that very text
    return out


def rules_by_id() -> dict[str, dict]:
    found = {}
    for file in sorted((ROOT / "rules").glob("*.yaml")):
        found.update({r["id"]: r for r in _yaml(f"rules/{file.name}")})
    return found


def site_guide(lang: str) -> dict:
    guide, rules = _yaml("site_guide.yaml"), rules_by_id()
    head = {k.removesuffix("_id"): text(v, lang) for k, v in guide.items() if k.endswith("_id")}
    steps = []
    for step in guide["steps"]:
        steps.append(
            {
                "id": step["id"],
                "site_test": step.get("site_test"),
                "title": text(step["title_id"], lang),
                "how": text(step["how_id"], lang),
                "meaning": text(step["meaning_id"], lang),
                "options": [{"value": o["value"], "label": text(o["label_id"], lang)} for o in step.get("options", [])],
                "rules": [
                    {
                        "rule_id": i,
                        "text": text(rules[i]["text_id"], lang),
                        "basis": clean_basis(rules[i]["basis"], lang),
                        "source_type": rules[i]["source_type"],
                    }
                    for i in step["rule_ids"]
                    if i in rules
                ],
            }
        )
    return head | {"steps": steps}


def ayadi_view(result: dict, lang: str) -> dict:
    """An Ayadi reply of the engine in one language: the name and meaning of each value, and the rules behind the
    aya-vyaya, yoni and birth-star checks."""
    rules = rules_by_id()
    values = {}
    for key, value in result["values"].items():
        label, names = value.get("label") or {}, value.get("names") or {}
        values[key] = {k: v for k, v in value.items() if k not in ("label", "names")} | {
            "label": label.get(lang) or label.get("en") or key,
            "name": names.get(lang) or names.get("en") or "",
            "text": text(value.get("name_key"), lang),
        }
    notes = [
        {"rule_id": i, "text": text(rules[i]["text_id"], lang), "basis": clean_basis(rules[i]["basis"], lang),
         "source_type": rules[i]["source_type"]}
        for i in result.get("rule_ids", []) if i in rules
    ]
    if relation := result.get("nakshatra_relation"):
        rule = rules.get(relation.get("rule_id"))
        result = result | {"nakshatra_relation": relation | ({"text": text(rule["text_id"], lang)} if rule else {})}
    if result.get("length_shorter"):
        result = result | {"length_text": text("vastu.ayadi.length_breadth", lang)}
    return resolve(result | {"values": values}, lang) | {"notes": notes}
