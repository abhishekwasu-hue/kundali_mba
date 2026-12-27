"""Baby names by the birth nakshatra pada (PROMPT 17 B3). The list is data/names/names.yaml."""

from functools import lru_cache
from pathlib import Path

import yaml

from backend import i18n
from engine import namakshar

FILE = Path(__file__).resolve().parents[3] / "data" / "names" / "names.yaml"


@lru_cache(maxsize=1)
def data() -> dict:
    return yaml.safe_load(FILE.read_text(encoding="utf-8"))


def view(row: dict, lang: str) -> dict:
    return {"id": row["id"], "name": row["name"][lang], "meaning": row["meaning"][lang], "syllable": row["syllable"],
            "gender": row["gender"], "source": row["source"]}  # fmt: skip


def search(lang: str, syllables: list[str] | None = None, gender: str | None = None, q: str = "") -> list[dict]:
    q = q.strip().lower()
    out = []
    for row in data()["names"]:
        if syllables is not None and not any(namakshar.same(row["syllable"], s) for s in syllables):
            continue
        if gender and row["gender"] not in (gender, "unisex"):
            continue
        if q and not any(q in text.lower() for text in (*row["meaning"].values(), *row["name"].values())):
            continue
        out.append(view(row, lang))
    return out


def by_id(ids: list[str], lang: str) -> list[dict]:
    rows = {r["id"]: r for r in data()["names"]}
    return [view(rows[i], lang) for i in ids if i in rows]


def of_birth(panchang, lang: str) -> dict:
    """`panchang`: engine.partb.panchang.birth_panchang. A value an unknown birth time leaves open is None there."""
    nak, pada = panchang.nakshatra, panchang.pada
    notes, syllables = [], []
    if nak is None:
        notes.append(i18n.t("p17NamesTimeNeeded", lang))
    else:
        syllables = [namakshar.syllable(nak, pada)] if pada else list(namakshar.SYLLABLES[nak])
        if not pada:
            notes.append(i18n.t("p17NamesPadaUnknown", lang))
    return {"nakshatra": nak, "nakshatra_name": i18n.nakshatra(nak, lang) if nak is not None else None,
            "pada": pada, "syllables": syllables, "notes": notes}  # fmt: skip
