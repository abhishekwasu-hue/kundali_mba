# Writing brief for the interpretation library

These sentences ARE the report when no AI key is configured. They are read by ordinary people about their own lives.

## Format (one YAML file per finding type, under `content/interpretations/<lang>/`)

```yaml
sun_house_1:
  basis: "BPHS: the Sun in the first house gives vitality, self-respect and a wish to lead."
  verified: false   # true only after a person has checked it against the text; no chapter or verse number until then
  strong:
    - "You can walk into a new situation and take the lead with ease."
    - "..."          # 3 to 5 sentences in every band
    - "..."
  medium: [ ... ]
  weak: [ ... ]
```

Keys: `python tools/lint_content.py --keys <file>`. Check your work: `python tools/lint_content.py <lang> <file>...`
and fix until it says `0 problem(s)`.

## What the bands mean

- `strong`: the factor works easily for this person: what comes naturally and how to use it well.
- `medium`: it works with attention: what helps it along.
- `weak`: it asks for effort: the same benefit, reached through one clear practice. Never gloomy.
- In `transit`, the band is the Ashtakavarga support of the passing planet (high / medium / low), and the sentences
  speak of "these months" or "this period", not of the person's nature.

## Every sentence

- Exactly one sentence, 6 to 30 words, ending with `.` (Hindi: `।`).
- Benefit or result first, in plain words, then what to do. Positive, action-based, about possibility, never certainty.
- Speaks to the reader: "you" / "तुम्ही" / "आप".
- NO astrological words: no planet, sign, house, yoga or dasha names, no numbers, no dates, no brackets. The program
  names the reasons itself, on the section's "आधार:" line. (Words that are also sign names, e.g. कन्या, सिंह, मीन, धनु, are refused.)
- Never predict death, illness, accidents, divorce, or a medical, legal or money outcome. No fear words, no
  guarantees, no gemstones, pujas or rituals in library sentences (the only place for practices is the Positive
  practices block, `docs/KUNDLI_RULES.md` section 3). See `docs/KUNDLI_RULES.md`.
- One subject per sentence: the sentence is printed only in the section of its topic tag. After writing, run
  `python tools/tag_library.py` and read the tags of what you added.
- No sleep, exercise, phone-break or meditation tip unless the entry's factor speaks of body, mind or routine
  (houses 1 and 6, their lords, the health topic, the exercise and meditation habits). Such a sentence elsewhere is
  marked `removed` and never printed (`content/interpretations/CHANGELOG.md`).
- Unique across the whole language: no sentence appears twice, and do not produce them by swapping one word in a
  fixed frame. Vary openings and structure; each entry must say something specific to its own combination.

## `basis` (in English in every language)

One line naming the classical source (BPHS, Phaladeepika, Saravali chapter where you are sure of it, otherwise the
work only) and the principle in your own words. Original writing only: never copy or closely paraphrase a modern
translation or commentary.

## Marathi and Hindi

Write from the English entry of the same key: keep its meaning and band, but write as a native writer would, not word
for word. Follow `docs/language/MARATHI_STYLE.md` / `HINDI_STYLE.md` and use glossary words
(`docs/language/glossary.json`). Marathi must not contain Hindi words or grammar, and the reverse.

## Special files

- `condition`: how a planet's own condition colours its matters (exalted ... debilitated, debilitation cancelled,
  close to the Sun, retrograde). Write about "this area" in general.
- `yoga`: the gift of each combination; `parivartana_dainya` and `kemadruma` ask for care, stated positively.
- `dasha`: `maha_*` = a long multi-year period, `antar_*` = a shorter one inside it. `rules_N` = the period's planet
  looks after matters of house N; `in_N` = it sits in house N. Say what this stretch of time is good for.
- `sav`: how much support the matters of house N have.
- `work`: how to apply the report to the person's daily work (`work_<activity>`), long or ordinary working hours,
  and their exercise / meditation habit.
- `topics`: practical steps for a question on that topic (career, money, trading, education, marriage, children,
  home, health, travel, spiritual, timing). For `trading` and `health`: no advice on what to buy or sell and no
  medical advice; point to discipline, records, limits and qualified professionals.
