"""Inflection of the phrases put into report sentences: the one place where a Hindi or Marathi phrase gets its case.

Phrases are stored as they stand alone ("मन और भावनाएँ", "चंद्र"). Before a Hindi postposition or a joined Marathi case
suffix they need their oblique form ("मन और भावनाओं का फल", "चंद्राचे बळ"). `fill()` replaces str.format() in every
phrase file: it looks at what the template has after a placeholder and inflects the value when needed. It also writes
ordinals of houses and quarters as words ("छठे भाव", "पहिल्या भावाचा").
"""

import re

_LETTER = "\u0900-\u0963\u0970-\u097f"  # Devanagari without the danda and the digits
_DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

# ---- Hindi

HI_POSTPOSITIONS = (
    "का", "के", "की", "को", "में", "से", "पर", "ने", "तक", "वाला", "वाले", "वाली", "जैसे", "सहित", "समेत",
)  # fmt: skip
_HI_BEFORE_CASE = re.compile(rf"\s*[»”\"']?\s*(?:{'|'.join(HI_POSTPOSITIONS)})(?![{_LETTER}])")
# masculine nouns and infinitives in -ा, and nominative plurals in -े, which the phrase files use as the head word
_HI_WORDS = {
    "पैसा": "पैसे", "रिश्ता": "रिश्ते", "नाता": "नाते", "रास्ता": "रास्ते", "बच्चा": "बच्चे", "खर्चा": "खर्चे",
    "भरोसा": "भरोसे", "फ़ायदा": "फ़ायदे", "फायदा": "फायदे", "ढाँचा": "ढाँचे", "दायरा": "दायरे", "सपना": "सपने",
    "रिश्ते": "रिश्तों", "नाते": "नातों", "रास्ते": "रास्तों", "बच्चे": "बच्चों", "खर्चे": "खर्चों", "सपने": "सपनों",
    "फ़ैसले": "फ़ैसलों", "फैसले": "फैसलों", "सौदे": "सौदों", "नतीजे": "नतीजों", "झगड़े": "झगड़ों", "लोग": "लोगों", "समझौते": "समझौतों",
    "दस्तावेज़": "दस्तावेज़ों", "सहारा": "सहारे", "दिखावा": "दिखावे", "अकेलापन": "अकेलेपन", "चिड़चिड़ापन": "चिड़चिड़ेपन",
    "सोना": "सोने", "मौका": "मौके", "घाटा": "घाटे", "कर्ज़ा": "कर्ज़े", "हिस्सा": "हिस्से", "मामला": "मामले", "मामले": "मामलों",
}  # fmt: skip
_HI_ADJECTIVES = {"बड़ा": "बड़े", "छोटा": "छोटे", "नया": "नए", "अपना": "अपने", "पूरा": "पूरे", "अच्छा": "अच्छे",
                  "लंबा": "लंबे", "गहरा": "गहरे", "का": "के", "वाला": "वाले", "जुड़ा": "जुड़े", "हुआ": "हुए",
                  "तीखा": "तीखे", "बिखरा": "बिखरे", "बढ़ता": "बढ़ते", "चुना": "चुने", "गया": "गए",
                  "पहला": "पहले", "दूसरा": "दूसरे", "तीसरा": "तीसरे", "चौथा": "चौथे", "छठा": "छठे",
                  "पाँचवाँ": "पाँचवें", "सातवाँ": "सातवें", "आठवाँ": "आठवें", "नौवाँ": "नौवें", "दसवाँ": "दसवें",
                  "ग्यारहवाँ": "ग्यारहवें", "बारहवाँ": "बारहवें"}  # fmt: skip
_HI_NOT_NOUNS = {"में", "हमें", "तुम्हें", "उन्हें", "इन्हें", "जिन्हें", "किन्हें", "दाएँ", "बाएँ"}
# -ना is an infinitive (करना: करने) unless the word is one of these feminine nouns
_HI_FEMININE_NA = ("सूचना", "योजना", "भावना", "घटना", "रचना", "साधना", "सेना", "तुलना", "कल्पना", "प्रार्थना", "चेतना",
                   "उपासना", "आराधना", "कामना", "वेदना", "गणना", "आलोचना", "विवेचना", "सांत्वना", "प्रस्तावना", "अर्चना",
                   "अवमानना", "सराहना", "संवेदना")  # fmt: skip
_HI_SEPARATOR = re.compile(r"(,\s*|;\s*|\s+(?:और|या|व|तथा|एवं)\s+)")


def _hi_word(word: str) -> str:
    if word in _HI_WORDS:
        return _HI_WORDS[word]
    if word in _HI_NOT_NOUNS:
        return word
    if word.endswith("ना") and len(word) > 2 and not word.endswith(_HI_FEMININE_NA):
        return word[:-1] + "े"
    if word.endswith("याँ"):
        return word[:-2] + "ों"
    if word.endswith("एँ"):
        return word[:-2] + "ओं"
    if word.endswith("ें") and len(word) > 3:
        return word[:-2] + "ों"
    return word


def _hi_part(part: str) -> str:
    found = part.split(" ")
    if "होने" not in found:  # "चंद्र का उदय होने पर": the noun is the subject there and stays direct
        found[:-1] = [_HI_ADJECTIVES.get(w, w) for w in found[:-1]]
    found[-1] = _hi_word(found[-1])
    return " ".join(found)


def oblique_hi(phrase: str) -> str:
    """The form of a Hindi phrase before a postposition; every member of a list gets it."""
    return "".join(x if i % 2 else _hi_part(x) for i, x in enumerate(_HI_SEPARATOR.split(phrase)))


# ---- Marathi

_MR_SUFFIX = (
    r"(?:चा|ची|चे|च्या|ला|ना|ने|नी|शी|त|तील|तून|हून|वर|वरून|वरील|कडे|कडून|पासून|पर्यंत|साठी|मुळे|मध्ये|बाबत|विषयी|"
    r"पेक्षा|सोबत|बरोबर|नुसार)"
)
_MR_BEFORE_CASE = re.compile(rf"\s?{_MR_SUFFIX}(?![{_LETTER}])")
# suffixes that may only be joined; the longer ones (साठी, बाबत ...) are joined too, but may follow a list as words
_MR_JOINED = re.compile(rf"\s(?=(?:चा|ची|चे|च्या|ला|ना|ने|नी|शी|त|हून)(?![{_LETTER}]))")
_MR_WORDS = {"चंद्र": "चंद्रा", "मंगळ": "मंगळा", "बुध": "बुधा", "शुक्र": "शुक्रा"}


def oblique_mr(phrase: str) -> str:
    """The stem of a Marathi name before a joined case suffix (चंद्र: चंद्राला). Other words are returned as they are:
    a template that puts a free phrase in a case says "या विषयासाठी" after it."""
    head, space, last = phrase.rpartition(" ")
    return head + space + _MR_WORDS.get(last, last)


# ---- ordinals

_ORDINAL_WORDS = {
    "mr": ("पहिल्या", "दुसऱ्या", "तिसऱ्या", "चौथ्या", "पाचव्या", "सहाव्या", "सातव्या", "आठव्या", "नवव्या", "दहाव्या", "अकराव्या",
           "बाराव्या"),
    "hi": ("पहले", "दूसरे", "तीसरे", "चौथे", "पाँचवें", "छठे", "सातवें", "आठवें", "नौवें", "दसवें", "ग्यारहवें", "बारहवें"),
}  # fmt: skip
_ORDINAL_SUFFIX = {"mr": "(?:व्या|ल्या|ऱ्या|थ्या)", "hi": "(?:वें|ले|रे|थे|ठे)"}
_NUMBER = r"(?<![\d०-९.:/-])[\d०-९]{1,2}"
_ORDINAL = {
    lang: re.compile(rf"((?:{_NUMBER}(?:, | आणि | किंवा | व | और | या ))*{_NUMBER})\s?{suffix}(?![{_LETTER}])")
    for lang, suffix in _ORDINAL_SUFFIX.items()
}


def ordinal(n: int, lang: str) -> str:
    """The oblique ordinal of a house, sign or quarter (1 to 12): पहिल्या / पहले."""
    return _ORDINAL_WORDS[lang][n - 1]


def ordinals(text: str, lang: str) -> str:
    """Digit ordinals ("६व्या भावात", "१वें भाव") written as words. Numbers above 12 stay as they are."""
    if lang not in _ORDINAL:
        return text

    def words(m: re.Match) -> str:
        numbers = [int(x.translate(_DEVANAGARI_DIGITS)) for x in re.findall(r"[\d०-९]+", m[1])]
        if not all(1 <= n <= 12 for n in numbers):
            return m[0]
        return re.sub(r"[\d०-९]+", lambda x: ordinal(int(x[0].translate(_DEVANAGARI_DIGITS)), lang), m[1])

    return _ORDINAL[lang].sub(words, text)


# ---- the one way to fill a template

_SLOT = re.compile(r"\{(\w+)\}")
_NAMES = {"name", "inviter", "partner"}  # people: a name is never inflected in Hindi (मीना की, not मीने की)


def fill(template: str, lang: str, /, **values) -> str:
    """str.format() with case: a value directly before a Hindi postposition or a Marathi case suffix is inflected.
    A placeholder without a value is a KeyError."""
    return _fill(template, lang, values, strict=True)


def fill_known(template: str, lang: str, /, **values) -> str:
    """fill() for the UI strings: a placeholder without a value stays as it is."""
    return _fill(template, lang, values, strict=False)


def _fill(template: str, lang: str, values: dict, strict: bool) -> str:
    out, at = [], 0
    for m in _SLOT.finditer(template):
        if m[1] not in values and not strict:
            continue
        value, rest = str(values[m[1]]), template[m.end() :]
        out.append(template[at : m.start()])
        at = m.end()
        if lang == "hi" and m[1] not in _NAMES and _HI_BEFORE_CASE.match(rest):
            value = oblique_hi(value)
        elif lang == "mr" and value and _MR_BEFORE_CASE.match(rest):
            value = oblique_mr(value)
            if _MR_JOINED.match(rest):  # "{planet} चे": the suffix joins the word
                at += 1
        out.append(value)
    return ordinals("".join([*out, template[at:]]), lang)
