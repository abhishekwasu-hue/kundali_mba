"""The short copy of the complete patrika to hand to others (PROMPT 17 B2: health and relationship details are never
shown to family). It fails closed:

- only the sections named in SECTIONS go (an allow list): a new section stays out until it is added here. The
  chapters that read every house or predict from it, the health and family chapters and the questions stay out;
- what the person typed on the order form (blocks marked "typed") and every private block stay out;
- every remaining paragraph, list item, table row and card is screened for words of marriage, partners, children,
  pregnancy, health, illness and relationships in Marathi, Hindi and English, and dropped on a match. The screen
  takes a doubtful word as a match ("partnership", and a marriage sense of लग्न, which also means the ascendant).

docs/OPEN_QUESTIONS.md B1052: the owner may widen the list."""

import re

from . import common as c
from . import phrases

SECTIONS = ("cover", "glance", "basic", "charts", "relations", "strength", "ashtakavarga", "dashas", "saturn",
            "career", "income", "wealth", "timeline", "glossary")  # fmt: skip
GLANCE_ROWS = ("marriage", "children", "health")
TIMELINE_ROWS = ("marriage", "children", "home_move")

_ENGLISH = (
    r"marri\w*|marry\w*|marital\w*|wedding\w*|wedded|spous\w*|wife|wives|husbands?|partner\w*|couples?|in-laws?|"
    r"divorc\w*|separation|separated|relationships?|romance|romantic\w*|love[ds]?|lovers?|affairs?|intima\w*|sexual\w*|"
    r"child\w*|children|sons?|daughters?|progeny|offspring|bab(y|ies)|pregnan\w*|conceiv\w*|conception|fertil\w*|"
    r"infertil\w*|ivf|miscarr\w*|adopt(ed|ion)|"
    r"health\w*|ill|illness\w*|sick\w*|disease\w*|ailment\w*|medical\w*|medicine\w*|doctors?|physician\w*|surg\w*|"
    r"hospital\w*|operations? (on|of) the body|injur\w*|wounds?|diabet\w*|depress\w*|anxiety|disorder\w*|therap\w*|"
    r"stress\w*|fatigue|tiredness|physique|bod(y|ies|ily)|longevity|lifespan|death|die[ds]?|dying|"
    r"sleep\w*|diet\w*|breath\w*|meditat\w*|exercise\w*|mental\w*|peace of mind|restless\w*|"
    r"darakaraka|darapada|upapada|putrakaraka|saptamsa|yoni|nadi"
)
# Devanagari has no \b between a letter and its vowel sign: a stem must start a word, any ending may follow
_DEVANAGARI = (
    "विवाह|वैवाहिक|दांपत्य|दाम्पत्य|शादी|सगाई|साखरपुड|कलत्र|दारकारक|उपपद|सप्तमांश|सप्तांश|योनी|योनि|नाडी|नाड़ी|"
    "पती|पति|पत्नी|नवरा|नवऱ्य|बायको|बीवी|जोडीदार|जीवनसाथी|पार्टनर|भागीदार|साझेदार|सासर|सासू|ससुराल|"
    "घटस्फोट|तलाक|फारकत|नातेसंबंध|नाते|नातं|रिश्त|प्रेम|प्रणय|अफेअर|अफेयर|"
    "अपत्य|संतती|संतति|संतान|मुलगा|मुलगी|मुलग्|मुले|मुलां|मुलाच|मुलीं|मुलींच|बाळ|बालक|बच्च|बेटा|बेटी|बेटे|पुत्र|"
    "गर्भ|गरोदर|प्रसूत|प्रसव|शिशु|दत्तक|वंध्य|बांझ|"
    "आरोग्य|स्वास्थ्य|सेहत|तब्येत|तबीयत|आजार|आजारी|रोग|बीमार|व्याधी|व्याधि|डॉक्टर|डाक्टर|रुग्ण|अस्पताल|इस्पितळ|"
    "हॉस्पिटल|शस्त्रक्रिया|शल्य|ऑपरेशन|आपरेशन|मधुमेह|नैराश्य|डिप्रेशन|अवसाद|दुखापत|दुखणे|जखम|चोट|अपघात|दुर्घटना|"
    "झोप|नींद|आहार|व्यायाम|श्वास|सांस|साँस|प्राणायाम|विश्रांती|मानसिक|मनाची शांत|मन की शांति|चंचलता|दारपद|"
    "औषध|दवाई|दवाइ|इलाज|चिकित्सा|वैद्यकीय|तणाव|तनाव|थकवा|थकान|शरीर|शारीरिक|आयुर्मान|दीर्घायु|मृत्यू|मृत्यु|निधन|मौत"
)
# लग्न is the ascendant in the chart pages; these forms are the wedding
_WEDDING = (
    r"लग्न(ाच[ाीे]|ाच्य|ानंतर|ापूर्वी|ाआधी|ाळू|ाबाहेर| ?(होई|होण|झाल|ठर|कर|करण|जुळ|मोड|टिक|सोहळ|समारंभ|योग))|"
    r"लग्न के (बाद|पहले)"
)
SCREEN = re.compile(
    rf"\b({_ENGLISH})\b|(?<![\u0900-\u097f])({_DEVANAGARI}|{_WEDDING})", re.IGNORECASE
)  # fmt: skip
# strings of a block that are never printed
UNPRINTED = frozenset({"type", "tone", "id", "rule_ids", "factor_id", "polarity", "status", "system"})


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, inner in value.items():
            if key not in UNPRINTED:
                yield from _strings(inner)
    elif isinstance(value, list | tuple):
        for inner in value:
            yield from _strings(inner)


def private(value) -> bool:
    return any(SCREEN.search(text) for text in _strings(value))


def _block(block: dict) -> dict | None:
    """The block without what the screen catches; None when nothing of it may go."""
    if block.get("id") in ("private", "typed"):
        return None
    kind = block.get("type")
    if kind == "table":
        if private([block.get("caption"), block.get("head")]):
            return None
        rows = [r for r in block["rows"] if not private(r)]
        # `marked` holds row numbers, which move when a row goes
        marked = block.get("marked", []) if len(rows) == len(block["rows"]) else []
        return block | {"rows": rows, "marked": marked} if rows else None
    if kind in ("kv", "bars", "legend", "grid"):
        key = "items" if kind in ("legend", "grid") else "rows"
        if private(block.get("title")):
            return None
        kept = [item for item in block[key] if not private(item)]
        return block | {key: kept} if kept else None
    if kind == "collapse":
        inner = _blocks(block["blocks"])
        return block | {"blocks": inner} if inner and not private(block.get("summary")) else None
    return None if private(block) else block


def _blocks(blocks: list[dict]) -> list[dict]:
    return [kept for b in blocks if (kept := _block(b)) is not None]


def _without_empty_headings(blocks: list[dict]) -> list[dict]:
    out: list[dict] = []
    for block in reversed(blocks):
        if block.get("type") == "heading":
            after = out[-1] if out else None
            if after is None or (after.get("type") == "heading" and after["level"] <= block["level"]):
                continue
        out.append(block)
    return out[::-1]


def _without_dead_references(blocks: list[dict], titles: set[str], lang: str) -> list[dict]:
    """A note that says "the same spans as <table above>" goes when that table did not."""
    pattern = re.compile(re.escape(phrases.say("common", "same_spans", lang, title="\0")).replace("\0", "(.+)"))
    out = []
    for block in blocks:
        if block.get("type") == "heading":
            titles.add(block["text"])
        elif block.get("type") == "note" and (found := pattern.fullmatch(block["text"])) and found[1] not in titles:
            continue
        out.append(block)
    return out


def _without_rows(blocks: list[dict], column: int, names: set[str]) -> list[dict]:
    out = []
    for block in blocks:
        if block.get("type") == "table":
            rows = [r for r in block["rows"] if r[column] not in names]
            if not rows:
                continue
            block = block | {"rows": rows, "marked": []}
        out.append(block)
    return out


def shareable(document: dict) -> dict:
    lang = document["lang"]
    events = c.own("detail_events", lang)
    titles: set[str] = set()
    sections = []
    for section in document["sections"]:
        if section["id"] not in SECTIONS or private(section["title"]):
            continue
        blocks = section["blocks"]
        if section["id"] == "glance":
            blocks = _without_rows(blocks, 0, {c.label("verdict", n, lang) for n in GLANCE_ROWS})
        elif section["id"] == "timeline":
            # the past events table and what was learnt from it come last
            end = next((n for n, b in enumerate(blocks)
                        if b.get("type") == "heading" and b.get("text") == events), len(blocks))  # fmt: skip
            blocks = _without_rows(blocks[:end], 2, {c.label("subject", n, lang) for n in TIMELINE_ROWS})
        blocks = _without_empty_headings(_without_dead_references(_blocks(blocks), titles, lang))
        if blocks:
            sections.append(section | {"blocks": blocks, "intro": [x for x in section["intro"] if not private(x)]})
    return document | {"sections": sections}
