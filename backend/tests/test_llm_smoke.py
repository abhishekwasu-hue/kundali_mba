"""The smoke command, with a fake narrator: no key, no network."""

import pytest

from backend.app import config
from backend.tests.test_report_storage import FakeClaude
from backend.tools import llm_smoke


@pytest.fixture(autouse=True)
def settings(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    config.get_settings.cache_clear()
    yield
    config.get_settings.cache_clear()


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_without_a_key_it_says_so_and_sends_nothing(lang, capsys, tmp_path):
    assert llm_smoke.main(["--lang", lang, "--out", str(tmp_path)]) == 2
    assert "ANTHROPIC_API_KEY is not set" in capsys.readouterr().err
    assert not list(tmp_path.iterdir())


def test_writes_the_pdf_and_prints_tokens_and_cost(capsys, tmp_path):
    assert llm_smoke.main(["--lang", "mr", "--out", str(tmp_path)], narrator=FakeClaude()) == 0
    out = capsys.readouterr().out
    assert "claude-opus-5-6: input 160, output 220, cached 50 tokens, INR" in out
    assert "total cost: INR" in out and "all sections pass" in out
    assert (tmp_path / "llm_mr.pdf").read_bytes().startswith(b"%PDF")
