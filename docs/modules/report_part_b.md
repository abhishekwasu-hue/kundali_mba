# Report Part B: computation layer (`engine/partb/`)

Settings: `config/report_b.yaml` (`load_settings()`, pass a copy to override). Sources: `docs/owner/RESEARCH_LOG.md`.
Codes are lower-case English ids; no user text here.

## Call

```python
from engine.partb import compute_part_b
b = compute_part_b(chart, as_of, settings=None)   # chart = engine.compute_chart(birth); as_of = report date
```

Each field also has its own function (`birth_panchang`, `dasha_table`, `divisional`, `mangal_dosha`, `kalsarpa`,
`rated_yogas`, `sensitivity`).

| Field | Content | Without a birth time |
|---|---|---|
| `panchang` (B1) | vaar, vaar_lord, vaar_basis (`sunrise` / `civil_no_sunrise`), sunrise, sunset, tithi 1..30, paksha, nakshatra 0..26, pada, yoga 1..27, karana, moon_sign 0..11, rashi_lord, nakshatra_lord, varna, vashya, yoni, gana, nadi, paya | only values that hold all day; vaar, sunrise, sunset, paya are None |
| `dashas` (B3) | `mahadashas` (all from birth to 120 years; flags current, next, started_before_birth, continues_beyond_table), `current` (Maha, Antar, Pratyantar on `as_of`), `current_antardashas`, `next_antardashas` (9 each; flag ended_before_birth). Dates are the periods' own dates, never cut | `available=False`, empty |
| `divisional` (B4) | `d9`, `d10`: lagna, lagna_lord(_house), planets[sign, dignity, house, d1_dignity, change], kendra_planets; D10 also tenth_lord(_house), d1_tenth_lord(_house). `vargottama` (may include `lagna`) | lagna and houses None; only planets whose sign holds all day |
| `mangal` (B5) | status `not_present` / `present` / `present_cancelled` / None, references[reference, house, afflicted, cancelled_by], sources per cancellation | Moon and Venus only; None if it changes in the day |
| `kalsarpa` (B5) | status `not_present` / `full` / `partial` / None, direction, outside, basis, `later_tradition=True` | None if it changes in the day |
| `yogas` (B6) | every rule of `engine/yogas/rules.yaml` and `partb/yogas_extra.yaml`: Yoga fields plus nature (`good`/`adverse`), strength (`strong`/`moderate`/`weak`, None unless present), score, factors, dashas | houses from the Moon; only yogas stable over the day, lowest strength; no houses, shadbala or dasha factors |
| `sensitivity` (B7) | changes (`lagna`, `d9_lagna`, `d10_lagna`, `moon_sign`, `moon_nakshatra`, `moon_pada`, `planet_houses`, `dasha_dates`, `vaar`), planet_houses_changed, dasha_shift_days, near_sunrise, near_sunset, lagna_near_sign_edge, confirm_birth_time, lower_confidence (report parts, see `AFFECTS`) | `applicable=False` |

## Presentation

`backend/narrator/partb_section.py` turns `compute_part_b` into `part1["partb"] = {"version", "blocks"}`; all words are
in `partb_phrases.yaml`. A block is {id, title, place, lines, groups, tables, link}; `place` is `top`, `charts`,
`strength`, `dasha` or `end`. The PDF (`report_templates/report.html`) and the app (`widgets/report_block.dart`) print
blocks generically; a stored report without `partb` prints as before. Yoga rows gain `strength` and `strength_label`.
The Vastu block needs the `vastu` flag (checked when written and again when shown). Checks: audit class `B`
(`tools/report_audit.py`) and `backend/tests/test_partb_report.py`.

## Rules

- `score` and `factors` are internal (rule A5).
- `chart.yogas` is unchanged; the extra yoga ids are added to the report's yoga rows here.
- One yoga id can occur several times (one per planet pair). D9/D10 planet dignity is by whole sign.
