"""S3 nakshatra, S4 Jaimini layer, S5 Baladi avastha."""

from engine.constants import NAKSHATRAS, SEVEN, SIGN_LORDS, SIGNS
from engine.depth import rules
from engine.depth.context import Context
from engine.jaimini import KARAKAS, arudha
from engine.positions import NAK

# The presiding deities of the 27 nakshatras, Ashwini first (BPHS ch. 3; Brihat Samhita ch. 98).
DEITIES = [
    "ashwini_kumaras", "yama", "agni", "brahma", "soma", "rudra", "aditi", "brihaspati", "sarpas", "pitris", "bhaga",
    "aryaman", "savitr", "tvashtr", "vayu", "indra_agni", "mitra", "indra", "nirriti", "apas", "vishvedevas",
    "vishnu", "vasus", "varuna", "aja_ekapada", "ahir_budhnya", "pushan",
]  # fmt: skip
# Jaimini Sutras 1.1.19: the eight-karaka scheme adds Rahu, counted backwards in its sign, and the Pitrikaraka.
KARAKAS_8 = [*KARAKAS[:4], "pitrikaraka", *KARAKAS[4:]]


def _nakshatra_of(ctx: Context, name: str) -> dict:
    chart = ctx.chart
    body = chart.lagna if name == "lagna" else chart.planets[name]
    n, pada = body.nakshatra + 1, body.pada
    navamsa = int((body.longitude % 360) // (NAK / 4)) % 12
    facts = {"nakshatra": n, "point": None if name == "moon" else name}
    found = rules.matching("nakshatra", facts)
    if name == "moon":  # the Moon's verses carry no point
        found = [r for r in found if r["when"].get("point") in (None, "moon")]
    return {
        "nakshatra": n,
        "name": NAKSHATRAS[n - 1],
        "deity": next((r["deity"] for r in found if r.get("deity")), DEITIES[n - 1]),
        "pada": pada,
        "pada_navamsa_sign": navamsa,
        "time_sensitive": bool({"nakshatra", "pada"} & set(chart.time_sensitive)) if name == "moon" else False,
        "condition_ids": [f"c.nakshatra.{name}.{n}", f"c.nakshatra.{name}.pada.{pada}",
                          f"c.nakshatra.{name}.pada_navamsa.{SIGNS[navamsa]}"],  # fmt: skip
        "rule_ids": [r["id"] for r in found],
    }


def nakshatra(ctx: Context) -> dict:
    out = {"moon": _nakshatra_of(ctx, "moon")}
    if ctx.cfg["extra_nakshatra"]:
        names = ["sun"] if ctx.chart.time_dependent else ["lagna", "sun"]
        for name in names:
            item = _nakshatra_of(ctx, name)
            if item["rule_ids"]:  # no classical source, not printed
                out[name] = item
    return out


def karaka_degrees(planets: dict, scheme: int) -> dict[str, float]:
    degrees = {p: planets[p].degree for p in SEVEN}
    if scheme == 8:
        degrees["rahu"] = 30 - planets["rahu"].degree
    return degrees


def _jaimini_rules(point: str, value) -> dict:
    """Only a rule read in the source text goes into `rule_ids`, the list a customer report prints and acts on. The
    rest are listed apart, for the astrologer's view only (change order 12, B)."""
    out = {"rule_ids": [], "unverified_rule_ids": []}
    for rule in rules.matching("jaimini", {"point": point, "value": value}):
        key = "rule_ids" if rule["source"]["status"] == "read" else "unverified_rule_ids"
        out[key].append(rule["id"])
    return out


def jaimini_layer(ctx: Context) -> dict:
    chart, cfg = ctx.chart, ctx.cfg
    scheme = cfg["karaka_scheme"]
    names = KARAKAS_8 if scheme == 8 else KARAKAS
    degrees = karaka_degrees(chart.planets, scheme)
    ordered = sorted(degrees, key=lambda p: degrees[p], reverse=True)
    threshold = cfg["karaka_tie_degrees"]
    tied: set[str] = set()
    for a, b in zip(ordered, ordered[1:], strict=False):
        if degrees[a] - degrees[b] < threshold:
            tied |= {a, b}
    if chart.time_dependent:  # the Moon moves some 13 degrees over the day, crossing other karakas or signs
        moon = degrees["moon"]
        reach = 6.6
        near = {p for p in ordered if p != "moon" and abs(degrees[p] - moon) <= reach}
        if near or moon < reach or moon > 30 - reach:
            tied |= near | {"moon"}
    karakas = []
    for karaka, planet in zip(names, ordered, strict=False):
        p = chart.planets[planet]
        c = f"c.jaimini.{karaka}"
        found = {"rule_ids": [], "unverified_rule_ids": []}
        if karaka == "atmakaraka":
            found = _jaimini_rules("atmakaraka_planet", planet)
        elif karaka in ("amatyakaraka", "darakaraka"):
            found = _jaimini_rules(karaka, planet)
        karakas.append(
            {
                "karaka": karaka,
                "planet": planet,
                "degree": round(degrees[planet], 4),
                "sign": p.sign,
                "house": p.house,
                "time_sensitive": planet in tied,
                "condition_ids": [f"{c}.{planet}", f"{c}.sign.{SIGNS[p.sign]}", f"{c}.house.{p.house}"]
                + ([f"{c}.tie"] if planet in tied else []),
                **found,
            }
        )
    lagna = chart.houses[0].sign

    def point(key: str, sign: int, value, extra=()) -> dict:
        house = (sign - lagna) % 12 + 1
        return {
            "sign": sign,
            "house": house,
            "condition_ids": [f"c.jaimini.{key}.sign.{SIGNS[sign]}", f"c.jaimini.{key}.house.{house}", *extra],
            **_jaimini_rules(value[0], value[1] if value[1] is not None else house),
        }

    karakamsha = chart.vargas["D9"][ordered[0]]
    points = {
        "karakamsha": point("karakamsha", karakamsha, ("karakamsha_sign", [karakamsha + 1, SIGNS[karakamsha]])),
    }
    if not chart.time_dependent:  # arudhas are counted from the lagna
        for key, n, rule_point in (("arudha_lagna", 1, "arudha_house"), ("upapada", 12, "upapada_house"),
                                   ("a7", 7, "a7_house"), ("a10", 10, "a10_house")):  # fmt: skip
            house_sign = (lagna + n - 1) % 12
            sign = arudha(house_sign, chart.planets[SIGN_LORDS[house_sign]].sign)
            points[key] = point(key, sign, (rule_point, None))
    return {"scheme": scheme, "karakas": karakas, "points": points, "time_sensitive": sorted(tied)}


def avasthas(ctx: Context) -> list[dict]:
    """Baladi avastha (BPHS ch. 45; reverse order in even signs, computed by the chart) and the share of its effect
    a planet delivers."""
    shares = ctx.cfg["strength"]["avastha_share"]
    return [
        {
            "planet": name,
            "avastha": p.baladi,
            "share": shares[p.baladi],
            "condition_ids": [f"c.{name}.avastha.{p.baladi}"],
            "rule_ids": [r["id"] for r in rules.matching("avastha", {"avastha": p.baladi})],
        }
        for name, p in ctx.chart.planets.items()
    ]
