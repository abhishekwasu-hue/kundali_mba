"""Place search over the local GeoNames gazetteer, in Latin or Devanagari."""

import unicodedata

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from backend.app.db import Place, PlaceName
from engine.timezones import zone_for

_VOWELS = dict(zip("अआइईउऊऋएऐओऔऍऑ", ["a", "a", "i", "i", "u", "u", "ri", "e", "ai", "o", "au", "e", "o"], strict=True))
_SIGNS = dict(zip("ािीुूृेैोौॅॉ", ["a", "i", "i", "u", "u", "ri", "e", "ai", "o", "au", "e", "o"], strict=True))
_CONSONANTS = dict(
    zip(
        "कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ",
        "k kh g gh n ch chh j jh n t th d dh n t th d dh n p ph b bh m y r l v sh sh s h l".split(),  # noqa: SIM905
        strict=True,
    )
)


def normalise(text: str) -> str:
    """Case, accents, nukta and chandrabindu are ignored."""
    text = unicodedata.normalize("NFD", text.strip().casefold())
    text = "".join(c for c in text if not (unicodedata.combining(c) and c < "\u0900") and c != "\u093c")
    return unicodedata.normalize("NFC", text.replace("\u0901", "\u0902"))


def transliterate(text: str) -> str:
    """Rough Devanagari -> Latin, for villages that GeoNames lists only in Latin."""
    out: list[str] = []
    chars = normalise(text)
    for i, c in enumerate(chars):
        following = chars[i + 1] if i + 1 < len(chars) else ""
        if c in _CONSONANTS:
            out.append(_CONSONANTS[c])
            # the inherent vowel, dropped before another vowel sign, a virama or at the end of a word
            if following and following not in _SIGNS and following != "्" and following != " ":
                out.append("a")
        elif c in _VOWELS:
            out.append(_VOWELS[c])
        elif c in _SIGNS:
            out.append(_SIGNS[c])
        elif c == "ं":
            out.append("m" if following in "पफबभम" else "n")
        elif c != "्":
            out.append(c)
    return "".join(out)


def _query(db: Session, prefix: str, limit: int) -> list[Place]:
    pattern = prefix.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
    exact = func.max(case((PlaceName.name_norm == prefix, 1), else_=0))
    ids = db.execute(
        select(PlaceName.place_id)
        .join(Place, Place.id == PlaceName.place_id)
        .where(PlaceName.name_norm.like(pattern, escape="\\"))
        .group_by(PlaceName.place_id, Place.population)
        .order_by(exact.desc(), Place.population.desc())
        .limit(limit)
    ).scalars().all()  # fmt: skip
    rows = {p.id: p for p in db.scalars(select(Place).where(Place.id.in_(ids)))}
    return [rows[i] for i in ids]


# GeoNames has its states in Latin only: [Marathi, Hindi]
_STATES = {
    "Andaman and Nicobar": ("अंदमान आणि निकोबार", "अंडमान और निकोबार"),
    "Andhra Pradesh": ("आंध्र प्रदेश", "आंध्र प्रदेश"),
    "Arunachal Pradesh": ("अरुणाचल प्रदेश", "अरुणाचल प्रदेश"),
    "Assam": ("आसाम", "असम"),
    "Bihar": ("बिहार", "बिहार"),
    "Chandigarh": ("चंदीगड", "चंडीगढ़"),
    "Chhattisgarh": ("छत्तीसगड", "छत्तीसगढ़"),
    "Dadra and Nagar Haveli and Daman and Diu": ("दादरा, नगर हवेली, दमण आणि दीव", "दादरा, नगर हवेली, दमन और दीव"),
    "Delhi": ("दिल्ली", "दिल्ली"),
    "Goa": ("गोवा", "गोवा"),
    "Gujarat": ("गुजरात", "गुजरात"),
    "Haryana": ("हरियाणा", "हरियाणा"),
    "Himachal Pradesh": ("हिमाचल प्रदेश", "हिमाचल प्रदेश"),
    "Jammu and Kashmir": ("जम्मू आणि काश्मीर", "जम्मू और कश्मीर"),
    "Jharkhand": ("झारखंड", "झारखंड"),
    "Karnataka": ("कर्नाटक", "कर्नाटक"),
    "Kerala": ("केरळ", "केरल"),
    "Ladakh": ("लडाख", "लद्दाख"),
    "Laccadives": ("लक्षद्वीप", "लक्षद्वीप"),
    "Lakshadweep": ("लक्षद्वीप", "लक्षद्वीप"),
    "Madhya Pradesh": ("मध्य प्रदेश", "मध्य प्रदेश"),
    "Maharashtra": ("महाराष्ट्र", "महाराष्ट्र"),
    "Manipur": ("मणिपूर", "मणिपुर"),
    "Meghalaya": ("मेघालय", "मेघालय"),
    "Mizoram": ("मिझोरम", "मिज़ोरम"),
    "Nagaland": ("नागालँड", "नागालैंड"),
    "Odisha": ("ओडिशा", "ओडिशा"),
    "Puducherry": ("पुदुच्चेरी", "पुदुचेरी"),
    "Punjab": ("पंजाब", "पंजाब"),
    "Rajasthan": ("राजस्थान", "राजस्थान"),
    "Sikkim": ("सिक्कीम", "सिक्किम"),
    "Tamil Nadu": ("तमिळनाडू", "तमिलनाडु"),
    "Telangana": ("तेलंगणा", "तेलंगाना"),
    "Tripura": ("त्रिपुरा", "त्रिपुरा"),
    "Uttar Pradesh": ("उत्तर प्रदेश", "उत्तर प्रदेश"),
    "Uttarakhand": ("उत्तराखंड", "उत्तराखंड"),
    "West Bengal": ("पश्चिम बंगाल", "पश्चिम बंगाल"),
}


def _district_names(db: Session, places: list[Place], lang: str) -> dict[tuple[str, str], str]:
    """(district, state) to the district's own name in `lang`, from the gazetteer's place of that name."""
    wanted = {normalise(p.district): p.district for p in places if p.district}
    if lang not in ("mr", "hi") or not wanted:
        return {}
    column = Place.name_mr if lang == "mr" else Place.name_hi
    rows = db.execute(
        select(PlaceName.name_norm, Place.state, column)
        .join(Place, Place.id == PlaceName.place_id)
        .where(PlaceName.name_norm.in_(wanted), Place.country == "IN", column.is_not(None), column != "")
        .order_by(Place.population)  # the largest of a name is written last and so wins
    )
    return {(wanted[key], state): local for key, state, local in rows}


def search(db: Session, q: str, lang: str = "en", limit: int = 10) -> list[dict]:
    prefix = normalise(q)
    if len(prefix) < 2:
        return []
    places = _query(db, prefix, limit)
    if not places and any("\u0900" <= c <= "\u097f" for c in prefix):
        places = _query(db, transliterate(prefix), limit)
    districts = _district_names(db, places, lang)
    out = []
    for p in places:
        local = {"mr": p.name_mr, "hi": p.name_hi}.get(lang)
        extra = {}
        if lang in ("mr", "hi"):
            state = _STATES.get(p.state)
            found = {
                "district_local": districts.get((p.district, p.state)),
                "state_local": state and state[lang == "hi"],
                "country_local": "भारत" if p.country == "IN" else None,
            }
            extra = {k: v for k, v in found.items() if v}
        out.append(
            {
                **extra,
                "id": p.id, "name": local or p.name, "name_en": p.name, "district": p.district, "state": p.state,
                "country": p.country, "latitude": p.latitude, "longitude": p.longitude,
                "timezone": zone_for(p.latitude, p.longitude, p.country),
            }  # fmt: skip
        )
    return out
