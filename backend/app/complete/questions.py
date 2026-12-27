"""C3.5: the person's own questions, answered in the report's language: the direct answer first, then the chart
reasons with their verses, the dated spans and what to do.

`answer(ctx, text)` -> {question, topic, private, direct, reasons: [{text, source, polarity, rule_ids}],
windows: [{start, end, md, ad, pd, mark, text}], actions: [str], factors: [{condition_id, rule_ids}], limit_note}.
`private` blocks are dropped from shared and family views and never reach the glance table or the timeline.
"""

import re

from backend.app.complete import phrases
from backend.narrator.questions import classify
from backend.narrator.validator import contains
from engine.complete import ChapterContext, CompleteInputs, compute_complete
from engine.complete.questions import OTHER, TOPICS, facts

LANGS = ("mr", "hi", "en")
# found anywhere in the word, so Marathi case endings do not hide them
OUTSIDE_MARRIAGE = ("affair", "extramarital", "extra marital", "extra-marital", "outside marriage",
                    "outside the marriage", "outside the home", "another woman", "another man", "other woman",
                    "other man", "विवाहबाह्य", "विवाहेतर", "अनैतिक संबंध", "बाहेरचे संबंध", "बाहेर संबंध",
                    "बाहेरख्याली", "अफेअर", "अफेयर", "परस्त्री", "परपुरुष", "दुसऱ्या स्त्री", "दुसरी स्त्री",
                    "दुसऱ्या पुरुष", "बाहर संबंध", "बाहरी संबंध", "दूसरी औरत", "पराई स्त्री", "पराये मर्द")  # fmt: skip
BUSINESS = re.compile(r"\b(business|startup|partnership|shop)\b|व्यवसाय|भागीदार|दुकान|साझेदार|कारोबार|धंद")
LAW = re.compile(r"\b(visa|immigration|green card|citizenship|court|lawsuit|legal|law|government rules?|tax)\b"
                 r"|व्हिसा|वीज़ा|वीजा|कायद|कानून|न्यायालय|कोर्ट|अदालत|नागरिकत्व|नागरिकता|सरकारी नियम", re.I)  # fmt: skip
CHANCE = re.compile(r"\b(lottery|jackpot|betting)\b|लॉटरी|मटका", re.I)


def outside_marriage(text: str) -> bool:
    """Whether words are about a relationship outside the marriage (also the test the validators use)."""
    low = text.lower()
    return any(contains(low, w) if w.isascii() else w in low for w in OUTSIDE_MARRIAGE)


def topic_of(text: str, lang: str) -> str | None:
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
        ctx.cache["complete"] = compute_complete(ctx.chart, ctx.as_of, inputs, gender)
    if "complete_cx" not in ctx.cache:
        cx = ChapterContext(ctx.chart, ctx.as_of, inputs, gender)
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


def answer(ctx, text: str) -> dict:
    """`ctx`: the report context (chart, lang, as_of, settings {complete, gender}, cache)."""
    lang = ctx.lang
    cx, computed = _context(ctx)
    found = facts(cx, computed, topic_of(text, lang))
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
