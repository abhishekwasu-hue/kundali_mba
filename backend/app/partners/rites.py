"""The rites catalogue: config/rites.yaml with the admin's changes (`RiteSetting`) on top."""

import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.partners.config import _load
from backend.app.partners.models import RiteSetting

# what staff may replace (RiteSetting.data)
EDITABLE = ("names", "description", "family_samagri", "purohit_samagri")


def samagri_names() -> dict[str, dict]:
    return _load("rites.yaml").get("samagri", {})


def _merged(key: str, base: dict, setting: RiteSetting | None) -> dict:
    out = {"key": key, "active": True, **base}
    if setting is not None:
        out |= {"min_paise": setting.min_paise, "max_paise": setting.max_paise, "active": setting.active}
        if setting.data:
            out |= {k: v for k, v in json.loads(setting.data).items() if k in EDITABLE}
    return out


def catalogue(db: Session) -> list[dict]:
    """Every rite of the file, in file order, inactive ones included."""
    settings = {s.rite_key: s for s in db.scalars(select(RiteSetting))}
    return [_merged(k, v, settings.get(k)) for k, v in _load("rites.yaml")["rites"].items()]


def rite(db: Session, key: str) -> dict | None:
    base = _load("rites.yaml")["rites"].get(key)
    return None if base is None else _merged(key, base, db.get(RiteSetting, key))


def view(row: dict, lang: str) -> dict:
    """A rite as the app shows it: samagri as words in the reader's language."""
    words = samagri_names()

    def said(keys):
        return [words.get(k, {}).get(lang, k) for k in keys]

    return {
        "key": row["key"], "name": row["names"][lang], "names": row["names"], "description": row["description"][lang],
        "duration_minutes": row["duration_minutes"], "places": row["places"], "needs_muhurta": row["needs_muhurta"],
        "muhurta_activity": row["muhurta_activity"], "family_samagri": said(row["family_samagri"]),
        "purohit_samagri": said(row["purohit_samagri"]), "min_paise": row["min_paise"], "max_paise": row["max_paise"],
    }  # fmt: skip
