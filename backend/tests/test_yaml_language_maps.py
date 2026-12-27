"""An unquoted comma inside a YAML flow map ({mr: a, b, hi: ...}) silently cuts the sentence in two: the rest
becomes a key without a value. No language map in the repository may hold one."""

from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
FILES = sorted(p for folder in ("backend", "content", "engine", "config") for p in (ROOT / folder).rglob("*.yaml"))
LANGS = {"mr", "hi", "en"}


def _cut(value, where: str):
    if isinstance(value, dict):
        if LANGS & set(value):
            yield from (f"{where}: cut off before {k!r}" for k, v in value.items() if v is None and k not in LANGS)
        for key, item in value.items():
            yield from _cut(item, f"{where}.{key}")
    elif isinstance(value, list):
        for i, item in enumerate(value):
            yield from _cut(item, f"{where}.{i}")


@pytest.mark.parametrize("path", FILES, ids=lambda p: str(p.relative_to(ROOT)))
def test_no_sentence_is_cut_at_a_comma(path):
    assert not list(_cut(yaml.safe_load(path.read_text(encoding="utf-8")), path.name))
