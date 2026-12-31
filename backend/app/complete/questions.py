"""C3.5: the person's own questions, answered in the report's language: the direct answer first, then the chart
reasons with their verses, the dated spans and what to do.

`answer(ctx, text)` -> {question, topic, private, direct, reasons: [{text, source, polarity, rule_ids}],
windows: [{start, end, md, ad, pd, mark, text}], actions: [str], factors: [{condition_id, rule_ids}], limit_note}.
`private` blocks are left out of the copy made for sharing (GET .../pdf?share=true) and never reach the glance
table or the timeline.
"""

import re

from backend.app.complete import phrases
from backend.app.detailed.builder import settle_of
from backend.app.detailed.suit import reader
from backend.audience import Filter, aside
from backend.narrator import sensitive
from backend.narrator.questions import classify
from engine.complete import ChapterContext, CompleteInputs, compute_complete
from engine.complete.questions import OTHER, TOPICS, facts

LANGS = ("mr", "hi", "en")
# The one list of words about a relationship outside the marriage; the validators use it too. Found anywhere in a
# word, so Marathi case endings do not hide them.
PRIVATE_WORDS = re.compile(
    r"(?<!love )\baffair\b|\b(two|three|second|another|secret|\d+)\s+affairs?\b|\baffairs? (outside|with)\b|"
    r"\baffairs? (in (my |the |this )?marriage|after (my |the )?(marriage|wedding))\b|"
    r"\b(have|has|having|had) (an |any |many |some |multiple )?affairs?\b|"
    r"\b(extra[- ]?marital\w*|adulter\w*|unfaithful\w*|infidelity|illicit|paramour|mistress\w*)\b|"
    r"\b(seeing|dating|sleeping with) (someone|somebody|anyone|anybody) else\b|"
    r"\boutside (the |my |his |her )?marriage\b|\b(another|other) (wo)?man\b(?!['’]s)|"
    r"विवाहबाह्य|विवाहेतर|व्यभिचार|परस्त्री|परपुरुष|अनैतिक संबंध|नाजायज|लफड|बाहेरख्याली|"
    r"(लग्ना|लग्न |विवाहा|विवाह )बाहेर\S*\s+(\S+\s+){0,2}?(संबंध|नात|प्रेम|प्रकरण)|"
    r"(शादी|विवाह) (से|के) बाहर\S*\s+(\S+\s+){0,2}?(संबंध|रिश्त|प्यार|प्रेम|चक्कर)|"
    r"(?<!घराच्या )(?<![\u0900-\u097f])बाहेर(चे)? संबंध|(?<!घर के )(?<!घर से )(?<![\u0900-\u097f])बाहर(ी)? संबंध|"
    r"बाहेर\S*\s+(\S+\s+){0,2}प्रेम\s?(संबंध|प्रकरण)|प्रेम\s?(संबंध|प्रकरण)\S*\s+बाहेर|"
    r"बाहर\S*\s+(\S+\s+){0,2}प्रेम\s?(संबंध|प्रसंग)|(दोन|दो)\s+(अफेअर|अफेयर|प्रेम\s?प्रकरण|प्रेम\s?प्रसंग)|"
    r"दुसऱ्या (स्त्री|पुरुष)|दुसरी स्त्री|दूसरी औरत|पराई स्त्री|पराये मर्द|अफेअर|अफेयर",
    re.I,
)
# words with an innocent meaning too: they count only where the same text names a husband or wife (a person may ask
# about marrying a girlfriend; चक्कर is also giddiness) ...
_WITH_SPOUSE = re.compile(
    r"\b(girlfriend|boyfriend|love affairs?|seeing (someone|somebody|anyone|anybody))\b|प्रेमप्रकरण|प्रेम प्रकरण|"
    r"चक्कर|दुसरीकडे( कुठे)?\s+संबंध|दुसऱ्या कोणा\S*\s+संबंध|किसी और (से|के साथ)|"
    r"\b(someone|somebody) else in (his|her|my|their) (\S+ )?life\b|कोई (और|दूसर[ाी]) (है|आ|औरत|लड़की|आदमी|तो नहीं)|"
    r"(दुसरी|दुसरा|दुसरं|आणखी) कोणी\S* (आहे|आली|आला|आलं|येईल|तर नाही)",
    re.I,
)
# ... or speaks of the marriage itself (a business partner may cheat too)
_WITH_MARRIAGE = re.compile(
    r"\bcheat\w*|\bsecond love\b|\blove with (someone|somebody|anyone|anybody) else\b|धोखा|फसवणूक|फसवत|"
    r"दुसरे प्रेम|दूसरा प्यार|किसी और से (प्यार|प्रेम)|दुसऱ्या कोणा\S*\s+प्रेम",
    re.I,
)
_SPOUSE = re.compile(r"\b(wife|husband|spouse)\b|पत्नी|पती|पतीच|नवरा|नवऱ्य|बायको|पति|बीवी", re.I)
_MARRIED = re.compile(r"\b(marriage|married)\b|विवाह|लग्न|शादी", re.I)
BUSINESS = re.compile(r"\b(business|startup|partnership|shop)\b|व्यवसाय|भागीदार|दुकान|साझेदार|कारोबार|धंद")
LAW = re.compile(r"\b(visa|immigration|green card|citizenship|court|lawsuit|legal|(?<!in-)(?<!in )law|government rules?"
                 r"|tax)\b"
                 r"|व्हिसा|वीज़ा|वीजा|कायद|कानून|न्यायालय|कोर्ट|अदालत|नागरिकत्व|नागरिकता|सरकारी नियम", re.I)  # fmt: skip
CHANCE = re.compile(r"\b(lottery|jackpot|betting)\b|लॉटरी|मटका", re.I)


def outside_marriage(text: str) -> bool:
    """Whether words are about a relationship outside the marriage (also the test the validators use)."""
    if PRIVATE_WORDS.search(text):
        return True
    spouse = _SPOUSE.search(text)
    return bool((spouse and _WITH_SPOUSE.search(text)) or ((spouse or _MARRIED.search(text)) and
                                                           _WITH_MARRIAGE.search(text)))


def topic_of(text: str, lang: str) -> str | None:
    """The topic of a question that a chart may answer: `answer` has set the others aside (narrator/sensitive.py)."""
    if outside_marriage(text):
        return "outside_marriage"
    found = None
    for code in dict.fromkeys([lang, *LANGS]):  # people write in another language than the report's
        found = classify(text, code)
        if found:
            break
    if found not in ("trading", "marriage", "children", "health") and BUSINESS.search(text.lower()):
        return "business"
    if found == "timing" or found not in (*TOPICS, *OTHER, "health"):
        # a visa or court question is still about going or staying
        return "travel" if re.search(r"visa|immigration|citizenship|व्हिसा|वीज", text, re.I) else None
    return found


def _context(ctx) -> tuple[ChapterContext, dict]:
    """The computed chapters and a context that applies the same past-event factors (C4.2)."""
    inputs = ctx.settings.get("complete") or CompleteInputs()
    gender = ctx.settings.get("gender")
    if "complete" not in ctx.cache:
        ctx.cache["complete"] = compute_complete(ctx.chart, ctx.as_of, inputs, gender, reader(ctx).activity,
                                                 settle_of(ctx))  # fmt: skip
    if "complete_cx" not in ctx.cache:
        cx = ChapterContext(ctx.chart, ctx.as_of, inputs, gender, activity=reader(ctx).activity, settle=settle_of(ctx))
        cx.factors = tuple(ctx.cache["complete"]["validation"]["applied"])
        ctx.cache["complete_cx"] = cx
    return ctx.cache["complete_cx"], ctx.cache["complete"]


def _direct(found: dict, lang: str) -> str:
    topic = found["topic"]
    if topic in ("health", "outside_marriage"):
        return phrases.say("questions", f"direct_{topic}", lang)
    if topic == "general" or not found["verdicts"]:
        key = "direct_general" if topic == "general" else "direct_no_time"
        out = phrases.say("questions", key, lang)
    else:
        name, level = next(iter(found["verdicts"].items()))
        subject = phrases.label("verdict", name, lang)
        out = phrases.say("questions", f"direct_level_{level}", lang,
                          subject=subject.lower() if lang == "en" else subject)  # fmt: skip
    # the topic's own span first: a "return home" span is not the answer to going abroad
    main = TOPICS[topic][2][0] if topic in TOPICS else None
    dated = [w for w in found["windows"] if w.get("md")]
    nearest = next((w for w in dated if w.get("purpose") == main), dated[0] if dated else None)
    if nearest:
        out += " " + phrases.say("questions", "direct_window", lang,
                                 start=phrases.date_text(nearest["start"], lang),
                                 end=phrases.date_text(nearest["end"], lang),
                                 period=phrases.period_text(nearest, lang))  # fmt: skip
    return out


def _not_read(ctx, text: str, found: dict, matter: str) -> dict:
    """The kind answer to a question about a matter that is not read at the person's age, with one thing to do."""
    lang, fit = ctx.lang, ctx.cache.setdefault("aside", Filter(reader(ctx), ctx.lang))
    asked = ctx.cache.setdefault("asides", [])
    if text not in asked:
        asked.append(text)
    said = [phrases.action(a, lang) for a in found["actions"]] if found["topic"] == "trading" else []
    return {"question": text, "topic": "later", "private": found["private"],
            "direct": aside(reader(ctx), matter, lang, asked.index(text)), "reasons": [], "windows": [],
            "actions": said or [fit.pool[(2 * asked.index(text) + k) % len(fit.pool)] for k in (0, 1)],
            "factors": [], "limit_note": None}  # fmt: skip


def answer(ctx, text: str) -> dict:
    """`ctx`: the report context (chart, lang, as_of, settings {complete, gender}, cache)."""
    lang = ctx.lang
    if kind := sensitive.kind_of(text):  # a fixed answer: no topic, no reading of the chart, no dates
        return {"question": text, "topic": sensitive.WITHHELD, "private": False, "direct": sensitive.answer(kind, lang),
                "reasons": [], "windows": [], "actions": [], "factors": [], "limit_note": None}  # fmt: skip
    cx, computed = _context(ctx)
    found = facts(cx, computed, topic_of(text, lang))
    if matter := found.get("not_read"):
        return _not_read(ctx, text, found, matter)
    limits = [f"limit_{x}" for x in found["limits"]]
    if LAW.search(text):
        limits.append("limit_outside_law")
    if CHANCE.search(text):
        limits.append("limit_outside_chance")
    reasons = [r for x in found["reasons"] if (r := phrases.reason(x, lang, ctx.chart))]
    spans = [{k: w.get(k) for k in ("start", "end", "md", "ad", "pd", "mark")}
             | {"text": phrases.window_text(w, lang)} for w in found["windows"]]  # fmt: skip
    return {
        "question": text, "topic": found["topic"], "private": found["private"], "direct": _direct(found, lang),
        "reasons": reasons, "windows": spans, "actions": [phrases.action(a, lang) for a in found["actions"]],
        "factors": found["factors"],
        "limit_note": " ".join(phrases.say("questions", k, lang) for k in limits) or None,
    }  # fmt: skip
