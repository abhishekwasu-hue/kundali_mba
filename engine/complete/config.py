"""config/report_complete.yaml."""

from functools import lru_cache
from pathlib import Path

import yaml

PATH = Path(__file__).resolve().parents[2] / "config" / "report_complete.yaml"


@lru_cache
def load() -> dict:
    return yaml.safe_load(PATH.read_text(encoding="utf-8"))
