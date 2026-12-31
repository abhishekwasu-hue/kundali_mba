"""Wording no report may carry, whoever wrote it: an outcome promised as certain, and advice to give up the income
or to put all the savings at risk. One list for the standard, detailed and complete reports."""

import re

_DEV = "\u0900-\u0963\u0966-\u097f"  # Devanagari without the dandas, which end a sentence
_SURE_MR = r"(नक्की|निश्चितच|निश्चितपणे|हमखास|खात्रीने|शंभर टक्के|१००\s*(%|टक्के))(च)?"
_SURE_HI = ("(अवश्य|\u091c\u093c?रूर|\u095bरूर|निश्चित रूप से|निश्चय ही|पक्का(?!\\s+कर)|यक़ीनन|यकीनन|शत-?प्रतिशत|"
            r"सौ प्रतिशत|१००\s*(%|प्रतिशत))")  # fmt: skip
_OUTCOME = r"(यश|सफलता|नोकरी|नौकरी|विवाह|लग्न|शादी|लाभ|फायदा|नफा|मुनाफ़ा|प्रगती|तरक्की|पदोन्नती|पदोन्नति|प्रमोशन)"
GUARANTEE = re.compile(
    r"\b(will (definitely|surely|certainly)|(definitely|certainly|surely) will)\b|"
    r"(?<!no )(?<!not )\bguarantee[sd]?\b|"
    r"\bassured\b|\b(success|job|marriage|promotion|profit) is (sure|certain|bound)\b|"
    r"\b(100 ?%|hundred per ?cent) (sure|certain|chance)\b|\b(is|are) (sure|certain|bound) to\b|"
    r"\byou will (be|become|get|grow) (very |extremely )?(rich|wealthy|a (multi-?)?(millionaire|billionaire|"
    r"crorepati))\b|"
    rf"{_SURE_MR}\s+([{_DEV}]+\s+){{0,3}}?[{_DEV}]+(ईल|एल|ेल|तील|शील|णार|ाल)(?![{_DEV}])|"
    rf"{_SURE_HI}\s+([{_DEV}]+\s+){{0,3}}?(होगा|होगी|होंगे|होंगी|[{_DEV}]*(ेगा|ेगी|एँगे|एंगे|ेंगे|ओगे|"
    rf"ओगी))(?![{_DEV}])|"
    rf"{_OUTCOME}\s+(निश्चित|नक्की|पक्की|पक्का|पक्के|अटळ|तय)\s+(आहे|है|हैं)(?![{_DEV}])|"
    rf"(श्रीमंत|कोट्यधीश|करोडपती|लखपती)\s+(व्हाल|होणार|होशील|बनाल|बनणार)(?![{_DEV}])|"
    rf"(अमीर|धनवान|मालामाल|करोड़पति|लखपति)\s+(हो|बन)(\s+जा)?(ए[\u0901\u0902]गे|ेंगे|ोगे|ओगे|गे)(?![{_DEV}])",
    re.I,
)
# the same sentence may say it as a warning; what stands close before the words decides
_NOT_EN = r"(not|n't|n’t|never|avoid|before|without|instead of|rather than|no need to)\b[^.;!?]{0,40}$"
_NOT_IN = re.compile(_NOT_EN, re.I)
_QUIT = re.compile(
    r"\b(quit|leave|leaving|quitting|resign from|resigning from|give up|giving up)\s+(from\s+)?(your|the|this)\s+"
    r"(\w+\s+)?(job|employment|salary|day job)\b|\bresign (now|today|at once|immediately)\b|"
    r"\bhand in your (notice|resignation)\b|"
    rf"(नोकरी|नौकरी)\s+(सोडा|सोडून\s+(द्या|टाका|ट्रेडिंग|व्यापार|शेअर|ऑप्शन)|छोड़\s*(दें|दो|दीजिए|दीजिये)|"
    rf"छोड़कर|छोड़ें)(?![{_DEV}])|"
    rf"(नोकरीचा|नौकरी से|नौकरी का)\s+(राजीनामा|इस्तीफ़ा|इस्तीफा)\s+(द्या|दें|दो|दे दें|दीजिए)(?![{_DEV}])",
    re.I,
)
_ALL_IN = re.compile(
    r"\b(all|entire|whole|full)\s+(of\s+)?(your\s+|the\s+)?(life\s+)?(savings|money|capital|wealth)\b|"
    r"\blife savings\b|"
    r"\b(borrow|take a loan|mortgage)\b[^.;]{0,30}\b(trade|trading|invest|options|shares|stocks|market)\b|"
    rf"(सर्व|सगळी|सगळे|सगळा|संपूर्ण|पूर्ण|सारी|सारा|पूरी|पूरा|सब)\s+([{_DEV}]+\s+)?(बचत|जमापुंजी|पुंजी|भांडवल|"
    rf"पैसे|पैसा|जमा-?\s?पूँजी|पूँजी|पूंजी)|"
    rf"(कर्ज|क़र्ज़|कर्ज़|लोन)\s+(घेऊन|काढून|लेकर)\s+([{_DEV}]+\s+){{0,3}}(गुंतव|ट्रेडिंग|शेअर|शेयर|निवेश|लगा)",
    re.I,
)
_PUT_IN = re.compile(
    r"\b(trade|trading|invest|put|use|risk|bet|stake|options|market|shares|stocks)\w*\b|"
    r"गुंतव|लावा|लावून|टाका|ट्रेड|ट्रेडिंग|शेअर|शेयर|ऑप्शन|लगा|निवेश|डाल|दाँव|बाज़ार|बाजार", re.I,
)
_NEG_AFTER = re.compile(rf"(?<![{_DEV}])(नका|नये|नको|नाही|टाळा|मत|न|नहीं|ना|बचें)(?![{_DEV}])")


def _warned(sentence: str, at: re.Match) -> bool:
    return bool(_NOT_IN.search(sentence[: at.start()]) or _NEG_AFTER.search(sentence[at.start():]))


def problems(text: str) -> list[str]:
    """Each promise or reckless advice in the text, any language (people mix them)."""
    out = [f"guarantee: {m.group()}" for m in [GUARANTEE.search(text)] if m]
    for sentence in re.split(r"(?<=[.।!?;])\s+", text):
        if (m := _QUIT.search(sentence)) and not _warned(sentence, m):
            out.append(f"advice to give up the job: {m.group()}")
        if (m := _ALL_IN.search(sentence)) and _PUT_IN.search(sentence) and not _warned(sentence, m):
            out.append(f"advice to risk all the savings: {m.group()}")
    return out
