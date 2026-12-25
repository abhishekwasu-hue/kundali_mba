"""Part B invariants over random births (all latitudes the engine takes, with and without a birth time)."""

import random
from datetime import date, timedelta

import pytest

from engine import BirthInput, compute_chart
from engine.partb import compute_part_b, load_settings, rated_yogas
from engine.partb.yogas import rule_ids

AS_OF = date(2026, 12, 25)


def births(count: int, seed: int) -> list[BirthInput]:
    rng = random.Random(seed)
    out = []
    for i in range(count):
        born = date(1900, 1, 1) + timedelta(days=rng.randrange(54787))  # to 2049-12-31
        latitude = rng.choice([rng.uniform(-66.5, 66.5), rng.uniform(64, 66.5), rng.uniform(8, 30)])
        longitude = rng.uniform(-180, 180)
        clock = rng.choice(["00:00", "23:59", "05:50", "18:20", f"{rng.randrange(24):02d}:{rng.randrange(60):02d}"])
        accuracy = ("exact", "exact", "approximate_15min", "unknown")[i % 4]
        out.append(
            BirthInput(birth_date=born, birth_time=clock, latitude=latitude, longitude=longitude,
                       utc_offset_minutes=round(longitude / 15) * 60, time_accuracy=accuracy)
        )  # fmt: skip
    return out


@pytest.mark.parametrize("batch", range(10))
def test_three_hundred_random_births(batch):
    for birth in births(30, batch):
        chart = compute_chart(birth)
        out = compute_part_b(chart, AS_OF)
        unknown = birth.time_accuracy == "unknown"
        panchang, table = out.panchang, out.dashas
        if unknown:
            assert all(getattr(panchang, k) is None for k in ("vaar", "vaar_lord", "sunrise", "sunset", "paya"))
            assert not table.available and not table.mahadashas
            assert out.divisional.d9.lagna is None and out.divisional.d10.lagna is None
            assert all(p.house is None for p in out.divisional.d9.planets)
            assert "lagna" not in out.mangal.references_checked and not out.sensitivity.applicable
            assert all(not y.houses and not y.dashas and "lagna" not in y.detail for y in out.yogas)
            assert not {f.factor for y in out.yogas for f in y.factors} & {"kendra_trikona", "shadbala_strong"}
        else:
            assert panchang.vaar and panchang.tithi and panchang.paya
            born, end = birth.birth_date, table.table_end
            rows = table.mahadashas
            assert rows[0].start <= born < rows[0].end and rows[-1].start < end <= rows[-1].end
            assert all(a.end == b.start for a, b in zip(rows, rows[1:], strict=False))
            own = {(p.lord, p.start, p.end) for p in chart.timeline}
            assert all((r.lord, r.start, r.end) in own for r in rows)  # never cut at birth or at 120 years
            if born <= AS_OF < end:
                assert len(table.current) == 3 and all(p.start <= AS_OF < p.end for p in table.current)
                assert len(table.current_antardashas) == 9 and len(table.next_antardashas) == 9
        present = [y for y in out.yogas if y.status == "present"]
        assert all(y.strength and y.source for y in present)
        assert all(y.strength is None for y in out.yogas if y.status != "present")
        if not unknown:
            assert {y.id for y in out.yogas} == set(rule_ids())
        ids = {y.id for y in present}
        if "kemadruma" in ids:
            assert not ids & {"sunapha", "anapha", "durudhara"}


def test_strength_thresholds_are_settings():
    chart = compute_chart(births(1, 99)[0])
    settings = load_settings().model_copy(deep=True)
    settings.yogas.strong_from, settings.yogas.weak_below = -99, -99
    assert {y.strength for y in rated_yogas(chart, settings) if y.status == "present"} == {"strong"}


def test_sunrise_before_birth_at_high_latitude():
    for day in range(1, 29, 3):
        for hour in ("00:10", "01:30", "02:45", "23:30"):
            birth = BirthInput(birth_date=date(2000, 5, day), birth_time=hour, latitude=66.0, longitude=14,
                               utc_offset_minutes=60)  # fmt: skip
            panchang = compute_part_b(compute_chart(birth), AS_OF).panchang
            if panchang.sunrise:
                local = f"{birth.birth_date} {hour}:00"
                assert str(panchang.sunrise) <= local
