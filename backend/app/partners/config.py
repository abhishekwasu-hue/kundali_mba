"""config/partners.yaml and config/rites.yaml."""

from functools import lru_cache
from pathlib import Path

import yaml

CONFIG = Path(__file__).resolve().parents[3] / "config"


@lru_cache(maxsize=2)
def _load(name: str) -> dict:
    return yaml.safe_load((CONFIG / name).read_text(encoding="utf-8"))


def partners_config() -> dict:
    return _load("partners.yaml")


def rites_file() -> dict[str, dict]:
    return _load("rites.yaml")["rites"]
