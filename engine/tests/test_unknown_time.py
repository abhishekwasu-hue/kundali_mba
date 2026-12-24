"""Independent review ASTRO-1 and ASTRO-3: birth time unknown or only approximate. Rohan is a made-up person."""

from engine import BirthInput, compute_chart

ROHAN = {"birth_date": "1990-08-15", "birth_time": "10:30", "latitude": 18.5204, "longitude": 73.8567}


def test_astro1_unknown_time_counts_houses_lords_and_yogas_from_the_moon():
    chart = compute_chart(BirthInput(**ROHAN, time_accuracy="unknown"))
    assert chart.lagna.sign != chart.moon_sign  # the noon lagna would give other houses
    assert chart.planets["moon"].house == 1 and chart.houses[0].sign == chart.moon_sign
    assert all(p.house == (p.sign - chart.moon_sign) % 12 + 1 for p in chart.planets.values())
    assert chart.sav[0] == chart.sav_by_sign[chart.moon_sign]
    # Hamsa and Ruchaka were in kendras only of the noon lagna
    assert not {"hamsa", "ruchaka"} & {y.id for y in chart.yogas if y.status == "present"}
    assert all("lagna" not in y.detail for y in chart.yogas)


def test_astro3_approximate_time_says_what_changes_within_15_minutes():
    # Rohan's lagna is 2.7 degrees from the next sign: the sign holds, the D9 and D10 lagnas do not
    near = compute_chart(BirthInput(**ROHAN, time_accuracy="approximate_15min"))
    assert {"d9_lagna", "d10_lagna"} <= set(near.time_sensitive)
    # ten minutes before the lagna enters Libra
    late = compute_chart(BirthInput(**{**ROHAN, "birth_time": "10:35"}, time_accuracy="approximate_15min"))
    later = next(
        c for m in range(36, 60)
        if "lagna" in (c := compute_chart(BirthInput(**{**ROHAN, "birth_time": f"10:{m}"},
                                                     time_accuracy="approximate_15min"))).time_sensitive
    )  # fmt: skip
    assert later.lagna.sign == late.lagna.sign
    assert compute_chart(BirthInput(**ROHAN)).time_sensitive == []
