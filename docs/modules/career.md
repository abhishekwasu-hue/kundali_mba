# Career and trade engine (change order 13): contract

Task text: docs/owner/PROMPT_13_CAREER_TRADE_ENGINE.md.

## Rule records: `content/rules_career/<source>.yaml`
```yaml
- id: cr.bphs.21.04          # cr.<source>.<chapter>.<n>
  text: {mr: "...", hi: "...", en: "..."}   # own-words paraphrase, one idea, no fear or guarantee words
  source: {work: BPHS, chapter: "21", verses: "4", url: "...", status: read}   # read | unverified
  when: {...}                # machine condition, vocabulary below
  domain: job                # job | profession_field | trade | wealth_gain | wealth_retention | partnership | timing
  polarity: supporting       # supporting | weakening
  weight: 2                  # 1 low, 2 medium, 3 high
  cancels: []                # ids this rule cancels, only where the same text says so
  fields: []                 # profession field codes, where the text lists them
```
Only verses actually read may be `read`; nothing from memory. Unverified records never reach customers.
Definitions (`content/rules_career/definitions.yaml`): houses (trade 7, service 6, profession 10, gains 11,
retention 2), karakas, field codes with mr/hi/en names, each with its source.

`when` keys (all must hold; a list means any of): `house` + `lord_in` (house), `lord_dignity`, `lord_avastha`,
`lord_combust`, `lord_with` (benefic|malefic), `lord_aspects_own`, `occupant` (planet|benefic|malefic),
`aspected_by`, `sav_below`, `sav_at_least`, `planet` + `in_house` / `in_sign` / `dignity` / `dignity_d9` /
`combust` / `avastha`, `functional` (yogakaraka|benefic|malefic|maraka), `point` (al|a2|a7|a10|a11|karakamsha_d9|
karakamsha_d1) + `from_house` + `has` (benefic|malefic|planet), `tenth_sign`, `livelihood_planet`, `md`, `ad`.
The engine agent may add keys and documents them here.

## Condition semantics (as built, `engine/career/rules.py`)
- `house` with `lord_in`, `lord_dignity` (`own` includes moolatrikona; `friend`/`enemy` are natural relations),
  `lord_avastha`, `lord_combust`, `lord_with` (joined or aspecting), `lord_aspects_own` (in the house or aspecting
  it), `occupant`, `aspected_by`, `sav_below`, `sav_at_least`. A list of houses: one house must meet the conditions.
- `planet` (list = any) with `in_house`, `in_sign` (1-12 or english name), `dignity`, `dignity_d9`, `combust`,
  `avastha`. `functional` judges `planet`, else the lord of `house`.
- `occupant`, `aspected_by`, `lord_with`, `has` take `benefic`, `malefic`, `planet` (any) or a planet name.
- `point` (one) with `from_house` (list = any) and `has` or `aspected_by`; added: `in_house` with optional
  `point_from` (where the point falls, counted from `point_from` or the lagna), e.g.
  `{point: a7, point_from: al, in_house: [6, 8, 12]}`. `karakamsha_d9` is read in the Navamsa, `karakamsha_d1` in
  the Rasi.
- `livelihood_planet`: the planet is one of those the three methods give. `md`/`ad` make a record a period record:
  it is judged on each antardasha, not natally.
- Status: all conditions hold = met; some hold and the others are known and fail = partly; a condition that needs a
  birth time when there is none, or an unknown key, means never met and never partly. A one-condition record is met
  or not. Only `source.status: read` records count; other matches are listed in `unverified_rule_ids`.

## Engine: `engine/career/`
`compute_career(chart, as_of, experience_years=None, rules_root=None) -> dict` (dates are `date`, signs 0-11):
- `as_of`, `provisional`.
- `livelihood` {methods: [{from, tenth_sign, tenth_lord, navamsa_sign, planet, occupants_of_tenth}], planet, planets,
  agreement, of, strength (a `planets` entry), fields, rule_ids}; `tenth_sign` {sign, from, lord, fields}.
- `trade` {house: {sign, lord, occupants, aspected_by, sav} | null, karakas}; `karakamsha` {atmakaraka, sign, tenth,
  report_uses, d9/d1: {occupants, aspects: {benefic, malefic}}}; `arudha` {padas: {al, a2, a7, a10, a11},
  seventh_from_al, eleventh_from_al, a7_from_al, a7_adverse} | null.
- `damage` [{house, cause, lord, weight}]; `functional` {planet: {role, maraka, lords}}; `planets` {planet: {sign,
  house, dignity, dignity_d9, combust, avastha, avastha_share, war, strength, score, shadbala_ratio, ishta, kashta}};
  `varga_conflicts` [{planet, kind}]; `yogas` [{id, status: formed|partly|not, strength, cancelled, nature, planets,
  houses, source, verified}].
- `domains` {job, profession_field, trade, wealth_gain, wealth_retention, partnership: {verdict, score, base, capped,
  supporting, weakening, partly, cancelled, top_supporting, top_weakening, contrarian: {weakening, partly,
  must_mention}}}. A hit: {rule_id (null for a bhava-damage finding), weight, polarity, condition_ids,
  unmet_condition_ids}.
- `comparison.ranked` [{option: job|business|farming|trade, rank, score, natal_score, period_score, verdict,
  text_basis, good_periods, supporting, weakening}].
- `dasha` (antardashas to `dasha_horizon_years`): {md, ad, start, end, status, verdict: favourable|mixed|care, score,
  themes, supporting, weakening, partly, trade_rule_ids, good_first_adverse_later, varga_conflict}.
- `windows` [{house, start, end, method: double_transit_modern_kn_rao, antardashas: [{md, ad, verdict, start, end}],
  inside_adverse}]; `phases` {preparation: {start, end, periods, learning_periods}, results: {start, periods,
  windows}, shortened}.
- `advice` {retention: bool, scale: [{md, ad, start, end, stance: expand|hold}]}; `unverified_rule_ids`.
Verdicts: strong | moderate_good | moderate | weak; never strong while a weight-3 weakening rule is met.
`validate.problems(result) -> list[str]` checks this and the rest of C5. Market-trading questions are answered from
`MARKET_TRADING_DOMAINS`. `calculator.project(capital, monthly_return, reinvest_share, monthly_topup=0, months=60,
start=None, scenarios=None)` is the C4.3 projection (fractions, user's numbers only). Settings: `config/career.yaml`.

## `when` keys and values added by the text data (BJ, Saravali, Phaladeepika, JP, UK, Hora Sara)
Planet and sign values are the lower-case names of `engine/constants.py`. A list means any of.
- `from`: `lagna` (default) | `moon` | `stronger_of_lagna_moon`; base of `house` / `in_house` / `benefics_only_in`.
- `with_planet`: in one sign with `planet`. `linked_planet`: occupies, aspects or owns `house`.
- `not_aspected_by`: that planet does not aspect the house.
- `strength` (`planet`), `lord_strength` (lord of `house`), `livelihood_strength` (any livelihood planet),
  `occupant_strength` (an occupant of `house`): `strong` | `weak`, by the shared strength function.
- `occupant_lord_of`: an occupant of `house` also owns one of these houses.
- `lord_aspected_by_lord_of`: lord of `house` is aspected by the lord of this house.
- `lords_linked: [a, b]`: the two lords conjoin, exchange signs, aspect each other, or each holds its own house.
- `no_benefic_link`: lord of `house` has no benefic conjunction or aspect.
- `benefics_only_in`: every natural benefic is in one of these houses.
- `yoga`: a yoga code the engine reports as formed (`kemadruma`).
- `md_lord_of` with `md_lord_strength`: the mahadasha lord owns that house and is strong or weak.
- `ad_from_md`: houses counted from the mahadasha lord in which the antardasha lord sits.

Field codes used by these files (need mr/hi/en names in `definitions.yaml`): agriculture, arts, astrology_maths,
cattle_dairy, defence_police, finance_lending, fire_engineering, food, government_service, labour_heavy,
law_advisory, luxury_goods, medicine, metals, mining, music_performing, teaching_religion, timber_craft, trade,
water_products, women_related, wool_textiles, writing_accounts.
