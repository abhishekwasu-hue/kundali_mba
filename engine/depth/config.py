"""Settings of the depth engines: config/depth.yaml, with optional overrides."""

from functools import lru_cache
from pathlib import Path

import yaml

PATH = Path(__file__).resolve().parents[2] / "config" / "depth.yaml"


@lru_cache
def _defaults() -> dict:
    return yaml.safe_load(PATH.read_text(encoding="utf-8"))


def _merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for key, value in over.items():
        out[key] = _merge(out[key], value) if isinstance(value, dict) and isinstance(out.get(key), dict) else value
    return out


def load_settings(overrides: dict | None = None) -> dict:
    return _merge(_defaults(), overrides or {})
