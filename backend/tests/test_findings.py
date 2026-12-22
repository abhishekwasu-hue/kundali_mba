from datetime import date

from backend.findings.scoring import config, house_score
from backend.tests.conftest import TODAY


def test_weights_add_to_one():
    cfg = config()
    assert abs(sum(cfg["house_score"].values()) - 1) < 1e-9 and abs(sum(cfg["finding"].values()) - 1) < 1e-9


def test_every_finding_is_sourced_and_attention_has_a_remedy(cases):
    for _, _, report in cases:
        assert len({f.id for f in report.findings}) == len(report.findings)
        for f in report.findings:
            assert f.basis.rule_source
            assert 0 <= f.strength <= 1
            if f.polarity == "attention":
                assert f.remedies, f.id
            if f.supporting:
                assert f.strength <= 0.3


def test_scores_areas_months_phases(cases):
    for chart, _, report in cases:
        assert len(report.house_scores) == 12 and all(0 <= s <= 10 for s in report.house_scores)
        assert set(report.areas) == set(config()["areas"])
        assert len(report.months) == 12 and report.months[0].start == date(2026, 12, 1)
        assert 4 <= len(report.phases) <= 6 and report.phases[0].start == TODAY
        assert all(a.end == b.start for a, b in zip(report.phases, report.phases[1:], strict=False))
        assert house_score(chart, 1) == report.house_scores[0]


def test_same_period_has_one_tone_everywhere(cases):
    for _, _, report in cases:
        tones = {}
        for f in report.findings:
            for t in f.timing:
                if t.dasha:
                    assert tones.setdefault((tuple(t.dasha), t.end), t.tone) == t.tone
