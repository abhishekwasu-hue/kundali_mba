"""The traditional starting syllables of a name by the Moon's nakshatra pada (avakahada chakra, PROMPT 17 B3)."""

# 27 nakshatras from Ashwini, four padas each
_TABLE = """
चू चे चो ला | ली लू ले लो | अ ई उ ए | ओ वा वी वू | वे वो का की | कू घ ङ छ | के को हा ही | हू हे हो डा | डी डू डे डो
मा मी मू मे | मो टा टी टू | टे टो पा पी | पू ष ण ठ | पे पो रा री | रू रे रो ता | ती तू ते तो | ना नी नू ने | नो या यी यू
ये यो भा भी | भू धा फा ढा | भे भो जा जी | खी खू खे खो | गा गी गू गे | गो सा सी सू | से सो दा दी | दू थ झ ञ | दे दो चा ची
"""
_CELLS = _TABLE.replace("\n", "|").split("|")
SYLLABLES: tuple[tuple[str, ...], ...] = tuple(tuple(c.split()) for c in _CELLS if c.strip())
_SHORT = str.maketrans({"ी": "ि", "ू": "ु", "ई": "इ", "ऊ": "उ"})


def syllable(nakshatra: int, pada: int) -> str:
    """`nakshatra` 0..26, `pada` 1..4."""
    return SYLLABLES[nakshatra][pada - 1]


def same(a: str, b: str) -> bool:
    """Long and short vowels count as the same starting sound."""
    return a.translate(_SHORT) == b.translate(_SHORT)
