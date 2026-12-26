"""Write tests/golden/career.json: answer keys of the PROMPT_08 dummy profiles for change order 13, from PyJHora and
Swiss Ephemeris (both AGPL) as black boxes. Run only in the separate oracle virtualenv, as generate_oracle.py:

    python tests/golden/generate_career.py

Nothing of the engine is imported. The rule hits are worked out here again, by hand-written conditions, from the
oracle's positions for the made-up test rules of engine/tests/fixtures/rules_career/fixture.yaml.
"""

import json
from importlib.metadata import version
from pathlib import Path

import swisseph as swe
from jhora import const, utils
from jhora.horoscope.chart import arudhas, ashtakavarga, charts
from jhora.panchanga import drik

HERE = Path(__file__).parent
PROFILES = json.loads((HERE / "depth.json").read_text())["profiles"]
NAMES = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"]
LORDS = ["mars", "venus", "mercury", "moon", "sun", "mercury", "venus", "mars", "jupiter", "saturn", "saturn",
         "jupiter"]  # fmt: skip
EXALT = {"sun": 0, "moon": 1, "mars": 9, "mercury": 5, "jupiter": 3, "venus": 11, "saturn": 6, "rahu": 1, "ketu": 7}
SWE = {"sun": swe.SUN, "moon": swe.MOON, "mars": swe.MARS, "mercury": swe.MERCURY, "jupiter": swe.JUPITER,
       "venus": swe.VENUS, "saturn": swe.SATURN}  # fmt: skip
FLAGS = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_TRUEPOS | swe.FLG_NOABERR | swe.FLG_NOGDEFL

const.set_node_mode(False)
drik.set_planet_list(set_rahu_ketu_as_true_nodes=False, include_western_planets=False)
drik.set_ayanamsa_mode("LAHIRI")


def answer(day: str, clock: str, lat: float, lon: float, offset: int) -> dict:
    jd = utils.julian_day_number(drik.Date(*map(int, day.split("-"))), (*map(int, clock.split(":")), 0))
    place = drik.Place("place", lat, lon, offset / 60)
    d1 = charts.divisional_chart(jd, place, divisional_chart_factor=1)[:10]
    d9 = charts.divisional_chart(jd, place, divisional_chart_factor=9)[:10]
    rasi = {name: d1[i + 1][1][0] for i, name in enumerate(NAMES)}
    degree = {name: d1[i + 1][1][1] for i, name in enumerate(NAMES)}
    nav = {name: d9[i + 1][1][0] for i, name in enumerate(NAMES)}
    lagna = d1[0][1][0]
    tenth = {}
    for ref, sign in (("lagna", lagna), ("moon", rasi["moon"]), ("sun", rasi["sun"])):
        lord = LORDS[(sign + 9) % 12]
        tenth[ref] = {"tenth_lord": lord, "planet": LORDS[nav[lord]]}
    atma = max(NAMES[:7], key=lambda p: degree[p])
    pads = arudhas.bhava_arudhas_from_planet_positions(d1)
    # PyJHora takes the stronger of two lords for Scorpio and Aquarius; the engine uses one (B343): not compared
    padas = {key: pads[n - 1] for key, n in (("al", 1), ("a2", 2), ("a7", 7), ("a10", 10), ("a11", 11))
             if (lagna + n - 1) % 12 not in (7, 10)}  # fmt: skip
    sav = ashtakavarga.get_ashtaka_varga(utils.get_house_planet_list_from_planet_positions(d1))[1]
    conflicts = {}
    for p, x in EXALT.items():
        if rasi[p] == x and nav[p] == (x + 6) % 12:
            conflicts[p] = "d1_exalted_d9_debilitated"
        if rasi[p] == (x + 6) % 12 and nav[p] == x:
            conflicts[p] = "d1_debilitated_d9_exalted"
    # planetary war: two of the five within one degree, the northern one wins
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    jd_ut = jd - offset / 1440
    pos = {p: swe.calc_ut(jd_ut, b, FLAGS)[0] for p, b in SWE.items()}
    war = {}
    stars = NAMES[2:7]
    for i, a in enumerate(stars):
        for b in stars[i + 1:]:
            if abs((pos[a][0] - pos[b][0] + 180) % 360 - 180) < 1:
                winner, loser = (a, b) if pos[a][1] > pos[b][1] else (b, a)
                war[winner], war[loser] = "won", "lost"
    # BPHS ch. 34 v. 19-44, copied by hand for the four rising signs of the dummy profiles
    table = {  # yogakaraka, benefic, malefic
        6: (["moon", "mercury"], ["saturn", "mercury"], ["jupiter", "sun", "mars"]),
        7: (["sun", "moon"], ["jupiter", "moon"], ["venus", "mercury", "saturn"]),
        8: (["sun", "mercury"], ["mars", "sun"], ["venus"]),
        0: ([], ["jupiter", "sun"], ["saturn", "mercury", "venus"]),
        1: (["saturn"], ["saturn", "sun"], ["jupiter", "venus", "moon"]),
        2: ([], ["venus"], ["mars", "jupiter", "sun"]),
        3: (["mars"], ["mars", "jupiter", "moon"], ["venus", "mercury"]),
        4: ([], ["mars", "jupiter", "sun"], ["mercury", "venus", "saturn"]),
        5: (["venus", "mercury"], ["mercury", "venus"], ["mars", "jupiter", "moon"]),
        9: (["venus"], ["venus", "mercury"], ["mars", "jupiter", "moon"]),
        10: (["venus"], ["venus", "saturn"], ["jupiter", "moon", "mars"]),
        11: (["mars", "jupiter"], ["mars", "moon"], ["saturn", "venus", "sun", "mercury"]),
    }  # fmt: skip
    yoga, good, bad = table[lagna]
    roles = {p: "yogakaraka" if p in yoga else "benefic" if p in good else "malefic" if p in bad else "neutral"
             for p in NAMES[:7]}  # fmt: skip
    # aspects in whole signs, relations of BPHS ch. 3 for the few dignities the test rules ask of
    extra = {"mars": (4, 8), "jupiter": (5, 9), "saturn": (3, 10)}

    def aspects(p: str, sign: int) -> bool:
        return (sign - rasi[p]) % 12 + 1 in (7, *extra.get(p, ()))

    waxing = (pos["moon"][0] - pos["sun"][0]) % 360 < 180
    malefic = {"sun", "mars", "saturn", "rahu", "ketu"} | (set() if waxing else {"moon"})
    if any(rasi[m] == rasi["mercury"] for m in malefic):
        malefic.add("mercury")
    benefic = set(NAMES) - malefic
    natural = {"sun": {"moon", "mars", "jupiter"}, "moon": {"sun", "mercury"}, "mars": {"sun", "moon", "jupiter"},
               "mercury": {"sun", "venus"}, "jupiter": {"sun", "moon", "mars"}, "venus": {"mercury", "saturn"},
               "saturn": {"mercury", "venus"}}  # fmt: skip
    sign_of = {n: (lagna + n - 1) % 12 for n in range(1, 13)}
    lord = {n: LORDS[s] for n, s in sign_of.items()}
    at = {p: (rasi[p] - lagna) % 12 + 1 for p in NAMES}
    in_house = lambda n: [p for p in NAMES if at[p] == n]  # noqa: E731
    joined = lambda x: [p for p in NAMES if p != x and rasi[p] == rasi[x]]  # noqa: E731
    debilitated = lambda p: rasi[p] == (EXALT[p] + 6) % 12  # noqa: E731
    good_sign = lambda p: not debilitated(p) and (rasi[p] == EXALT[p] or LORDS[rasi[p]] == p  # noqa: E731
                                                  or LORDS[rasi[p]] in natural[p])  # fmt: skip
    gap = abs((pos["mercury"][0] - pos["sun"][0] + 180) % 360 - 180)
    combust = gap <= (12 if pos["mercury"][3] < 0 else 14)
    planets_of_life = {v["planet"] for v in tenth.values()}
    strong_tenth = {(lagna + 9) % 12, (rasi["moon"] + 9) % 12}
    karakamsha = nav[atma]
    hits = {
        "cr.fx.1.1": good_sign(lord[11]),
        "cr.fx.1.2": sav[sign_of[11]] >= 30,
        "cr.fx.1.3": at[lord[2]] in (6, 8, 12),
        "cr.fx.1.4": sav[sign_of[2]] < 25 and any(p in malefic for p in in_house(2)),
        "cr.fx.1.5": at[lord[7]] in (1, 4, 7, 10) and any(p in benefic for p in joined(lord[7])),
        "cr.fx.1.6": combust,
        "cr.fx.1.7": "mercury" in planets_of_life,
        "cr.fx.1.9": "al" in padas and any(rasi[p] == (padas["al"] + 10) % 12 for p in NAMES),
        "cr.fx.1.10": "al" in padas and "a7" in padas and (padas["a7"] - padas["al"]) % 12 + 1 in (6, 8, 12),
        "cr.fx.1.11": any(nav[p] == (karakamsha + 9) % 12 and p in benefic for p in NAMES),
        "cr.fx.1.12": any(conflicts.get(p) == "d1_exalted_d9_debilitated" for p in ("sun", "saturn")),
        "cr.fx.1.13": (rasi[lord[10]] == sign_of[10] or aspects(lord[10], sign_of[10]))
        and any(aspects(p, sign_of[10]) and p in benefic for p in NAMES),
        "cr.fx.1.14": debilitated(lord[10]),
    }
    skipped = sorted(k for k, needs in (("cr.fx.1.9", ["al"]), ("cr.fx.1.10", ["al", "a7"]))
                     if set(needs) - set(padas))  # fmt: skip
    return {
        "not_compared": skipped, "input": [day, clock, lat, lon, offset], "livelihood": tenth, "atmakaraka": atma, "karakamsha": karakamsha,
        "padas": padas, "sav_by_house": [sav[sign_of[n]] for n in range(1, 13)], "varga_conflicts": conflicts,
        "war": war, "functional": roles, "rule_hits": sorted(k for k, v in hits.items() if v),
        "tenth_sign_one_of": sorted(strong_tenth),
    }  # fmt: skip


if __name__ == "__main__":
    data = {
        "source": f"PyJHora {version('PyJHora')}, pyswisseph {swe.version}",
        "profiles": {name: answer(*p["input"]) for name, p in PROFILES.items()},
    }
    (HERE / "career.json").write_text(json.dumps(data, indent=1) + "\n")
