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

## Engine: `engine/career/`
`compute_career(chart, as_of) -> dict`: `livelihood` (three methods, agreement, fields, strength), `tenth_sign`,
`trade`, `karakamsha`, `arudha`, `damage`, `functional`, `varga_conflicts`, `yogas` (formed|partly|not, strength),
`domains` {domain: {supporting[], weakening[], partly[], verdict, top_supporting[3], top_weakening[3]}},
`comparison` (job, business, farming, trade ranked, with periods), `phases` (preparation, results; windows with
the Antardasha verdict of the same dates). Every item carries rule_ids and condition_ids.
Verdicts: strong | moderate_good | moderate | weak; never strong while a weight-3 weakening rule is met.
