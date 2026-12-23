"""Module switches: config/features.yaml, overridden by the `feature_flags` table."""

import logging
from functools import lru_cache
from pathlib import Path

import yaml
from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.config import get_settings
from backend.app.db import FeatureFlag, session

log = logging.getLogger(__name__)
DEFAULT_FILE = Path(__file__).resolve().parents[2] / "config" / "features.yaml"


@lru_cache(maxsize=4)
def _from_file(path: str) -> dict[str, bool]:
    if not Path(path).is_file():
        log.error("feature file is missing: every module without a table override is off")
        return {}
    return {str(k): v is True for k, v in (yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}).items()}


def database():
    with session() as db:
        yield db


def file_flag(name: str) -> bool:
    return _from_file(get_settings().features_file or str(DEFAULT_FILE)).get(name, False)


def flags(db: Session) -> dict[str, bool]:
    result = dict(_from_file(get_settings().features_file or str(DEFAULT_FILE)))
    result.update({row.name: row.enabled for row in db.scalars(select(FeatureFlag))})
    return result


def enabled(db: Session, name: str) -> bool:
    return flags(db).get(name, False)  # an unknown flag is off


def feature(name: str):
    """Route dependency: a module that is off answers 404 featureOff."""

    def check(db: Session = Depends(database)) -> None:  # noqa: B008
        if not enabled(db, name):
            raise HTTPException(404, "featureOff")

    return Depends(check)


def any_feature(*names: str):
    """Route dependency: at least one of these modules is on."""

    def check(db: Session = Depends(database)) -> None:  # noqa: B008
        if not any(enabled(db, name) for name in names):
            raise HTTPException(404, "featureOff")

    return Depends(check)
