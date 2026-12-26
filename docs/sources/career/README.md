# Sources for the career and trade engine (change order 13, C1)

## Brihat Parashara Hora Shastra (BPHS)
- Copy read: R. Santhanam's English translation, OCR (djvu) text of archive.org item `ParasharaHoraSastra`:
  https://archive.org/stream/ParasharaHoraSastra/BrihatParasharaHoraSastraVedicAstrologyEbook_djvu.txt
- Licence: the Sanskrit work is ancient; this English translation is a modern work under copyright, and an
  upload on archive.org is not a licence. So **no text of the translation is stored in this repository**.
  `content/rules_career/bphs.yaml` and `definitions.yaml` hold our own short paraphrases in mr, hi and en,
  with chapter and verse numbers as facts for reference.
- Verse numbers are as printed in that copy (OCR). Where a rule comes from several verses of one passage, the
  range is given.
- Chapters used: 11, 13, 21-24, 28-48, 52-60, 70, 72. Antardasha chapters: only the trade, business,
  profession, employer clauses and clauses that split a period into early and later parts. All 81 pairs in general
  form are in `content/rules_classical/antardasha.yaml`.
- Not taken: death, longevity, disease and remedy statements; Shayanadi avasthas (ch. 45.30 onward), which need
  the birth name and ghatis; Kala Chakra and rasi dashas.
- Not found in the parts read: a rule for a planet exalted in the rasi chart and debilitated in navamsa (C2.8),
  and service as a meaning of the 6th house.

## Condition keys added to the contract (`when`)
All keys in one mapping must hold; a list value means any of. Exceptions: the `lords_*` keys and `dhana_pattern` `with`
name a pair or set that is needed together. Planet keys beside `has` or `planet` speak of that same planet.
- Combining: `any: [when...]` (one must hold), `all: [when...]`, `not: when`, `also: when` (a second condition
  with its own `house`).
- With `house` (+ its lord): `lord_strength` (weak|strong), `lord_defeated_in_war`, `lord_aspected_by`,
  `lord_with` (also planet names), `lord_with_lord_of`, `lord_vaisheshikamsa`, `lord_aspects_house`,
  `lord_ishta_gt_kashta`, `lord_with_or_aspected_by` (amk, amk_dispositor), `eleventh_lord_from_second_lord`
  (houses counted from the 2nd lord), `occupant_not_lord_of`, `occupant_avastha`, `empty_or_benefic`,
  `from` (lagna|moon|ak|al: count the house from there), `definition: true` (no condition, reference only).
- Lord pairs: `lords_exchange`, `lords_joined` (+ `in_house`), `lords_mutual_aspect`, `lords_opposed`,
  `lords_aspect` (pairs), `lords_mutual_kendra` (house number or planet), `relation: kendra_trikona`
  (exchange, joining, placement or full aspect between a kendra lord and a trikona lord), `either_rules`,
  `marak_link` (joined with or aspected by the 2nd or 7th lord).
- With `planet`: `planet_rules`, `planet_with`, `with_debilitated`, `d9_house_occupant`, `aspected_by`,
  `aspects_house`, `in_kendra_from`, `linked` (joined or aspected by), `not_dignity`, `combust`, `vargottama`,
  `aspected_by_count`, `with_lord_of`, `house_from_sun`, `planet_avastha` (any planet in that state).
- With `point` (al, a7, ul, karakamsha_d9): `from_house`, `has` (planet|benefic|malefic), `linked` (occupied or
  aspected by), `aspected_by`, `no_aspect`, `occupant_dignity`, `with_nature`, `argala`, `from_point` (the pada
  `point` counted from `from_point`), `in_sign`.
- Charts and yogas: `argala_on`, `argala: unobstructed`, `argala_aspects_lagna`, `karaka` (ak|amk),
  `house_karaka`, `nabhasa`, `dhana_pattern` (both defined in definitions.yaml), `trimurti`, `lunar_yoga`
  (sunapha|anapha|duradhara|kemadruma), `solar_yoga` + `by`, `benefics_upachaya_from_moon` (">=2"),
  `benefics_in` / `malefics_in` (houses that hold them), `sav_pattern`, `ashtakavarga_planet`.
- Dasha (`md`, `ad` with the keys of docs/modules/depth.md): also `md_start`, `md_in_house`, `md_dignity`,
  `md_combust`, `md_with`, `md_rules_house`, `md_with_lord_of`, `md_aspected_by_trikona_lord`, `moon_waxing`,
  `ad_house_from_lagna`, `ad_with`, `ad_aspected_by`, `ad_with_lord_of`, `ad_in_sign`, and the existing
  `ad_dignity`, `ad_strength`. Transit: `transit`, `bav_high`, `bav_low`.
- Records may carry `part: start|middle|end` (which part of the period the result belongs to).
