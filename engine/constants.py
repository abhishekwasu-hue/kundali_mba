"""Classical tables. Every table names its source. BPHS chapter numbers follow the Santhanam edition."""

PLANETS = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"]
SEVEN = PLANETS[:7]

SIGNS = [
    "aries", "taurus", "gemini", "cancer", "leo", "virgo",
    "libra", "scorpio", "sagittarius", "capricorn", "aquarius", "pisces",
]  # fmt: skip

NAKSHATRAS = [
    "ashwini", "bharani", "krittika", "rohini", "mrigashira", "ardra", "punarvasu", "pushya",
    "ashlesha", "magha", "purva_phalguni", "uttara_phalguni", "hasta", "chitra", "swati",
    "vishakha", "anuradha", "jyeshtha", "mula", "purva_ashadha", "uttara_ashadha", "shravana",
    "dhanishta", "shatabhisha", "purva_bhadrapada", "uttara_bhadrapada", "revati",
]  # fmt: skip

# BPHS ch. 4 - lords of the signs (0 = Aries).
SIGN_LORDS = [
    "mars", "venus", "mercury", "moon", "sun", "mercury",
    "venus", "mars", "jupiter", "saturn", "saturn", "jupiter",
]  # fmt: skip
# Signs with two lords in the Jaimini scheme.
CO_LORDS = {7: ("mars", "ketu"), 10: ("saturn", "rahu")}

# BPHS ch. 3 - exaltation sign and deepest degree. Debilitation is the opposite point.
EXALTATION = {
    "sun": (0, 10), "moon": (1, 3), "mars": (9, 28), "mercury": (5, 15),
    "jupiter": (3, 5), "venus": (11, 27), "saturn": (6, 20),
}  # fmt: skip
# BPHS ch. 47 gives Taurus / Scorpio as the exaltation signs of Rahu / Ketu.
NODE_EXALTATION = {"rahu": 1, "ketu": 7}

# BPHS ch. 3 - moolatrikona sign and degree range.
MOOLATRIKONA = {
    "sun": (4, 0, 20), "moon": (1, 3, 30), "mars": (0, 0, 12), "mercury": (5, 15, 20),
    "jupiter": (8, 0, 10), "venus": (6, 0, 15), "saturn": (10, 0, 20),
}  # fmt: skip

# BPHS ch. 3 - natural relationships.
FRIENDS = {
    "sun": {"moon", "mars", "jupiter"},
    "moon": {"sun", "mercury"},
    "mars": {"sun", "moon", "jupiter"},
    "mercury": {"sun", "venus"},
    "jupiter": {"sun", "moon", "mars"},
    "venus": {"mercury", "saturn"},
    "saturn": {"mercury", "venus"},
}
ENEMIES = {
    "sun": {"venus", "saturn"},
    "moon": set(),
    "mars": {"mercury"},
    "mercury": {"moon"},
    "jupiter": {"mercury", "venus"},
    "venus": {"sun", "moon"},
    "saturn": {"sun", "moon", "mars"},
}

# Surya Siddhanta ch. 9 - heliacal setting orbs in degrees: (direct, retrograde).
# Only Mercury and Venus have a separate retrograde orb there.
COMBUSTION_ORBS = {
    "moon": (12, 12), "mars": (17, 17), "mercury": (14, 12),
    "jupiter": (11, 11), "venus": (10, 8), "saturn": (15, 15),
}  # fmt: skip

# BPHS ch. 46 - Vimshottari order and years.
VIMSHOTTARI = [
    ("ketu", 7), ("venus", 20), ("sun", 6), ("moon", 10), ("mars", 7),
    ("rahu", 18), ("jupiter", 16), ("saturn", 19), ("mercury", 17),
]  # fmt: skip

# BPHS ch. 26 - special full aspects in whole signs, besides the 7th that every planet has.
SPECIAL_ASPECTS = {"mars": (4, 8), "jupiter": (5, 9), "saturn": (3, 10)}

# BPHS ch. 27 - required Shadbala in rupas.
REQUIRED_RUPAS = {
    "sun": 6.5, "moon": 6.0, "mars": 5.0, "mercury": 7.0,
    "jupiter": 6.5, "venus": 5.5, "saturn": 5.0,
}  # fmt: skip

# BPHS ch. 66 - benefic places for each planet, counted from every contributor. Varahamihira (Brihat Jataka ch. 9)
# differs in a few places of the Moon and Venus tables; the Parashara reading is used. Both total 337.
_AV = {
    "sun": "1 2 4 7 8 9 10 11/3 6 10 11/1 2 4 7 8 9 10 11/3 5 6 9 10 11 12/5 6 9 11/6 7 12/"
    "1 2 4 7 8 9 10 11/3 4 6 10 11 12",
    "moon": "3 6 7 8 10 11/1 3 6 7 9 10 11/2 3 5 6 10 11/1 3 4 5 7 8 10 11/1 2 4 7 8 10 11/"
    "3 4 5 7 9 10 11/3 5 6 11/3 6 10 11",
    "mars": "3 5 6 10 11/3 6 11/1 2 4 7 8 10 11/3 5 6 11/6 10 11 12/6 8 11 12/1 4 7 8 9 10 11/1 3 6 10 11",
    "mercury": "5 6 9 11 12/2 4 6 8 10 11/1 2 4 7 8 9 10 11/1 3 5 6 9 10 11 12/6 8 11 12/"
    "1 2 3 4 5 8 9 11/1 2 4 7 8 9 10 11/1 2 4 6 8 10 11",
    "jupiter": "1 2 3 4 7 8 9 10 11/2 5 7 9 11/1 2 4 7 8 10 11/1 2 4 5 6 9 10 11/"
    "1 2 3 4 7 8 10 11/2 5 6 9 10 11/3 5 6 12/1 2 4 5 6 7 9 10 11",
    "venus": "8 11 12/1 2 3 4 5 8 9 11 12/3 4 6 9 11 12/3 5 6 9 11/5 8 9 10 11/"
    "1 2 3 4 5 8 9 10 11/3 4 5 8 9 10 11/1 2 3 4 5 8 9 11",
    "saturn": "1 2 4 7 8 10 11/3 6 11/3 5 6 10 11 12/6 8 9 10 11 12/5 6 11 12/6 11 12/3 5 6 11/1 3 4 6 10 11",
}
ASHTAKAVARGA = {
    planet: {
        contributor: tuple(int(x) for x in places.split())
        for contributor, places in zip(SEVEN + ["lagna"], text.split("/"), strict=True)
    }
    for planet, text in _AV.items()
}
SAV_TOTAL = 337

WEEKDAYS = ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]
WEEKDAY_LORDS = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn"]

NATURAL_BENEFICS = {"jupiter", "venus", "mercury", "moon"}
NATURAL_MALEFICS = {"sun", "mars", "saturn", "rahu", "ketu"}
