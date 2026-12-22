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


def search(db: Session, q: str, lang: str = "en", limit: int = 10) -> list[dict]:
    prefix = normalise(q)
    if len(prefix) < 2:
        return []
    places = _query(db, prefix, limit)
    if not places and any("\u0900" <= c <= "\u097f" for c in prefix):
        places = _query(db, transliterate(prefix), limit)
    out = []
    for p in places:
        local = {"mr": p.name_mr, "hi": p.name_hi}.get(lang)
        out.append(
            {
                "id": p.id, "name": local or p.name, "name_en": p.name, "district": p.district, "state": p.state,
                "country": p.country, "latitude": p.latitude, "longitude": p.longitude,
                "timezone": zone_for(p.latitude, p.longitude),
            }  # fmt: skip
        )
    return out
