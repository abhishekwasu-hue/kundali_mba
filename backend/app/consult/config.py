"""config/consult.yaml with the owner's overrides (settings table, keys "consult:<name>")."""

import json
from functools import lru_cache
from pathlib import Path

import yaml
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.config import get_settings
from backend.app.money.models import MoneySetting

DEFAULT_FILE = Path(__file__).resolve().parents[3] / "config" / "consult.yaml"
PREFIX = "consult:"


@lru_cache(maxsize=4)
def _from_file(path: str) -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def consult(db: Session) -> dict:
    result = dict(_from_file(get_settings().consult_file or str(DEFAULT_FILE)))
    for row in db.scalars(select(MoneySetting).where(MoneySetting.key.startswith(PREFIX))):
        result[row.key.removeprefix(PREFIX)] = json.loads(row.value)
    return result
