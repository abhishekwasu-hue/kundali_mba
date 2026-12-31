"""Mechanical grammar scan of report texts in Marathi, Hindi and English (backend/tests/test_grammar.py).

It finds what goes wrong when phrases are put together by a program: a phrase left in its dictionary form before a
postposition, a case suffix standing alone, ordinals of digits, doubled words, stray spaces and punctuation, and Latin
words in Marathi or Hindi. It is not a grammar checker: `problems()` must return nothing for a correct text."""

import re

L = "\u0900-\u0963\u0970-\u097f"  # Devanagari letters and signs, without danda and digits
START, END = rf"(?<![{L}])", rf"(?![{L}])"

HI_CASE = "का|के|की|को|में|से|पर|ने|तक|वाला|वाले|वाली"
# not nouns: pronouns, "right / left"
HI_PLURAL_OK = {"में", "हमें", "तुम्हें", "उन्हें", "इन्हें", "जिन्हें", "किन्हें", "दाएँ", "बाएँ", "दायें", "बायें",
                "इनमें", "उनमें", "जिनमें", "किनमें", "उसमें", "इसमें", "जिसमें", "कुएँ"}  # fmt: skip
# feminine nouns in -ना, which do not change
HI_NA_OK = ("योजना", "सूचना", "भावना", "घटना", "रचना", "साधना", "सेना", "तुलना", "कल्पना", "प्रार्थना", "चेतना", "उपासना",
            "आराधना", "कामना", "वेदना", "गणना", "आलोचना", "विवेचना", "सांत्वना", "प्रस्तावना", "अर्चना", "अवमानना", "सराहना",
            "संवेदना", "मालिकाना", "बिना", "जितना", "उतना", "कितना", "इतना", "अपना", "मीना")  # fmt: skip
# masculine nouns in -ा that must become -े, and plurals without their oblique ending
HI_DIRECT = (
    "पैसा|रिश्ता|नाता|रास्ता|बच्चा|खर्चा|भरोसा|फ़ायदा|फायदा|ढाँचा|दायरा|सपना|कर्ज़ा|घाटा|मौका|मौक़ा|झगड़ा|सौदा|मामला|हिस्सा|"
    "नतीजा|तरीका|तरीक़ा|इरादा|किनारा|कमरा|दरवाज़ा|सहारा|इलाका|इलाक़ा|नक्शा|नक़्शा|लोग"
)
HI_RULES = {
    "plural before a postposition": re.compile(rf"{START}([{L}]+(?:एँ|याँ|ुएँ|ें|ओँ))\s+(?:{HI_CASE}){END}"),
    "infinitive before a postposition": re.compile(rf"{START}([{L}]+ना)\s+(?:{HI_CASE}){END}"),
    "direct form before a postposition": re.compile(rf"{START}((?:{HI_DIRECT}))\s+(?:{HI_CASE}){END}"),
    "direct ordinal before a postposition": re.compile(rf"{START}([{L}]+वाँ (?:भाव|स्थान|घर))\s+(?:{HI_CASE}){END}"),
    # "X का सम्मान पर नियमित ध्यान", "तीखा स्वभाव के मामलों": the noun phrase of a report template
    "direct adjective before a postposition": re.compile(
        rf"{START}((?:का|बड़ा|छोटा|नया|अपना|अच्छा|लंबा|गहरा|तीखा|पुराना|गया) [{L}]+ "
        r"(?:पर (?:नियमित|विशेष) ध्यान|से जोड़ा गया|का विचार)"
        rf"|(?:बड़ा|छोटा|नया|अपना|अच्छा|लंबा|गहरा|तीखा|पुराना) [{L}]+ के (?:मामल|विषय))"
    ),
    "digit ordinal": re.compile(rf"([\d०-९]+\s?(?:ला|ले|ली|रा|रे|री|था|थे|थी|ठा|ठे|ठी|वाँ|वां|वें|वीं|वे)){END}"),
}
MR_SUFFIX = "चा|ची|चे|च्या|ला|ने|नी|शी|त|तील|तून|हून"
MR_RULES = {
    "detached case suffix": re.compile(rf"([{L}\d०-९]+ (?:{MR_SUFFIX})){END}"),
    "possessive without its noun": re.compile(rf"([{L}]+च्या (?:हा|हे|ही|आहे)){END}"),
    "detached postposition": re.compile(rf"([{L}]+[णन]े (?:साठी|बाबत|मुळे|मध्ये|पासून|पर्यंत|विषयी|बद्दल|कडे|पूर्वी)){END}"),
    "digit ordinal": re.compile(rf"([\d०-९]+\s?(?:ला|ले|ली|रा|रे|री|था|थे|थी|वा|वे|वी|व्या|ल्या|ऱ्या|थ्या)){END}"),
}
EN_RULES = {
    "preposition before a wrong form": re.compile(r"\b((?:on|about) (?:taking|starting|choosing) (?:a|an|where)\b)"),
    "a before a vowel": re.compile(r"\b(a (?!one\b|un[ia]|us[eua]|eu|u\b|upi\b)[aeiou]\w+)", re.I),
    "an before a consonant": re.compile(r"\b(an (?!h(?:our|on|eir)|[A-Z]{2})[bcdfghjklmnpqrstvwxyz]\w+)", re.I),
}
# words that may stand twice on purpose ("little by little", "each in his own")
TWICE_OK = {
    "mr": {"एक", "हळू", "रोज", "वेगळ्या", "वेगळे", "वेगवेगळ्या", "छोट्या", "छोटे", "लहान", "पुन्हा", "कधी", "वेळो", "नवे", "नव्या",
           "थोडे", "थोडी", "थोडा", "आपापल्या", "कोणकोणते", "जवळ", "मोठ्या", "आल्या", "शेजारी", "शिकत"},
    "hi": {"एक", "धीरे", "रोज़", "अलग", "छोटे", "छोटी", "बार", "कभी", "साथ", "नए", "नई", "थोड़ा", "थोड़ी", "थोड़े", "अपने",
           "अपनी", "समय", "जो", "कुछ", "पास", "जल्दी", "बड़े", "ले"},
    "en": {"had", "that"},
}  # fmt: skip
TWICE = {
    "mr": re.compile(rf"{START}([{L}]+) \1{END}"),
    "hi": re.compile(rf"{START}([{L}]+) \1{END}"),
    "en": re.compile(r"\b([A-Za-z]+) \1\b"),
}
PUNCTUATION = re.compile(r"  +|\s[,;।.!?](?!\d)|[,;:।][,;:।.]|(?<!\.)\.\.(?!\.)|\(\s|\s\)|\(\)|\{\w+\}")
LATIN = re.compile(r"[A-Za-z]{2,}")


def problems(text: str, lang: str, names: tuple[str, ...] = ()) -> list[str]:
    """[rule: words] for every fault in one text. `names`: Latin strings allowed in Marathi and Hindi."""
    found = []
    rules = {"hi": HI_RULES, "mr": MR_RULES, "en": EN_RULES}[lang]
    for rule, pattern in rules.items():
        for m in pattern.finditer(text):
            if lang == "hi" and rule.startswith("plural") and (m[1] in HI_PLURAL_OK or m[1].endswith("वें")):
                continue
            if lang == "hi" and rule.startswith("infinitive") and m[1].endswith(HI_NA_OK):
                continue
            found.append(f"{rule}: {m[0]}")
    found += [f"doubled word: {m[0]}" for m in TWICE[lang].finditer(text) if m[1].lower() not in TWICE_OK[lang]]
    found += [f"punctuation: {text[max(0, m.start() - 20) : m.end() + 10]!r}" for m in PUNCTUATION.finditer(text)]
    if lang != "en":
        for name in names:
            text = text.replace(name, "")
        found += [f"Latin word: {m[0]}" for m in LATIN.finditer(text)]
    elif re.search(f"[{L}]", re.sub(r'"[^"]*"', "", text)):  # a quoted mantra stays in Devanagari
        found.append("Devanagari in English")
    return found
