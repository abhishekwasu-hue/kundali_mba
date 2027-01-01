"""Write every calculation and interpretation rule of the engine as Marathi Markdown for an astrologer, in docs/review/.

python tools/export_rules_review.py [--check]     # --check fails when the file is out of date

Numbers and tables are read from the engine's constants and content. A source is never typed here from memory: it is
either a value the code holds (BASIS, rules.yaml) or a quotation that `cite` finds in the named file. The plain-word
conditions are written here; the file fingerprints at the end of the document change when the logic changes, so
--check fails until someone has looked at the wording again and regenerated.
"""

import hashlib
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.findings import builder, scoring  # noqa: E402
from backend.narrator import composer  # noqa: E402
from backend.narrator.free_texts import _labels  # noqa: E402
from engine import (  # noqa: E402  # noqa: E402  # noqa: E402
    ashtakavarga,
    chart,
    constants,
    daily,
    dashas,
    dashas_other,
    festivals,
    jaimini,
    lunar,
    manglik,
    matching,
    muhurta,
    positions,
    shadbala,
    timezones,
    transits,
    vargas,
    varshaphal,
)
from engine.models import EngineSettings  # noqa: E402
from engine.yogas.evaluate import STARS, load_rules  # noqa: E402

OUT = ROOT / "docs" / "review" / "astrology_rules.md"
NONE = "स्रोत नोंदलेला नाही"
LOGIC = [
    "engine/constants.py", "engine/positions.py", "engine/chart.py", "engine/houses.py", "engine/vargas.py",
    "engine/yogas/rules.yaml", "engine/yogas/evaluate.py", "engine/manglik.py", "engine/matching.py",
    "engine/shadbala.py", "engine/ashtakavarga.py", "engine/jaimini.py", "engine/dashas.py",
    "engine/dashas_other.py", "engine/transits.py", "engine/panchang.py", "engine/daily.py", "engine/lunar.py",
    "engine/muhurta.py", "engine/festivals.py", "engine/varshaphal.py", "engine/timezones.py",
    "engine/ephemeris/ayanamsa.py", "backend/findings/weights.yaml", "backend/narrator/horoscope.py",
    "backend/narrator/free_texts.py", "backend/app/part1.py", "backend/narrator/composer.py",
    "backend/findings/scoring.py",
    "backend/findings/builder.py", "backend/findings/transits.py", "backend/findings/windows.py",
]  # fmt: skip

FESTIVAL_NAMES = yaml.safe_load((ROOT / "content" / "free" / "mr_texts.yaml").read_text(encoding="utf-8"))["festivals"][
    "name"
]
LABELS = _labels("mr")
GLOSSARY = json.loads((ROOT / "docs" / "language" / "glossary.json").read_text(encoding="utf-8"))


@lru_cache
def _flat(path: str) -> str:
    """A file with comment marks and line breaks folded away, so that a wrapped comment can be quoted."""
    text = (ROOT / path).read_text(encoding="utf-8")
    return " ".join(re.sub(r"^\s*#\s?", "", line).strip() for line in text.splitlines())


def cite(path: str, quote: str) -> str:
    if quote not in _flat(path):
        raise SystemExit(f"source quotation no longer in {path}: {quote!r}")
    return quote


def mr(group: str, key: str) -> str:
    entry = GLOSSARY.get(group, {}).get(key)
    return entry["mr"] if entry else key


def planet(p: str) -> str:
    return "लग्न" if p == "lagna" else mr("planets", p)


def planets(ps) -> str:
    return ", ".join(planet(p) for p in ps)


def sign(i: int) -> str:
    return mr("signs", constants.SIGNS[i % 12])


def signs(items) -> str:
    return ", ".join(sign(i) for i in items)


def star(i: int) -> str:
    return mr("nakshatras", constants.NAKSHATRAS[i])


def stars(ids) -> str:
    return ", ".join(star(i) for i in sorted(constants.NAKSHATRAS.index(n) for n in ids))


def day(d: str) -> str:
    return mr("weekdays", d)


def days(ids) -> str:
    return ", ".join(day(d) for d in constants.WEEKDAYS if d in ids) or "एकही नाही"


def nums(items) -> str:
    return ", ".join(f"{x:g}" for x in items)


def table(head: list[str], rows: list[list]) -> list[str]:
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return lines + ["| " + " | ".join(str(c).replace("|", "\\|") for c in row) + " |" for row in rows]


class Doc:
    def __init__(self) -> None:
        self.lines: list[str] = []
        self.ids: list[str] = []
        self.unsourced: list[str] = []

    def section(self, title: str, note: str = "") -> None:
        self.lines += ["", f"## {title}"] + (["", note] if note else [])

    def rule(self, rule_id: str, title: str, condition: str, used: str = "", source: str = "",
             extra: list[str] | None = None) -> None:  # fmt: skip
        if rule_id in self.ids:
            raise SystemExit(f"duplicate rule id {rule_id}")
        self.ids.append(rule_id)
        if not source:
            self.unsourced.append(rule_id)
        self.lines += ["", f"### {title}", "", f"- ओळख-क्रमांक: `{rule_id}`", f"- अट: {condition}"]
        if used:
            self.lines.append(f"- वापरलेले आकडे: {used}")
        self.lines += [f"- स्रोत: {source or NONE}", "- verified: false"]
        if extra:
            self.lines += [""] + extra


# -- sections ----------------------------------------------------------------------------------------------------


def basics(d: Doc) -> None:
    c, pos = "engine/constants.py", "engine/positions.py"
    d.section("१. मूलभूत गणित: ग्रहस्थिती, भाव, वर्ग")
    s = EngineSettings()
    d.rule("base.settings", "डीफॉल्ट गणना पद्धत",
           "निरयन राशी; भाव संपूर्ण राशीनुसार (पहिला भाव = लग्न राशी).",
           f"अयनांश {s.ayanamsa}; true node = {s.true_node}; apparent positions = {s.apparent_positions}; "
           f"दशावर्ष {s.dasha_year_days} दिवस")  # fmt: skip
    d.rule("base.ayanamsa", "अयनांशांच्या व्याख्या",
           "प्रत्येक अयनांश एका दिनांकाचे प्रसिद्ध मूल्य असून ते IAU 2006 precession ने पुढे-मागे नेले जाते. "
           "true_chitra मध्ये चित्रा तारा सदैव 180 अंशांवर.",
           source="; ".join([
               cite("engine/ephemeris/ayanamsa.py", "Calendar Reform Committee report"),
               cite("engine/ephemeris/ayanamsa.py", "Krishnamurti Paddhati Reader I"),
               cite("engine/ephemeris/ayanamsa.py", "B. V. Raman, Hindu Predictive Astrology")]))  # fmt: skip
    d.rule("base.sign_lords", "राशीस्वामी", "प्रत्येक राशीचा स्वामी पुढीलप्रमाणे.",
           source=cite(c, "BPHS ch. 4 - lords of the signs"),
           extra=table(["राशी", "स्वामी"], [[sign(i), planet(p)] for i, p in enumerate(constants.SIGN_LORDS)]))
    d.rule("base.exaltation", "उच्च व नीच",
           "उच्च राशी व परमोच्च अंश; नीच बिंदू त्याच्या बरोबर समोर (180 अंश). राहू-केतूसाठी फक्त राशी.",
           f"राहू उच्च {sign(constants.NODE_EXALTATION['rahu'])}, केतू उच्च {sign(constants.NODE_EXALTATION['ketu'])}",
           f"{cite(c, 'BPHS ch. 3 - exaltation sign and deepest degree')}; "
           f"{cite(c, 'BPHS ch. 47 gives Taurus / Scorpio as the exaltation signs of Rahu / Ketu')}",
           table(["ग्रह", "उच्च राशी", "अंश"],
                 [[planet(p), sign(s), g] for p, (s, g) in constants.EXALTATION.items()]))  # fmt: skip
    d.rule("base.moolatrikona", "मूलत्रिकोण", "ग्रह दिलेल्या राशीत दिलेल्या अंशांच्या आत असेल.",
           source=cite(c, "BPHS ch. 3 - moolatrikona sign and degree range"),
           extra=table(["ग्रह", "राशी", "अंश"],
                       [[planet(p), sign(s), f"{a}-{b}"] for p, (s, a, b) in constants.MOOLATRIKONA.items()]))
    d.rule("base.friendship", "नैसर्गिक मैत्री", "यादीत मित्र व शत्रू; बाकीचे सम.",
           source=cite(c, "BPHS ch. 3 - natural relationships"),
           extra=table(["ग्रह", "मित्र", "शत्रू"], [
               [planet(p), planets(x for x in constants.SEVEN if x in constants.FRIENDS[p]),
                planets(x for x in constants.SEVEN if x in constants.ENEMIES[p]) or "-"]
               for p in constants.SEVEN]))  # fmt: skip
    d.rule("base.dignity", "ग्रहाची प्रतिष्ठा (dignity)",
           "क्रम: उच्च, नीच, मूलत्रिकोण, स्वगृही, नंतर राशीस्वामीशी नैसर्गिक संबंध (मित्र/सम/शत्रू). चंद्र व बुध "
           "उच्च राशीत परमोच्च अंशापुढे गेले तर मूलत्रिकोण/स्वगृही धरतात. राहू-केतू: उच्च, नीच किंवा सम.",
           source=cite(pos, "BPHS ch. 3. Without a degree (divisional charts) the whole sign is used"))
    d.rule("base.combust", "अस्तंगत",
           "सूर्यापासूनचे अंतर खालील मर्यादेइतके किंवा कमी. सूर्य, राहू, केतू कधी अस्त होत नाहीत.",
           source=cite(c, "Surya Siddhanta ch. 9 - heliacal setting orbs in degrees"),
           extra=table(["ग्रह", "मार्गी (अंश)", "वक्री (अंश)"],
                       [[planet(p), a, b] for p, (a, b) in constants.COMBUSTION_ORBS.items()]))
    d.rule("base.natural_benefics", "नैसर्गिक शुभ व पाप ग्रह (गुणांकनात)",
           f"शुभ: {planets(p for p in constants.PLANETS if p in constants.NATURAL_BENEFICS)}. "
           f"पाप: {planets(p for p in constants.PLANETS if p in constants.NATURAL_MALEFICS)}.")
    d.rule("base.aspects", "ग्रहदृष्टी",
           "प्रत्येक ग्रहाची 7 वी पूर्ण दृष्टी; विशेष दृष्टी: " + "; ".join(
               f"{planet(p)} {nums(v)}" for p, v in constants.SPECIAL_ASPECTS.items()) + ". राहू-केतू फक्त 7 वी.",
           source=cite(c, "BPHS ch. 26 - special full aspects in whole signs"))  # fmt: skip
    d.rule("base.baladi", "बालादि अवस्था",
           "प्रत्येक 6 अंशांची एक अवस्था: " + ", ".join(mr("baladi", b) for b in positions.BALADI)
           + ". सम राशीत उलट क्रम.",
           source=cite(pos, "BPHS ch. 45: five states of 6 degrees, in reverse order in even signs"))
    d.rule("base.chalit", "भाव चलित", "चतुर्थांशांचे तीन समान भाग; भाव एका मध्यापासून पुढच्या मध्यापर्यंत.",
           source=cite("engine/houses.py", "Sripati Paddhati ch. 1"))
    d.rule("base.vargas", "वर्ग कुंडल्या",
           "ग्रहाचा रेखांश कोणत्या वर्गराशीत जातो ते पाराशर पद्धतीने. D30 च्या मर्यादा: "
           f"विषम राशी {', '.join(f'{u} अंशापर्यंत {sign(s)}' for u, s in vargas._D30_ODD)}; "
           f"सम राशी {', '.join(f'{u} अंशापर्यंत {sign(s)}' for u, s in vargas._D30_EVEN)}.",
           "वर्ग: " + ", ".join(f"D{n}" for n in vargas.VARGAS),
           cite("engine/vargas.py", "Divisional charts by the Parashari methods, BPHS ch. 6-7"),
           ["मेष (विषम) व वृषभ (सम) राशींच्या प्रत्येक भागाची वर्गराशी:", ""] + table(
               ["वर्ग", "मेषेचे भाग", "वृषभेचे भाग"],
               [[f"D{n}"] + [", ".join(sign(vargas.varga_sign(base + (k + 0.5) * 30 / n, n)) for k in range(n))
                             for base in (0, 30)] for n in vargas.VARGAS if n not in (1, 30)]))  # fmt: skip
    d.rule("base.lagna_border", "लग्न संधीवर", "लग्न राशीच्या सुरुवातीपासून किंवा शेवटापासून मर्यादेत असल्यास इशारा.",
           f"{chart.BORDER_DEGREES:g} अंश")  # fmt: skip
    d.rule("base.unknown_time", "जन्मवेळ माहीत नसल्यास",
           "वेळ दुपारी 12 धरतात; स्थाने, स्थानाधिपती, योग व अष्टकवर्गातील लग्नाचा भाग चंद्र राशीवरून; लग्न, D9, D10 "
           "कुंडली दाखवत नाहीत; चरण अंदाजे असल्याचे सांगतात. चालू दशा, दशा-तारखा व दशेवरील काळ देत नाहीत; महिने व "
           "वर्षे चंद्रराशीवरील रवी, गुरू व शनीच्या गोचरावरून (रवी ३,६,१०,११ किंवा गुरू २,५,७,९,११ स्थानी अनुकूल).")
    d.rule("base.indian_time", "ऐतिहासिक भारतीय प्रमाणवेळ",
           f"{timezones.IST_START} पूर्वी मद्रास वेळ (UTC+{timezones.MADRAS:.2f} मिनिटे); युद्धकालीन वेळ "
           f"{timezones.WAR_START:%Y-%m-%d} ते {timezones.WAR_END:%Y-%m-%d}; "
           + "; ".join(f"{n} {r:g} किमीच्या आत {y} पर्यंत (UTC+{o:.2f} मिनिटे)"
                       for n, _, _, r, o, y in timezones.CITY_TIMES),
           source="; ".join([cite("engine/timezones.py", "The Indian Year Book 1936-37, pp. 27-28"),
                             cite("engine/timezones.py", '"Time in India", Wikipedia')]))  # fmt: skip


def yoga_condition(r: dict) -> str:
    cancel = {"debilitated": "नीच", "combust": "अस्त", "enemy": "शत्रुराशीत"}
    broken = ", ".join(cancel[x] for x in r.get("cancelled_by", [])) or "अट नाही"
    match r["kind"]:
        case "lord_link":
            text = (f"{nums(r['a'])} पैकी भावाचा स्वामी आणि {nums(r['b'])} पैकी भावाचा स्वामी युती, परस्पर दृष्टी किंवा "
                    "राशी परिवर्तनाने जोडलेले.")
            if r["exclude_pairs"]:
                text += " वगळलेल्या जोड्या: " + "; ".join(f"{a}-{b}" for a, b in r["exclude_pairs"]) + "."
            if r["id"] == "raja_kendra_trikona":
                text += " लग्नाखेरीज एकाच ग्रहाकडे केंद्र व त्रिकोण असल्यास तो योगकारक म्हणून योग धरतो."
            return text
        case "mahapurusha":
            return (f"{planet(r['planet'])} स्वगृही, उच्च किंवा मूलत्रिकोणात आणि लग्नापासून किंवा चंद्रापासून "
                    f"{nums(r['kendra'])} स्थानी.")
        case "kendra_from":
            return (f"{planet(r['planet'])} {planet(r['reference'])}पासून {nums(r['houses'])} स्थानी. भंग: "
                    f"{planet(r['planet'])} {broken}.")
        case "conjunction":
            return f"{planets(r['planets'])} एकाच राशीत. भंग (सूर्याखेरीज ग्रहासाठी): {broken}."
        case "neecha_bhanga":
            return ("नीच ग्रहासाठी: नीच राशीचा स्वामी, त्या ग्रहाच्या उच्च राशीचा स्वामी किंवा त्या राशीत उच्च होणारा ग्रह "
                    f"(तो ग्रह स्वतः नव्हे) लग्नापासून किंवा चंद्रापासून {nums(r['kendra'])} स्थानी; अन्यथा नीच राशीच्या "
                    "स्वामीची त्या राशीवर दृष्टी. फक्त रवी ते शनी.")
        case "dusthana_lords":
            return (f"{nums(r['houses'])} या भावांचा स्वामी याच भावांपैकी एकात. 6 वा स्वामी हर्ष, 8 वा सरल, "
                    "12 वा विमल.")
        case "exchange":
            return (f"दोन भावांचे स्वामी एकमेकांच्या भावात. जोडीत {nums(r['dainya'])} पैकी भाव असल्यास दैन्य; नाहीतर "
                    f"{nums(r['khala'])} असल्यास खल; नाहीतर महा परिवर्तन.")
        case "kemadruma":
            return (f"चंद्रापासून {nums(r['flank'])} स्थानी {planets(STARS)} यांपैकी कोणीही नाही. भंग: यांपैकी ग्रह "
                    f"लग्नापासून किंवा चंद्रापासून {nums(r['kendra'])} स्थानी.")
    raise SystemExit(f"no Marathi wording for yoga kind {r['kind']}")


def yogas(d: Doc) -> None:
    d.section("२. योग", "ग्रह जोडणी म्हणजे: युती, राशी परिवर्तन किंवा परस्पर दृष्टी. स्रोत `engine/yogas/rules.yaml` "
              "मधील जसाच्या तसा.")  # fmt: skip
    for r in load_rules():
        d.rule(f"yoga.{r['id']}", mr("yogas", r["name_key"]), yoga_condition(r), source=r["source"])


def doshas(d: Doc) -> None:
    d.section("३. दोष: मांगलिक, नाडी, भकूट, साडेसाती", "नाडी व भकूट दोष विवाह जुळवणी विभागात आहेत. कालसर्प दोषाचा "
              "नियम इंजिनमध्ये नाही.")  # fmt: skip
    basis = manglik.BASIS
    d.rule("manglik.dosha", "मांगलिक दोष",
           f"मंगळ लग्न, चंद्र किंवा शुक्रापासून {nums(manglik.MANGLIK_HOUSES)} स्थानी (जन्मवेळ माहीत नसल्यास लग्न वगळतात). "
           "सर्व बाधित संदर्भ रद्द झाले तर स्थिती 'भंग'.", source=basis["dosha"])
    reasons = {"mars_own_sign": "स्वगृही", "mars_exalted": "उच्च", "mars_in_leo": "सिंह राशीत",
               "mars_in_aquarius": "कुंभ राशीत"}  # fmt: skip
    d.rule("manglik.cancel.sign", "मांगलिक भंग: मंगळाची राशी",
           "; ".join(f"{sign(s)} ({reasons[r]})" for s, r in manglik.CANCELLING_SIGNS.items()),
           source=basis["cancellation"])
    d.rule("manglik.cancel.house_sign", "मांगलिक भंग: स्थान-राशी अपवाद",
           "; ".join(f"{h} व्या स्थानी {signs(s)}" for h, s in manglik.HOUSE_SIGN_EXCEPTIONS.items()),
           source=basis["cancellation"])
    d.rule("manglik.cancel.jupiter", "मांगलिक भंग: गुरू", "गुरू मंगळासोबत किंवा गुरूची मंगळावर 5, 7, 9 वी दृष्टी.",
           source=basis["cancellation"])
    d.rule("manglik.cancel.moon", "मांगलिक भंग: चंद्र-मंगळ", "चंद्र मंगळासोबत एकाच राशीत.",
           source=basis["cancellation"])
    d.rule("manglik.match", "मांगलिक जुळवणी",
           "वर-वधू दोघांत दोष नसेल: none; एकात: one_sided; दोघांत: balanced (जुळवणीसाठी रद्द).")
    d.rule("saturn.sade_sati", "साडेसाती",
           "गोचर शनी जन्मचंद्रापासून 12, 1, 2 स्थानी (अनुक्रमे टप्पा 1, 2, 3).",
           source=cite("engine/transits.py", "(Phaladeepika ch. 26)"))
    d.rule("saturn.ashtama", "अष्टम शनी", "गोचर शनी जन्मचंद्रापासून 8 व्या स्थानी.",
           source=cite("engine/transits.py", "(Phaladeepika ch. 26)"))


def milan(d: Doc) -> None:
    m = "engine/matching.py"
    d.section("४. विवाह गुणमिलन (अष्टकूट, 36 गुण)", "गट व सारण्या वर-वधूच्या चंद्र राशी/नक्षत्रावरून.")
    src = matching.PUBLISHED
    varna_mr = {"shudra": "शूद्र", "vaishya": "वैश्य", "kshatriya": "क्षत्रिय", "brahmin": "ब्राह्मण"}
    d.rule("koota.varna", "वर्ण (1 गुण)", "वराचा वर्ण वधूपेक्षा खालचा नसेल तर 1, नाहीतर 0.",
           "क्रम: " + " < ".join(varna_mr[v] for v in matching.VARNAS), f"{src}: varna",
           table(["राशी", "वर्ण"], [[sign(i), varna_mr[v]] for i, v in enumerate(matching.SIGN_VARNA)]))
    vashya_rows = []
    for i in range(12):
        halves = [matching.vashya(matching.MoonPosition(sign=i, degree=g, nakshatra=0, pada=1)) for g in (1, 20)]
        vashya_rows.append([sign(i), halves[0] if halves[0] == halves[1] else f"0-15: {halves[0]}, 15-30: {halves[1]}"])
    d.rule("koota.vashya", "वश्य (2 गुण)", "दोन चंद्रराशींच्या गटांवरून सारणीतील गुण.", source=f"{src}: vashya",
           extra=table(["राशी", "गट"], vashya_rows) + ["", "ओळ = वर, स्तंभ = वधू:", ""] + table(
               ["वर \\ वधू"] + matching.VASHYAS,
               [[g] + nums(row).split(", ") for g, row in zip(matching.VASHYAS, matching.VASHYA_POINTS, strict=True)]))
    d.rule("koota.tara", "तारा (3 गुण)",
           "एकमेकांच्या जन्मनक्षत्रापासून मोजून 9 ने भागल्यावर 3, 5, 7 आले तर ती दिशा अशुभ; प्रत्येक शुभ दिशेला 1.5.",
           source=f"{src}: tara")
    d.rule("koota.yoni", "योनी (4 गुण)", "दोन नक्षत्रांच्या योनींवरून सारणीतील गुण; 0 = महावैर.",
           source=f"{src}: yoni",
           extra=table(["नक्षत्र", "योनी"], [[star(i), y] for i, y in enumerate(matching.NAKSHATRA_YONI)]) + [""]
           + table(["योनी"] + matching.YONIS,
                   [[y] + row for y, row in zip(matching.YONIS, matching.YONI_POINTS, strict=True)]))
    d.rule("koota.graha_maitri", "ग्रहमैत्री (5 गुण)",
           "चंद्रराशीस्वामी एकच: 5. अन्यथा दोन्ही दिशांच्या नैसर्गिक संबंधावरून: मित्र-मित्र 5, मित्र-सम 4, सम-सम 3, "
           "मित्र-शत्रू 1, सम-शत्रू 0.5, शत्रू-शत्रू 0.", source=f"{src}: graha_maitri")  # fmt: skip
    gana = {"deva": "देव", "manushya": "मनुष्य", "rakshasa": "राक्षस"}
    d.rule("koota.gana", "गण (6 गुण)", "जन्मनक्षत्रांच्या गणांवरून सारणीतील गुण.", source=f"{src}: gana",
           extra=table(["नक्षत्र", "गण"], [[star(i), gana[g]] for i, g in enumerate(matching.NAKSHATRA_GANA)]) + [""]
           + table(["वर \\ वधू"] + list(gana.values()),
                   [[gana[g]] + [matching.GANA_POINTS[g, b] for b in gana] for g in gana]))
    d.rule("koota.bhakoot", "भकूट (7 गुण) व भकूट दोष",
           "चंद्रराशींचे अंतर 2/12, 5/9 किंवा 6/8 असल्यास दोष व 0 गुण; नाहीतर 7. भंग: दोन्ही राशींचा स्वामी एकच किंवा "
           "स्वामी परस्पर मित्र. भंग झाला तरी गुण 0 राहतात.", source=f"{src}: bhakoot")  # fmt: skip
    nadi_mr = {"adi": "आद्य", "madhya": "मध्य", "antya": "अंत्य"}
    d.rule("koota.nadi", "नाडी (8 गुण) व नाडी दोष",
           "एकच नाडी असल्यास दोष व 0 गुण; नाहीतर 8. भंग: एकच राशी पण वेगळी नक्षत्रे; एकच नक्षत्र पण वेगळ्या राशी; "
           "एकच नक्षत्र पण वेगळे चरण. भंग झाला तरी गुण 0 राहतात.", source=f"{src}: nadi",
           extra=table(["नक्षत्र", "नाडी"], [[star(i), nadi_mr[matching.nadi_of(i)]] for i in range(27)]))
    d.rule("koota.band", "एकूण गुणांचा निष्कर्ष",
           "18 पेक्षा कमी: अपुरे; 18-24: स्वीकारार्ह; 25-32: चांगले; 33 व अधिक: उत्तम.",
           source=cite(m, "Widely published bands"))


def strength(d: Doc) -> None:
    f = "engine/shadbala.py"
    d.section("५. ग्रहबल: षड्बल, अष्टकवर्ग, जैमिनी")

    def bala(rule_id: str, title: str, condition: str, quote: str, used: str = "") -> None:
        d.rule(f"shadbala.{rule_id}", title, condition, used, f"BPHS {cite(f, quote)}" if quote else "")

    d.rule("shadbala.required", "आवश्यक षड्बल (रूप)",
           "एकूण बल (विरूप/60) भागिले आवश्यक रूप = गुणोत्तर. 1 किंवा अधिक म्हणजे बलवान.",
           "; ".join(f"{planet(p)} {v:g}" for p, v in constants.REQUIRED_RUPAS.items()),
           cite("engine/constants.py", "BPHS ch. 27 - required Shadbala in rupas"))  # fmt: skip
    bala("uchcha", "उच्चबल", "परम नीच बिंदूपासूनचे अंतर / 3.", "ch. 27 v. 1")
    bala("saptavargaja", "सप्तवर्गज बल",
         "D1, D2, D3, D7, D9, D12, D30: D1 मधील मूलत्रिकोण 45, स्वगृही 30, अधिमित्र 22.5, मित्र 15, सम 7.5, शत्रू 3.75, "
         "अधिशत्रू 1.875. पंचधा मैत्री = नैसर्गिक + तात्कालिक (2,3,4,10,11,12 स्थानी मित्र).", "ch. 27 v. 2-4")
    bala("ojayugma", "ओजयुग्म बल", "चंद्र, शुक्र सम राशीत; इतर विषम राशीत: D1 व D9 प्रत्येकी 15.", "ch. 27 v. 4")
    bala("kendradi", "केंद्रादि बल", "केंद्र 60, पणफर 30, आपोक्लिम 15.", "ch. 27 v. 5")
    bala("drekkana", "द्रेष्काण बल",
         "पुरुष ग्रह (रवी, मंगळ, गुरू) पहिल्या, नपुंसक (बुध, शनी) दुसऱ्या, स्त्री (चंद्र, शुक्र) तिसऱ्या द्रेष्काणात 15.",
         "ch. 27 v. 6")  # fmt: skip
    bala("dig", "दिग्बल", "बलहीन कोनापासूनचे अंतर / 3 (रवी, मंगळ: चतुर्थ; गुरू, बुध: सप्तम; चंद्र, शुक्र: दशम; "
         "शनी: लग्न).", "ch. 27 v. 7")  # fmt: skip
    bala("natonnata", "नतोन्नत बल", "बुध सदैव 60; रवी, गुरू, शुक्र मध्यान्ही 60; चंद्र, मंगळ, शनी मध्यरात्री 60.",
         "v. 8-9 Natonnata")  # fmt: skip
    bala("paksha", "पक्षबल", "शुभ ग्रहांना आणि नेहमी चंद्राला चंद्र-सूर्य अंतर / 3, पापांना 60 वजा ते; चंद्राचे दुप्पट.", "v. 10 Paksha")
    bala("tribhaga", "त्रिभाग बल",
         "दिवसाचे तीन भाग: बुध, रवी, शनी; रात्रीचे: चंद्र, शुक्र, मंगळ (60). गुरूला सदैव 60.", "v. 11 Tribhaga")
    bala("time_lords", "वर्ष, मास, वार, होरा बल", "वर्षेश 15, मासेश 30, वारेश 45, होरेश 60.",
         "v. 12-14 lords of year 15, month 30, day 45, hour 60")
    bala("ayana", "अयनबल", "(24 ± क्रांती) x 1.25. रवी, मंगळ, गुरू, शुक्र उत्तरेत; चंद्र, शनी दक्षिणेत; बुध दोन्हीत. "
         "रवीचे दुप्पट.", "ch. 27 v. 15-17")  # fmt: skip
    bala("cheshta", "चेष्टाबल",
         "शीघ्रोच्च वजा (मध्यम व स्पष्ट रेखांशाची सरासरी), 180 मध्ये घडी करून / 3. रवी व चंद्रासाठी 0 (B.V. Raman "
         "प्रमाणे पुन्हा मोजत नाहीत).", "ch. 27 v. 24-25")  # fmt: skip
    bala("naisargika", "नैसर्गिक बल", "; ".join(f"{planet(p)} {v:.2f}" for p, v in shadbala.NAISARGIKA.items()), "")
    bala("drik", "दृग्बल", "शुभ ग्रहांच्या दृष्टीचा पाव भाग अधिक, पापांचा पाव भाग वजा.", "v. 19")
    bala("sputa_drishti", "स्फुट दृष्टी", "दृष्टी करणाऱ्या व पाहिल्या जाणाऱ्या ग्रहातील अंशांतरावरून 0-60; शनी, मंगळ, गुरू "
         "यांना विशेष दृष्टीत अनुक्रमे +45, +15, +30.", "ch. 26 v. 6-11")  # fmt: skip
    bala("benefics", "षड्बलातील शुभ ग्रह",
         "गुरू, शुक्र; शुक्ल पक्षातील चंद्र; पापग्रहासोबत नसलेला बुध.", "ch. 3 v. 11")
    bala("yuddha", "ग्रहयुद्ध", "मंगळ ते शनीपैकी दोन ग्रह 1 अंशाच्या आत: अधिक उत्तरेचा विजयी; बलातील फरक त्याला मिळतो.",
         "ch. 27 v. 20")  # fmt: skip
    d.rule("ashtakavarga.bav", "भिन्नाष्टकवर्ग",
           "प्रत्येक दात्यापासून मोजून दिलेल्या स्थानांवर 1 बिंदू.",
           source=cite("engine/constants.py", "BPHS ch. 66 - benefic places for each planet"),
           extra=table(["ग्रह \\ दाता"] + [planet(p) for p in constants.SEVEN] + ["लग्न"], [
               [planet(p)] + [" ".join(map(str, places)) for places in row.values()]
               for p, row in constants.ASHTAKAVARGA.items()]))  # fmt: skip
    d.rule("ashtakavarga.sav", "सर्वाष्टकवर्ग", "सात भिन्नाष्टकवर्गांची राशीनुसार बेरीज.",
           f"एकूण {ashtakavarga.SAV_TOTAL}",
           cite("engine/ashtakavarga.py", "Bhinnashtakavarga and Sarvashtakavarga, BPHS ch. 66 and 72"))
    d.rule("jaimini.karakas", "चर कारक", "सात ग्रह राशीतील अंशांच्या उतरत्या क्रमाने: " + ", ".join(jaimini.KARAKAS),
           "7 कारक पद्धत; कारकांश = आत्मकारकाची नवांश राशी",
           cite("engine/jaimini.py", "Jaimini Sutras 1.1.10-18 / BPHS ch. 32, seven-karaka scheme"))
    d.rule("jaimini.arudha", "आरूढ पद",
           "भावस्वामी भावापासून जितका दूर, तितकेच स्वामीपासून पुढे. ते स्थान भाव किंवा त्याचे सप्तम आले तर तिथून 10 वे.",
           source=cite("engine/jaimini.py", "BPHS ch. 29"))


def dasha(d: Doc) -> None:
    d.section("६. दशा")
    d.rule("dasha.vimshottari", "विंशोत्तरी दशा",
           f"जन्म चंद्रनक्षत्रावरून सुरुवात; नक्षत्राचा गेलेला भाग वजा. {dashas.TOTAL} वर्षे, तीन स्तर; अंतर्दशा "
           "दशास्वामीपासून प्रमाणात.",
           "; ".join(f"{planet(p)} {y}" for p, y in constants.VIMSHOTTARI),
           cite("engine/dashas.py", "BPHS ch. 46 (periods) and ch. 51 (sub-periods)"))  # fmt: skip
    basis = dashas_other.BASIS
    d.rule("dasha.yogini", "योगिनी दशा",
           "पहिली योगिनी = (नक्षत्र क्रमांक + 3) भागिले 8 ची बाकी (0 म्हणजे संकटा).",
           f"{dashas_other.YOGINI_CYCLE} वर्षे: " + "; ".join(
               f"{n} ({planet(p)}) {y}" for n, p, y in dashas_other.YOGINIS), basis["yogini"])
    d.rule("dasha.yogini_antar", "योगिनी अंतर्दशा", "प्रमाणात, त्या दशेच्या स्वतःच्या योगिनीपासून.",
           source=basis["yogini_antar"])
    d.rule("dasha.char.order", "चर दशा: क्रम",
           "लग्न राशीपासून; नवव्या राशीवरून सरळ किंवा उलट दिशा.",
           f"सरळ राशी: {signs(sorted(dashas_other.DIRECT_SIGNS))}", basis["char_order"])
    d.rule("dasha.char.years", "चर दशा: वर्षे",
           "राशीपासून तिच्या स्वामीपर्यंत (राशीच्या दिशेने) मोजून 1 वजा; स्वामी स्वराशीत: 12 वर्षे. दोन स्वामी असलेल्या "
           "राशीत दोन्ही तिथेच: 12; एक तिथे: दुसरा घेतात; नाहीतर अधिक ग्रहांसोबतचा, मग अधिक वर्षांचा.",
           "; ".join(f"{sign(s)}: {planets(p)}" for s, p in dashas_other.CO_LORDS.items()), basis["char_years"])
    d.rule("dasha.char.antar", "चर दशा: अंतर्दशा", "बारा समान भाग; स्वतःची राशी शेवटी.", source=basis["char_antar"])


def gochar(d: Doc) -> None:
    t = "engine/transits.py"
    d.section("७. गोचर")
    d.rule("transit.natal_hit", "जन्मबिंदूंवर गोचर",
           f"युती: एकाच राशीत व {transits.CONJUNCTION_ORB:g} अंशांच्या आत. दृष्टी: राशीदृष्टी (राहू-केतू फक्त 7 वी).",
           source=cite(t, "the full sign aspects of BPHS ch. 26"))
    d.rule("transit.degree_hit", "अंशात्मक गोचर",
           f"{planets(transits.FAST_PLANETS)}: जन्मबिंदूपासून किंवा त्यावरील अचूक दृष्टीपासून "
           f"{transits.CONJUNCTION_ORB:g} अंशांत येण्याचा पहिला दिवस ({transits.DEGREE_HIT_DAYS} दिवसांत).",
           source=cite(t, "of an exact full aspect on it (BPHS ch. 26)"))
    d.rule("transit.events", "दिनांकित घटना",
           f"राशीप्रवेश; {planets(transits.STATION_PLANETS)} वक्री/मार्गी; {planets(transits.CROSSING_PLANETS)} "
           "लग्न, चंद्र, रवी व चालू दशास्वामींवरून जाणे.",
           f"मागील {transits.DAYS_BACK} दिवस, पुढील {transits.DAYS_AHEAD} दिवस")  # fmt: skip
    d.rule("transit.double", "गुरू-शनी द्विगोचर",
           "गुरू व शनी दोघेही त्या भावाच्या राशीत किंवा त्यावर दृष्टी ठेवून.",
           f"भाव {nums(transits.FOCUS_HOUSES)}",
           f"{cite('backend/findings/transits.py', 'follows K. N. Rao')}'s published method")
    cfg = scoring.config()["transit_focus"]
    src = "; ".join([
        cite("backend/findings/transits.py", "dasha lords BPHS ch. 46"),
        cite("backend/findings/transits.py", "Ashtakavarga bindus BPHS ch. 66-72"),
        cite("backend/findings/transits.py", "kendra and trikona BPHS ch. 34"),
    ])  # fmt: skip
    d.rule("transit.focus", "महत्त्वाचे गोचर ग्रह निवडण्याचे गुण",
           "प्रत्येक ग्रहाला (चंद्र वगळून) खालील घटकांचे गुण देऊन सर्वाधिक गुणांचे ग्रह निवडतात. गुणांचे वजन "
           f"उत्पादनाने ठरवलेले आहे; शास्त्रीय स्रोत फक्त घटकांसाठी नोंदलेला आहे: {src}.",
           source=src, extra=["```yaml", yaml.safe_dump(cfg, sort_keys=False).strip(), "```"])  # fmt: skip


def panchang(d: Doc) -> None:
    d.section("८. पंचांग व दिवसाचे भाग")
    b = daily.BASIS
    d.rule("panchang.tithi", "तिथी", "चंद्र-सूर्य अंतराचे प्रत्येक 12 अंश.", source=b["tithi"])
    d.rule("panchang.vara", "वार", "सूर्योदय ते सूर्योदय.", source=b["vara"])
    d.rule("panchang.nakshatra", "नक्षत्र व चरण", "चंद्राचा निरयन रेखांश 27 समान भागांत; प्रत्येकी 4 चरण.",
           source=b["nakshatra"])
    d.rule("panchang.yoga", "नित्ययोग", "सूर्य + चंद्र रेखांश 27 समान भागांत.", source=b["yoga"])
    d.rule("panchang.karana", "करण", "अर्धी तिथी; पहिले किंस्तुघ्न, शेवटची तीन शकुनी, चतुष्पाद, नाग; बाकी सात चर करणे.",
           source=b["karana"])
    d.rule("panchang.sunrise", "सूर्योदय", "सूर्यबिंबाचे केंद्र क्षितिजावर, वक्रीभवन नाही.", source=b["sunrise"])
    d.rule("panchang.moonrise", "चंद्रोदय", "बिंबाची वरची कड, वक्रीभवन व लंबन धरून.", source=b["moonrise"])
    for key, title, parts in (("rahu_kalam", "राहुकाळ", daily.RAHU_PART), ("yamaganda", "यमगंड", daily.YAMAGANDA_PART),
                              ("gulika", "गुलिक काळ", daily.GULIKA_PART)):  # fmt: skip
        d.rule(f"panchang.{key}", title, "दिनमानाचे 8 भाग; वारानुसार भाग क्रमांक.",
               "; ".join(f"{day(w)} {n}" for w, n in zip(constants.WEEKDAYS, parts, strict=True)), b[key])
    d.rule("panchang.abhijit", "अभिजित मुहूर्त", "दिनमानाच्या 15 मुहूर्तांपैकी 8 वा; बुधवारी वापरत नाहीत.",
           source=b["abhijit"])
    d.rule("panchang.choghadiya", "चौघडिया",
           "दिवस व रात्र प्रत्येकी 8 भाग. दिवस वारेशाच्या चौघडियापासून; रात्र वारापासून पाचव्या वाराच्या चौघडियापासून, "
           "पाच-पाच स्थानांनी.",
           "; ".join(f"{n} ({daily.CHOGHADIYA_QUALITY[n]})" for n in daily.CHOGHADIYA), b["choghadiya"])
    d.rule("panchang.hora", "होरा", "वारेशापासून गतीक्रमाने: " + planets(daily.HORA_ORDER) + ".", source=b["hora"])
    d.rule("panchang.month", "चांद्रमास",
           "अमावास्येनंतर सूर्याच्या राशीवरून अमान्त महिना (मीन = चैत्र). संक्रांत नसलेला महिना अधिक; दोन संक्रांती "
           "असलेला क्षय. पौर्णिमान्त पद्धतीत वद्य पक्षाला पुढील महिन्याचे नाव.", source=lunar.MONTH_BASIS)  # fmt: skip


def muhurtas(d: Doc) -> None:
    d.section("९. मुहूर्त", "दिवसाच्या वेळाच तपासतात. खालील कोणताही कठोर नियम मोडला तर ती वेळ बाद; बाकी वेळांना गुण.")
    b = muhurta.BASIS
    kinds = {"marriage": "विवाह", "griha_pravesh": "गृहप्रवेश", "vehicle": "वाहन खरेदी",
             "business_start": "व्यवसायारंभ", "naming": "नामकरण", "travel": "प्रवास",
             "property": "मालमत्ता"}  # fmt: skip
    for kind, r in muhurta.RULES.items():
        d.rule(f"muhurta.{kind}", f"मुहूर्त: {kinds[kind]}",
               f"नक्षत्र यापैकीच: {stars(r.nakshatras)}. शुभ वार: {days(r.good_weekdays)}. वर्ज्य वार: "
               f"{days(r.bad_weekdays)}." + (" ऋतुनियम (अस्त, अधिक मास, खरमास, चातुर्मास) लागू." if r.seasonal else ""),
               source=f"{b['nakshatra']}; {b['weekday']}")

    def tithis(numbers) -> str:
        return ", ".join(LABELS["tithi"][daily.TITHIS[n - 1]] + f" ({n})" for n in sorted(numbers))

    d.rule("muhurta.tithi", "तिथी नियम", f"वर्ज्य: {tithis(muhurta.BAD_TITHIS)}. शुभ: {tithis(muhurta.GOOD_TITHIS)}.",
           source=b["tithi"])
    d.rule("muhurta.yoga", "अशुभ योग वर्ज्य",
           ", ".join(LABELS["yoga"][y] for y in daily.YOGAS if y in muhurta.BAD_YOGAS), source=b["yoga"])
    d.rule("muhurta.karana", "भद्रा वर्ज्य", "विष्टि करण वर्ज्य.", source=b["karana"])
    d.rule("muhurta.periods", "राहुकाळ, यमगंड, गुलिक वर्ज्य", "या काळातील वेळ बाद.", source=b["rahu_kalam"])
    d.rule("muhurta.guru_shukra", "गुरू-शुक्र अस्त", "विवाह व गृहप्रवेश: गुरू किंवा शुक्र अस्त असल्यास दिवस बाद.",
           source=b["guru_shukra_asta"])
    d.rule("muhurta.adhik", "अधिक मास", "विवाह व गृहप्रवेश वर्ज्य.", source=b["adhik_maas"])
    d.rule("muhurta.kharmas", "खरमास", f"सूर्य {sign(8)} किंवा {sign(11)} राशीत.", source=b["kharmas"])
    d.rule("muhurta.chaturmas", "चातुर्मास", "आषाढ शुक्ल 11 ते कार्तिक शुक्ल 11.", source=b["chaturmas"])
    d.rule("muhurta.tara_bala", "ताराबल",
           "जन्मनक्षत्रापासून 9 च्या फेऱ्यात 3 (विपत्), 5 (प्रत्यरी), 7 (वध) असल्यास -15; नाहीतर +5.",
           source=b["tara_bala"])
    d.rule("muhurta.chandra_bala", "चंद्रबल",
           f"जन्मराशीपासून चंद्र {nums(sorted(muhurta.GOOD_CHANDRA))} स्थानी +10; 8 व्या स्थानी -15.",
           source=b["chandra_bala"])
    d.rule("muhurta.score", "वेळेचे गुण",
           "आधार 50; योग्य नक्षत्र +10, शुभ वार +10, शुभ तिथी +10, अभिजित +10, शुभ चौघडिया +10, अशुभ चौघडिया -10, "
           "तसेच ताराबल व चंद्रबल.", f"किमान कालावधी {muhurta.MINIMUM.seconds // 60} मिनिटे")  # fmt: skip


def calendar(d: Doc) -> None:
    f = "engine/festivals.py"
    d.section("१०. सण व व्रते", "महिना अमान्त. दिलेल्या क्षणी तिथी असलेला दिवस; दोन दिवस असल्यास पहिला ('नंतरचा' "
              "म्हटलेल्यांना दुसरा). वार्षिक सण अधिक मासात साजरे होत नाहीत.")  # fmt: skip
    d.rule("festival.day_choice", "तिथी क्षणावर नसल्यास",
           "रात्रीच्या नियमांत सूर्योदयाला तिथी असलेला दिवस; अन्यथा ज्या सूर्योदय-दिवसात तिथी सुरू होते तो. प्रदोष व "
           "विनायकी, गणेश चतुर्थी व वसंत पंचमीसाठी ज्या दिवशी तिथी त्या काळाचा अधिक भाग व्यापते तो.",
           f"मध्यान्ह काळ = दिनमानाचा {festivals.DAY_PERIODS['madhyahna_kaal']} भाग; "
           f"पूर्वाह्ण काळ = दिनमानाचा {festivals.DAY_PERIODS['purvahna_kaal']} भाग; प्रदोष काळ = रात्रीमानाचा "
           f"{festivals.NIGHT_PERIODS['pradosh_kaal']} भाग")  # fmt: skip
    moments = {"sunrise": "सूर्योदय", "purvahna": "पूर्वाह्ण", "madhyahna": "मध्यान्ह", "aparahna": "अपराह्ण",
               "pradosh": "प्रदोष", "nishita": "निशीथ", "moonrise": "चंद्रोदय", "madhyahna_kaal": "मध्यान्ह काळ",
               "pradosh_kaal": "प्रदोष काळ", "purvahna_kaal": "पूर्वाह्ण काळ (सूर्योदय ते मध्यान्ह)"}  # fmt: skip
    seen: dict[str, int] = {}
    for r in festivals.VRATS + festivals.FESTIVALS:
        seen[r.id] = seen.get(r.id, 0) + 1
        month = LABELS["month"][r.month] if r.month else "प्रत्येक महिना"
        only = "" if len(r.traditions) == 2 else f" फक्त {'मराठी' if r.traditions == ('mr',) else 'हिंदी'} परंपरा."
        d.rule(f"festival.{r.id}" + (f".{r.tithi}" if r in festivals.VRATS else ""), FESTIVAL_NAMES[r.id],
               f"{month}, {LABELS['tithi'][daily.TITHIS[r.tithi - 1]]} ({r.tithi}); तपासण्याचा क्षण: {moments[r.moment]}."
               + (" दोन दिवस असल्यास नंतरचा." if r.later else "") + only, source=r.basis)
    d.rule("festival.dhulivandan", FESTIVAL_NAMES["dhulivandan"], "होळी दहनाचा पुढचा दिवस.", source=festivals.CHINTAMANI)
    d.rule("festival.angarki", "अंगारकी", "संकष्टी चतुर्थी मंगळवारी आल्यास.")
    d.rule("festival.makar_sankranti", "मकर संक्रांत",
           "सूर्याचा निरयन मकर प्रवेश; सूर्यास्तानंतर झाल्यास पुढचा दिवस.",
           source=cite(f, "Widely published standard method (drik almanac practice)"))


def annual(d: Doc) -> None:
    d.section("११. वर्षफल (ताजिक)")
    b = varshaphal.BASIS
    d.rule("varshaphal.solar_return", "वर्षप्रवेश", "सूर्य जन्मकालीन निरयन रेखांशावर परत येतो तो क्षण.",
           source=b["solar_return"])
    d.rule("varshaphal.muntha", "मुंथा", "पूर्ण झालेल्या प्रत्येक वर्षाला लग्न एक राशी पुढे.", source=b["muntha"])
    d.rule("varshaphal.office_bearers", "पंचाधिकारी",
           "मुंथेश, जन्मलग्नेश, वर्षलग्नेश, त्रिराशीपती, दिनरात्रीपती (दिवसा सूर्यराशीस्वामी, रात्री चंद्रराशीस्वामी).",
           source=b["office_bearers"],
           extra=table(["वर्षलग्न", "त्रिराशीपती (दिवस)", "त्रिराशीपती (रात्र)"],
                       [[sign(i), planet(a), planet(n)] for i, (a, n) in enumerate(
                           zip(varshaphal.TRIRASHI_DAY, varshaphal.TRIRASHI_NIGHT, strict=True))]))
    d.rule("varshaphal.pancha_vargiya", "पंचवर्गीय बल (20 पैकी)",
           "क्षेत्र 30, उच्च 20, हद्दा 15, द्रेष्काण 10, नवांश 5 यांची बेरीज / 4. स्वतःचे: पूर्ण; मित्र: 3/4; सम: 1/2; "
           "शत्रू: 1/4.", source=b["strength"],
           extra=table(["राशी", "हद्दा (ग्रह, अंशापर्यंत)"], [
               [sign(i), ", ".join(f"{planet(p)} {u}" for p, u in row)] for i, row in enumerate(varshaphal.HADDA)]))
    d.rule("varshaphal.friendship", "ताजिक मैत्री", "वर्षकुंडलीत 3, 5, 9, 11 मित्र; 1, 4, 7, 10 शत्रू; बाकी सम.",
           source=b["friendship"])
    d.rule("varshaphal.drekkana", "द्रेष्काण स्वामी",
           "मेषेपासून 36 द्रेष्काणांचे स्वामी क्रमाने: " + planets(varshaphal.DECAN_LORDS) + " (पुनरावृत्ती).",
           source=b["drekkana"])
    d.rule("varshaphal.year_lord", "वर्षेश",
           "वर्षलग्नावर दृष्टी असलेला सर्वात बलवान अधिकारी; कोणी नसल्यास मुंथेश. ताजिक दृष्टी: 2, 6, 8, 12 वगळून सर्व.",
           source=b["year_lord"])
    d.rule("varshaphal.moon_year_lord", "वर्षेश चंद्र आल्यास",
           "चंद्राशी इत्थशाल करणारा (सर्वात बलवान) ग्रह; नसल्यास त्रिराशीपती चंद्र असल्यास चंद्र, नाहीतर चंद्रराशीस्वामी.",
           "दीप्तांश: " + "; ".join(f"{planet(p)} {v}" for p, v in varshaphal.DEEPTAMSHA.items()), b["moon_year_lord"])
    d.rule("varshaphal.mudda", "मुद्दा दशा",
           "(जन्मनक्षत्र क्रमांक + पूर्ण वर्षे - 2) ला 9 ने भागून सुरुवात; विंशोत्तरी प्रमाणात एक वर्ष.",
           "क्रम: " + planets(varshaphal.MUDDA_ORDER), b["mudda"])


def judgement(d: Doc) -> None:
    s = "backend/findings/scoring.py"
    cfg = scoring.config()
    d.section("१२. फलादेशाचे निर्णय नियम (अहवाल)", "हे आकडे उत्पादनाने ठरवलेले आहेत; जिथे शास्त्रीय स्रोत नोंदलेला "
              "नाही तिथे तसे लिहिले आहे. लेखन-नियम `docs/KUNDLI_RULES.md` मध्ये आहेत.")  # fmt: skip
    sources = cite(s, "BPHS ch. 72 (SAV), ch. 3 (dignity), ch. 24 (house lords in houses), ch. 26 (aspects), "
                      "ch. 27 (Shadbala)")  # fmt: skip

    def yml(value) -> list[str]:
        return ["```yaml", yaml.safe_dump(value, sort_keys=False).strip(), "```"]

    d.rule("judge.house_score", "भाव गुण (10 पैकी)",
           "सर्वाष्टकवर्ग, भावेशाची प्रतिष्ठा, स्थान, षड्बल, भावावरील प्रभाव व नवांश यांची भारित बेरीज.",
           source=sources, extra=yml({k: cfg[k] for k in ("house_score", "sav_range", "shadbala_range", "dignity",
                                                          "placement", "influence")}))  # fmt: skip
    d.rule("judge.planet_strength", "ग्रहाचे सामर्थ्य (0-1)",
           "D1 प्रतिष्ठा, षड्बल गुणोत्तर व D9 प्रतिष्ठा यांची सरासरी. राहू-केतूचे षड्बल 0.5. नीचभंग असल्यास वेगळे मूल्य.",
           source=sources)
    d.rule("judge.areas", "विषयानुसार भाव व कारक", "प्रत्येक विषयासाठी खालील भाव व कारक ग्रह.",
           source=cite("backend/findings/weights.yaml", "natural significator (karaka, BPHS ch. 32)"),
           extra=yml(cfg["areas"]))
    d.rule("judge.finding", "विषयाचा निष्कर्ष",
           "जन्मकुंडली, दशा व गोचर यांची भारित बेरीज; किमान दोन स्वतंत्र घटक जुळले नाहीत तर निष्कर्ष फक्त पूरक.",
           yaml.safe_dump({**cfg["finding"], **cfg["thresholds"]}, default_flow_style=True, width=999).strip())
    d.rule("judge.dasha_connected", "दशा विषय जागवते",
           "दशास्वामी त्या भावाचा स्वामी, त्यात बसलेला किंवा त्यावर दृष्टी ठेवणारा.",
           source=cite(s, "(BPHS ch. 46-47)"))
    d.rule("judge.period_tone", "काळ अनुकूल की तयारीचा",
           "दशास्वामींचे सरासरी सामर्थ्य; शेवटचा स्वामी 1, 5, 9 चा स्वामी असल्यास +0.1, 6, 8, 12 चा असल्यास -0.05; तो "
           "8 किंवा 12 स्थानी असल्यास -0.05. 0.5 किंवा अधिक: अनुकूल.",
           source=cite("backend/findings/windows.py", "BPHS ch. 47 and 48"))
    d.rule("judge.saturn_tone", "शनीकाळात 'अनुकूल' नाही",
           "साडेसाती/अष्टम शनी काळ 'तयारी'चा: अनुकूल अंतर्दशा त्या तारखांवर विभागली जाते. अहवालातील सर्व काळ (महिना-"
           "योजना, पुढील वर्षे, विषयांचे अनुकूल काळ) याच एका कालक्रमातून घेतले जातात; महिन्याचा रंग प्रत्यंतर दशेवर ठरत नाही.")
    d.rule("judge.yoga_use", "योगाचा वापर",
           "योगातील ग्रहांचे सरासरी सामर्थ्य 0.5 किंवा अधिक असेल तरच बलस्थान; केमद्रुम व दैन्य परिवर्तन 'लक्ष द्या'.",
           "; ".join(f"{mr('yogas', k)}: {v}" for k, v in builder.YOGA_AREAS.items()),
           "प्रत्येक योगाचा स्रोत विभाग २ प्रमाणे")  # fmt: skip
    d.rule("judge.text_band", "वाक्याची तीव्रता",
           "सामर्थ्य 0.6+ strong, 0.45+ medium, नाहीतर weak. भाव सर्वाष्टकवर्ग 30+ strong, 25+ medium. गोचर बिंदू 5+ "
           "strong, 2 किंवा कमी weak.")  # fmt: skip
    free = yaml.safe_load((ROOT / "content" / "free" / "basis.yaml").read_text(encoding="utf-8"))
    d.rule("judge.horoscope_houses", "राशीभविष्य: कोणता गोचर ग्रह पाहतात",
           "दिवस व आठवडा: चंद्र जन्मराशीपासून; महिना: रवी (लग्न माहीत असल्यास लग्नापासून); वर्ष: गुरू चंद्रराशीपासून. "
           "महिना व वर्षात शनीचे स्थानही.", source=free["h_moon_house"]["basis"])  # fmt: skip
    d.rule("judge.horoscope_support", "राशीभविष्य: अष्टकवर्ग आधार",
           "गोचर ग्रहाचे बिंदू 5 किंवा अधिक: जास्त; 4: मध्यम; त्याहून कमी: कमी.", source=free["h_support"]["basis"])
    d.rule("judge.matching_display", "गुणमिलन: जमेची बाजू", "कूटाला निम्मे किंवा अधिक गुण असल्यास जमेची बाजू.")
    d.rule("judge.first_view", "कुंडली पहिले पान", "भाव गुण 5 किंवा अधिक: बलस्थान; षड्बल गुणोत्तर 1 किंवा अधिक: बलवान ग्रह.")
    for value, want in ((0.6, "strong"), (0.45, "medium"), (0.44, "weak")):
        if composer.band_of(value) != want:
            raise SystemExit("composer.band_of changed: update judge.text_band")


def content_sources(d: Doc) -> None:
    d.section("परिशिष्ट अ: अहवालातील वाक्यांचे नोंदलेले आधार",
              "`content/interpretations/mr/` मधील प्रत्येक ओळख-क्रमांकाचा आधार व verified, जसा नोंदला आहे. वाक्ये "
              "`library_mr.md` मध्ये आहेत.")  # fmt: skip
    for path in sorted((ROOT / "content" / "interpretations" / "mr").glob("*.yaml")):
        entries = yaml.safe_load(path.read_text(encoding="utf-8"))
        rows = [[k, v.get("basis") or NONE, str(bool(v.get("verified"))).lower()]
                for k, v in entries.items() if isinstance(v, dict) and ("basis" in v or "verified" in v)]  # fmt: skip
        if rows:
            d.lines += ["", f"### {path.stem}", ""] + table(["ओळख-क्रमांक", "आधार", "verified"], rows)
    free = yaml.safe_load((ROOT / "content" / "free" / "basis.yaml").read_text(encoding="utf-8"))
    d.section("परिशिष्ट आ: मोफत सेवांच्या मजकुराचे आधार")
    d.lines += [""] + table(["गट", "आधार", "verified"],
                            [[k, v["basis"], str(v["verified"]).lower()] for k, v in free.items()])


def build() -> tuple[str, Doc]:
    d = Doc()
    for part in (basics, yogas, doshas, milan, strength, dasha, gochar, panchang, muhurtas, calendar, annual,
                 judgement):  # fmt: skip
        part(d)
    content_sources(d)
    header = [
        "# ज्योतिष नियम तपासणी",
        "",
        "हे पान `tools/export_rules_review.py` ने कोडमधून तयार होते; हाताने बदलू नका. सूचना प्रत्येक नियमाखाली `>` ने "
        "सुरू होणाऱ्या ओळीत वेगळ्या प्रतीवर लिहून मालकाकडे पाठवा. पद्धत: `HOW_TO_REVIEW.md`.",
        "",
        f"- एकूण नियम: {len(d.ids)}",
        f"- स्रोत नोंदलेला नसलेले नियम: {len(d.unsourced)}",
        "- कोडमधील नियमांसाठी तज्ज्ञ पडताळणीची कोणतीही नोंद नाही, म्हणून सर्व `verified: false`.",
        "- स्रोत इंग्रजीत, कोडमध्ये नोंदल्याप्रमाणेच. ते मूळ ग्रंथाशी अजून ताडून पाहिलेले नाहीत. 'Widely published' "
        "म्हणजे प्रचलित पद्धत, विशिष्ट ग्रंथ नव्हे.",
    ]
    footer = ["", "## परिशिष्ट इ: नियम कोणत्या कोडवरून (फिंगरप्रिंट)", "",
              "यापैकी फाईल बदलली तर हे पान पुन्हा तयार करावे लागते आणि वरील शब्दरचना तपासावी.", ""]  # fmt: skip
    footer += table(["फाईल", "sha256"], [
        [f"`{p}`", hashlib.sha256((ROOT / p).read_bytes()).hexdigest()[:12]] for p in LOGIC])  # fmt: skip
    return "\n".join(header + d.lines + footer) + "\n", d


def main(argv: list[str]) -> int:
    text, d = build()
    if "--check" in argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print(f"out of date: {OUT.name} (run python tools/export_rules_review.py)")
            return 1
        return 0
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.name}: {len(d.ids)} rules, {len(d.unsourced)} without a source")
    print("\n".join(d.unsourced))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
