# Karma-centred guidance (change order 15): shared contract

Spec: `docs/owner/PROMPT_15_KARMA_GUIDANCE.md`. Settings: `config/karma.yaml`.

## Engine: `engine/karma/` (computed, never narrated)
`capacity(chart, as_of, track=None) -> dict`; `track` is `TrackRecord`-shaped or None (`Karma.track_input()`).

| key | content |
|---|---|
| `personality_factors` | `[{point: lagna\|lagna_nakshatra\|moon_sign\|moon_nakshatra, condition_id, rule_ids}]` |
| `resilience` | `{level: high\|medium\|low, score, indicators: [{id, value, points, condition_ids}]}` |
| `track` | `{given, level: strong\|some\|none\|unknown, facts}`; the free-text note is never copied (`has_note`) |
| `experience` | antardashas of the next 10 years: `[{md, ad, start, end, years_of_practice\|None}]` |
| `naisargika` | `{lord, from_age, to_age}` at the completed age, `from_age <= age < to_age` |
| `maturity` | nine planets, youngest first: `[{planet, age, passed, weak}]` |
| `provisional` | True when the birth time is unknown |

Also `years_of_practice(years, as_of, start)`, `naisargika(age)`, `maturity(age, weak_planets)`.

`temper(verdict, capacity) -> {label: "consolidate"|None, offsets: [ids], conditions: [i18n keys]}`.

`personality(chart) -> {items: [{section, trait_id, factors: [{condition_id, rule_ids}], tendency, manage}],
missing_sources}`. Sections in order: lagna, nakshatra, moon, sun_ak, lagna_planets, special, d9, arudha, panchang
(no item until a cited source exists), synthesis.{strengths,work,decision,stress,relationship,learning,money},
manage, forward. `tendency` = fewer than two supporting factors. `FACTOR_IDS` lists every `manage` weakness id.

## Thresholds (all our own settings; the texts give none)
**Resilience** points, then the sum (range -6 to +8):
- lagna SAV: 30 or more +1, 25-29 0, below 25 -1
- lagna lord, Moon, Atmakaraka (the S7 verdict of `engine/depth/strength.py`): strong +1, moderate 0, mild -1
- 3rd and 6th house: SAV points + lord points, kept within -1 to +1
- recovery yogas (neecha bhanga, vipareeta raja): +1 each, at most 2

high: 4 or more (about a fifth of random charts); low: -2 or less; else medium. With no birth time only the Moon and
the Atmakaraka count and the level is never high.

**Track record** points: years in field 10+ 2, 3+ 1; past results good 2, mixed 1; systems 3+ 2, 1+ 1; past hard times
recovered stronger 2, recovered 1. strong: 5 or more and neither poor results nor still recovering; some: 2 or more;
none: given but less; unknown: not given. A record not given never counts. `years_in_field` falls back to the form's
`experience_years` when that is above 0.

**Tempering**: only a `care` verdict, and only when resilience is high or the track record strong. It adds the label
and conditions beside the verdict; verdict, score and classical cautions stay. In the report's antardasha, pratyantar
and career tables and in answer tables, a "care" reading is relabelled and the table carries the note
(`karma_cards.relabel`). The offset sentence names the track record only when one was given (`offset_key`).

**Weak planet** (maturity list): S7 verdict mild; with no birth time only combust or uncancelled debilitated.

## Sources
Naisargika Dasha years: Phaladeepika 22.27, order also Saravali 41.21 (docs/RESEARCH.md). Maturity ages: "traditional
practice, no BPHS verse" (`karmaMaturityNote`). Still missing (`personality()["missing_sources"]`): character results
for the lagna nakshatra, the navamsa signs and the birth panchang; nothing is concluded from them.

## Cards and library
`backend/karma/contract.py`: `FactorCard` and `card(rule_ids, lang, facts=None)`; `rule_ids` are rule ids and/or
condition ids, `facts` may give `what`, `why`, `source`, `compact`, `pointer`. Actions are the rule record's `action`
first, then the entry's (2 to 4 in all); an engine-only factor has no record, so its entry needs two actions. Raises
`MissingGuidance` when no entry covers the ids. Library: `content/karma/guidance/*.yaml`, schema
`backend/karma/library.py:Entry`.

## Where the cards appear
Existing report and answers: `backend/narrator/karma_cards.py` (one full card per guidance entry in a report,
`compact_document`; what a later card keeps: `backend/app/once.py`, KUNDLI_RULES 14; a short card never takes the place of the full one, and the chapter's "sides to manage" holds a
full card for every weakness). The app draws them with `app/lib/widgets/factor_card.dart` (report, answers,
documents). The note about hard times is never sent to the model. Detailed patrika:
`backend/app/detailed/cards.py`; the order stores the whole document and the reader gets `once(document)`. Personality chapter:
`backend/karma/chapter.py` (`content/rules_personality/`; each sentence names the chart's own planet, house matter or
quality, which keeps `tools/interchangeability.py` within its limit). Checks: `tools/check_karma.py` (coverage, full
sentences, universal wording), `tools/karma_regression.py` (305 births). A rule that reads both ways is headed "What
to watch", not "What is weak".
