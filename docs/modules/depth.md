# Chart-specific depth (change order 11): shared contract

## Rule data: `content/rules_classical/`
Files: `bhava_lords.yaml`, `nakshatra.yaml`, `jaimini.yaml`, `avastha.yaml`, `antardasha.yaml`, `pratyantar.yaml`.
Each is a list of records:

```yaml
- id: bl.01.07            # bl.<lord of>.<placed in> | ad.<md>.<ad>.<n> | pd.<md>.<ad> | nk.<1-27> | jm.<point>.<key> | av.<name>
  when: {lord_of: 1, in_house: 7}
  polarity: good          # good | mixed | care
  themes: [partnership]   # short english tags
  part: null              # beginning | middle | end, only where the text splits the period
  text: {mr: ..., hi: ..., en: ...}     # paraphrase, positive framing, care points stated with no fear and no cure claims
  action: {mr: ..., hi: ..., en: ...}
  source: {work: BPHS, chapter: ..., verses: ..., url: ..., status: read}   # status: read | unverified
```
`status: read` only when the passage was actually read in this work; otherwise `unverified` and `verses: null`.
Never invent a verse number. Do not copy a translation's wording (copyright): paraphrase.

## Condition vocabulary (`when`)
All keys must hold; a list value means any of. `when: {}` is the general result of that combination.
- bhava lords: `lord_of` 1-12, `in_house` 1-12
- antardasha / pratyantar: `md`, `ad`, `pd` (planet names as `engine.constants`), `ad_dignity` (own, exalted, debilitated, friend, enemy),
  `ad_house_from_lagna` [1-12], `ad_house_from_md` [1-12], `ad_combust` bool, `ad_with_benefic` bool, `ad_with_malefic` bool
  (association or aspect), `ad_rules_house` [1-12], `ad_with_lagna_lord` bool, `ad_is_yogakaraka` bool, `ad_with_yogakaraka` bool,
  `moon_waxing` bool, `transit_support` bool (Jupiter or Saturn favourable during the period), `ad_strength` (strong, moderate, mild)
- nakshatra: `nakshatra` 1-27 (also `deity` in the record)
- jaimini: `point` (atmakaraka_planet, karakamsha_sign, arudha_house, upapada_house, a7_house, a10_house, amatyakaraka, darakaraka), `value`
- avastha: `avastha` (bala, kumara, yuva, vriddha, mrita)

## Engine: `engine/depth/`
- `conditions.py`: `matches(rule_when, facts) -> bool`; `rules.py`: loads the yaml files.
- `strength.py`: `weigh(chart, planet, settings) -> {planet, verdict: strong|moderate|mild, score, factors: [{id, value, weight}]}` (S7, one
  shared function; weights in `config/depth.yaml`).
- `compute_depth(chart, as_of, settings) -> {houses, antardashas, pratyantars, nakshatra, jaimini, avasthas, timeline, past_periods}`.
  Every item carries `condition_ids` (e.g. `c.house.7.lord_in.10`) and `rule_ids` (may be empty when a rule file is absent).

## Output shape (engine as built)
`compute_depth(chart, as_of, settings=None, windows=())`; dates are `date`, signs 0-11, houses 1-12. About 15 ms a
chart (the first chart of a process takes up to 1 s: Jupiter and Saturn signs are then cached by decade).
- `provisional` (unknown birth time: houses from the Moon, lagna-based facts and bhava-lord rules left out).
- `strength`: {planet: {verdict, score, factors: [{id, value, weight}]}}.
- `houses` (12): {house, sign, sav, occupants, aspected_by, lord: {planet, house, sign, dignity, combust, avastha,
  strength}, verdict, score, factors, condition_ids, rule_ids}.
- `antardashas` (running and next Mahadasha, from birth on): {md, ad, start, end, status: past|current|future, houses,
  themes, parts: [{part, start, end}], matched: [{id, polarity, part}], verdict: favourable|mixed|care, score,
  strength, conflict: {good, care}|null, condition_ids, rule_ids}. `themes` come from the matched rules.
- `pratyantars` (next `pratyantar_months`): the same plus `pd`, without `parts`.
- `nakshatra`: {moon: {nakshatra, name, deity, pada, pada_navamsa_sign, time_sensitive, ...}} (`lagna`, `sun` only
  with `extra_nakshatra` and a sourced rule whose `when` has `point`).
- `jaimini`: {scheme, karakas: [{karaka, planet, degree, sign, house, time_sensitive, ...}], points: {karakamsha,
  arudha_lagna, upapada, a7, a10: {sign, house, ...}}, time_sensitive: [planets]}. For `*_sign` points a rule's
  `value` may be the sign 1-12 or its english name; for `*_house` points the house from the lagna. A Jaimini item's
  `rule_ids` holds only rules with `source.status: read`; the other matches are in `unverified_rule_ids`, shown only in
  the astrologer's consultation view (never in a customer report).
- `avasthas`: {planet, avastha, share, ...}.
- `timeline` (10 years from `as_of`): {year, start, end, dashas, jupiter/saturn: [{sign, start, end,
  house_from_lagna, house_from_moon, bav, enters_this_year}], saturn_phases: [{kind: sade_sati|ashtama|kantaka,
  phase, start, end}], contacts: [{planet, point, kind: conjunct|aspect|return, start, end}], windows (those passed
  in), key_theme: [{house, score, condition_ids}] (two strongest houses)}.
- `past_periods`: {id, md, ad, start, end, age, houses (asked significations), markers, ...}.
- `engine.depth.past.rank_candidates(chart, answers)` (answers: past-period items with `happened`):
  {flagged, answered, ranking: [{offset_minutes, birth_time, score, lagna, d9_lagna, d10_lagna, ...}],
  available: [D1|D9|D10|D12 agreed by the best candidates]}. It never changes the birth time.
- Rule text for an id: `engine.depth.rules.get(rule_id)`.
## Past periods over the API (S8)
`GET /api/v1/kundli/{id}/past-periods[?lang]` and `PUT` with `{"answers": {period id: true|false|null}}` (owner only;
`backend/app/past_periods.py`, app route `/kundli/:id/past`). Both return the questions, the answers and, where the
birth time is flagged, the best candidate times and agreed divisional charts. The stored birth time is never changed.

## Notes on the rule data (bhava lords, nakshatra, Jaimini, avastha)
- Mixed results (BPHS 24, closing verses 145-148): a lord's result is read with its strength; a planet ruling two houses
  gives results from both; directly contrary results cancel each other while different ones both happen; a lord of full,
  middling or negligible strength gives the whole, half or a quarter of the result. The engine therefore keeps both
  matched records and lets the S7 verdict weigh them.
- `value` in `jm.*`: houses 1-12 counted from the lagna; `karakamsha_sign` 1-12 with 1 = Aries; karakas by planet name
  (seven planets and Rahu, for the eight-karaka setting).
- `av.*` sentences and `jm.*` / `nk.*` sentences name no planet; print avastha text next to the planet's name.

## Report sections and sentence links

- `backend/narrator/depth_section.py` turns `compute_depth` into Part B blocks (web, app, PDF); old stored reports
  without them still open.
- `backend/narrator/trace.py` keeps, for every reading sentence, the condition and rule ids it rests on.
  `validator.unlinked` lists sentences without one; `tools/report_audit.py` fails on them.
- `tools/interchangeability.py` (threshold in `config/depth.yaml`) is run by `backend/tests/test_depth_report.py`.
- `tools/export_specific_samples.py` writes `docs/review/samples_specific/` with the ids per sentence.
