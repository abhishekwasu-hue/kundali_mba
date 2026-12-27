"""Settings: config/karma.yaml."""

from functools import lru_cache
from pathlib import Path

import yaml

PATH = Path(__file__).resolve().parents[2] / "config" / "karma.yaml"


@lru_cache
def load_settings() -> dict:
    return yaml.safe_load(PATH.read_text(encoding="utf-8"))
