"""The regression set of change order 10: golden profiles, the PROMPT_08 dummy profiles and edge cases, and seeded
random births. All people are fictional. The same seed always gives the same list.

`cases()` returns plain dicts (they go to worker processes): id, group, name, birth (fields of engine BirthInput),
as_of (report date), own_questions ({lang: [(category, topic, text)]}).
"""

import random
from datetime import date, time, timedelta
from functools import cache

from engine.ephemeris import get_ephemeris
from engine.models import EngineSettings
from engine.panchang import panchang
from engine.positions import body_positions, is_combust
from tests.golden.charts import rows as golden_rows

SEED = 10
# one report date for the dummy profiles (PROMPT_08 answer key), a few mid-month ones for the rest (A4)
AS_OF = date(2026, 12, 24)
REPORT_DATES = (AS_OF, date(2027, 1, 10), date(2027, 3, 18), date(2027, 6, 1))
# categories of random births -> how many
QUOTAS = {
    "uniform": 40, "high_latitude": 40, "near_sunrise": 30, "near_sunset": 30, "near_midnight": 30,
    "lagna_boundary": 35, "moon_sign_boundary": 20, "nakshatra_boundary": 20, "retrograde": 30, "combust": 30,
    "unknown_time": 20,
}  # fmt: skip
INDIA = ((8.0, 34.0), (69.0, 92.0))
SETTINGS = EngineSettings()
NAK = 360 / 27

# The A8 question types: (type, form category, {lang: text}). "expected" topic is left to the classifier.
QUESTION_TYPES = [
    ("career", "career", {"mr": "माझ्या करिअरची दिशा काय असावी?", "hi": "मेरे करियर की दिशा क्या होनी चाहिए?",
                          "en": "What direction should my career take?"}),
    ("job_change", "career", {"mr": "नोकरी बदलावी का, बढती कधी मिळेल?", "hi": "नौकरी बदलूँ क्या, पदोन्नति कब होगी?",
                              "en": "Should I change my job, and when will I get a promotion?"}),
    ("business", "business", {"mr": "मी स्वतःचा व्यवसाय सुरू करावा का, आणि कधी?",
                              "hi": "क्या मुझे अपना व्यवसाय शुरू करना चाहिए, और कब?",
                              "en": "Should I start a business, and when?"}),
    ("money", "money", {"mr": "पैशांची बचत कशी वाढवू?", "hi": "पैसों की बचत कैसे बढ़ाऊँ?",
                        "en": "How can I increase my savings?"}),
    ("marriage", "marriage", {"mr": "लग्नासाठी चांगली वेळ कधी आहे?", "hi": "शादी के लिए अच्छा समय कब है?",
                              "en": "When is a good time for marriage?"}),
    ("education", "education", {"mr": "शिक्षणासाठी पुढील वर्ष कसे राहील?", "hi": "मेरी पढ़ाई के लिए अगला साल कैसा रहेगा?",
                                "en": "How will the next year be for my studies?"}),
    ("health_habits", "health_lifestyle", {"mr": "आरोग्यासाठी दिनक्रम कसा ठेवू?",
                                           "hi": "सेहत के लिए दिनचर्या कैसी रखूँ?",
                                           "en": "How should I manage my health routine?"}),
    ("property", "family", {"mr": "घर किंवा मालमत्ता कधी घेता येईल?", "hi": "घर या संपत्ति कब खरीद सकूँगा?",
                            "en": "When can I buy a house or property?"}),
    ("foreign_travel", "other", {"mr": "परदेश प्रवासाचा योग आहे का?", "hi": "क्या विदेश यात्रा का योग है?",
                                 "en": "Will I travel abroad?"}),
    ("children", "family", {"mr": "मुलांबाबत पुढील काळ कसा आहे?", "hi": "संतान के लिए आने वाला समय कैसा है?",
                            "en": "What does the coming time hold about children?"}),
]  # fmt: skip

# PROMPT_08 section 2: (id, name, date, time, place, lat, lon, offset, accuracy, lang, questions)
DUMMY = [
    ("rohan", "Rohan", "1990-08-15", "10:30", "Pune", 18.5204, 73.8567, 330, "exact", "mr",
     [("career", "माझ्या करिअरमध्ये पुढील दोन वर्षांत काय बदल होईल?"), ("business", "मी स्वतःचा व्यवसाय कधी सुरू करावा?"),
      ("money", "पैशांची बचत कशी वाढवू?")]),
    ("meera", "Meera", "1995-01-26", "05:45", "Nagpur", 21.1458, 79.0882, 330, "exact", "hi",
     [("education", "मेरी पढ़ाई के लिए अगला साल कैसा रहेगा?"), ("marriage", "शादी के लिए अच्छा समय कब है?")]),
    ("arjun", "Arjun", "1978-11-02", "22:15", "Nashik", 19.9975, 73.7898, 330, "exact", "en",
     [("business", "Is the coming year good for expanding my business?"),
      ("health_lifestyle", "How should I manage stress and health routine?"),
      ("other", "Which months are best for big decisions?")]),
    ("sara", "Sara", "2001-03-11", "23:58", "London", 51.5074, -0.1278, 0, "exact", "en",
     [("education", "What should I focus on in my studies?")]),
    ("rohan_unknown_time", "Rohan", "1990-08-15", "12:00", "Pune", 18.5204, 73.8567, 330, "unknown", "mr",
     [("business", "मी स्वतःचा व्यवसाय कधी सुरू करावा?")]),
]  # fmt: skip
# Edge cases the form must reject: no report is built for these; the unit tests check the rejection.
REJECTED = [
    {"id": "impossible_date", "birth_date": "2000-02-31", "latitude": 18.52, "longitude": 73.86},
    {"id": "invalid_place", "birth_date": "2000-02-01", "latitude": 123.0, "longitude": 500.0},
]


def _jd(day: date, minutes: float, offset: float) -> float:
    return day.toordinal() + 1721424.5 + (minutes - offset) / 1440


def _clock(minutes: float) -> str:
    m = int(round(minutes)) % 1440
    return f"{m // 60:02d}:{m % 60:02d}"


def _day(rng: random.Random) -> date:
    return date(1900, 1, 1) + timedelta(days=rng.randrange((date(2050, 12, 31) - date(1900, 1, 1)).days + 1))


def _place(rng: random.Random, high: bool = False) -> tuple[float, float, int]:
    if high:
        lat = rng.choice((-1, 1)) * rng.uniform(55, 66.4)
        lon = rng.uniform(-179, 179)
    elif rng.random() < 0.6:
        return round(rng.uniform(*INDIA[0]), 4), round(rng.uniform(*INDIA[1]), 4), 330
    else:
        lat, lon = rng.uniform(-55, 55), rng.uniform(-179, 179)
    return round(lat, 4), round(lon, 4), int(round(lon / 15 * 2) * 30)


def _flip(fn, lo: float, hi: float, steps: int) -> float | None:
    """The first moment in [lo, hi] at which fn changes its value, by bisection."""
    before = fn(lo)
    for k in range(1, steps + 1):
        x = lo + (hi - lo) * k / steps
        if fn(x) != before:
            a, b = lo + (hi - lo) * (k - 1) / steps, x
            while b - a > 0.3:
                mid = (a + b) / 2
                a, b = (mid, b) if fn(mid) == before else (a, mid)
            return b
    return None


def _minute_for(category: str, day: date, lat: float, lon: float, offset: int, rng: random.Random) -> float | None:
    """Local minutes after midnight that fit the category, or None to try another day."""
    if category in ("near_sunrise", "near_sunset"):
        noon = _jd(day, 720, offset)
        found = panchang(noon, lat, lon, offset, SETTINGS)
        moment = found.sunrise if category == "near_sunrise" else found.sunset
        if moment is None:
            return None
        return moment.hour * 60 + moment.minute + rng.randint(-4, 4)
    if category == "near_midnight":
        return rng.choice((rng.randint(0, 4), rng.randint(1435, 1439)))
    if category == "lagna_boundary":
        eph = get_ephemeris()

        def sign(m: float) -> int:
            return int(eph.angles(_jd(day, m, offset), lat, lon, SETTINGS.ayanamsa)[0] // 30)

        start = rng.randrange(0, 1200)
        at = _flip(sign, start, start + 239, 12)
        return None if at is None else at + rng.choice((-2, -1, 1, 2))
    if category in ("moon_sign_boundary", "nakshatra_boundary"):
        width = 30 if category == "moon_sign_boundary" else NAK

        def part(m: float) -> int:
            return int(body_positions(_jd(day, m, offset), SETTINGS)["moon"].longitude // width)

        at = _flip(part, 0, 1439, 8)
        return None if at is None else at + rng.choice((-3, -1, 1, 3))
    minute = rng.randrange(1440)
    if category in ("retrograde", "combust"):
        pos = body_positions(_jd(day, minute, offset), SETTINGS)
        planets = ("mercury", "venus", "mars", "jupiter", "saturn")
        wanted = rng.choice(planets)
        p = pos[wanted]
        hit = p.speed < 0 if category == "retrograde" else is_combust(wanted, p.longitude, pos["sun"].longitude,
                                                                        p.speed < 0)  # fmt: skip
        return minute if hit else None
    return minute


def _random_cases(seed: int) -> list[dict]:
    rng = random.Random(seed)
    out = []
    for category, count in QUOTAS.items():
        made = 0
        while made < count:
            day = _day(rng)
            lat, lon, offset = _place(rng, high=category == "high_latitude")
            minute = _minute_for(category, day, lat, lon, offset, rng)
            if minute is None:
                continue
            if not 0 <= minute < 1440:
                minute %= 1440
            made += 1
            accuracy = "unknown" if category == "unknown_time" else "exact"
            out.append(_case(f"r_{category}_{made:02d}", category, f"Test{len(out) + 1:03d}", day.isoformat(),
                             "12:00" if accuracy == "unknown" else _clock(minute), "", lat, lon, offset, accuracy,
                             rng.choice(REPORT_DATES)))  # fmt: skip
    return out


def _case(id_, group, name, day, clock, place, lat, lon, offset, accuracy, as_of, own=None) -> dict:
    born = date.fromisoformat(day)
    # a report is never dated before the birth
    as_of = max(as_of, born + timedelta(days=730))
    hours, minutes = (int(x) for x in clock.split(":")[:2])
    return {
        "id": id_, "group": group, "name": name,
        "birth": {
            "birth_date": born, "birth_time": time(hours, minutes), "place_name": place, "latitude": lat,
            "longitude": lon, "utc_offset_minutes": offset, "time_accuracy": accuracy,
        },
        "as_of": as_of, "own_questions": own or {},
    }  # fmt: skip


@cache
def _all(seed: int) -> tuple[dict, ...]:
    out = [
        _case(f"dummy_{i}", "dummy", name, day, clock, place, lat, lon, offset, accuracy, AS_OF,
              {lang: questions})
        for i, name, day, clock, place, lat, lon, offset, accuracy, lang, questions in DUMMY
    ]  # fmt: skip
    for n, row in enumerate(golden_rows()):
        out.append(_case(f"golden_{row['id']}", "golden", f"Golden{n + 1:02d}", row["date"], row["time"],
                         row["place"].replace("_", " ").title(), row["lat"], row["lon"], row["offset"], "exact",
                         REPORT_DATES[n % len(REPORT_DATES)]))  # fmt: skip
    return tuple(out + _random_cases(seed))


def cases(sample: int | None = None, seed: int = SEED) -> list[dict]:
    """All cases, or `sample` of them: the dummy profiles first, then every group in turn (for CI)."""
    everything = list(_all(seed))
    if not sample or sample >= len(everything):
        return everything
    groups: dict[str, list[dict]] = {}
    for case in everything:
        groups.setdefault(case["group"], []).append(case)
    out = groups.pop("dummy")
    queues = list(groups.values())
    while len(out) < sample and any(queues):
        out += [q.pop(0) for q in queues if q]
    return out[:sample]
