# V. Vastu Shastra

Change order: `docs/owner/PROMPT_09_VASTU_MODULE.md` (it wins where this contract is silent). Sources: only those in its
section 1. Traditional guidance, never engineering, medical, legal or financial advice.

## Flags (`config/features.yaml`)

`vastu: true` (property, compass, plan, mandala, checks, Ayadi, muhurta, site guide, learn), `vastu_report: false` (paid PDF),
`vastu_experts: false` (also needs a consultation flag), `vastu_modern: false` (rules with `source_type: modern`),
`vastu_map: false` (map tiles; only if a licence allows).

## Rule library (`content/vastu/`, owner: source agent)

`rules/*.yaml`, each a list:

```yaml
- id: bs53.room.kitchen_se          # unique, stable
  category: room_placement          # site|slope|soil_test|shape|mandala|entrance|room_placement|water|trees|ayadi|muhurta|construction_order
  inputs: [rooms, north]            # plan facts needed; any missing -> "not checked"
  when: {fact: room_zone, room: kitchen, in: [SE]}
  result_band: favourable           # favourable|neutral|needs_attention
  else_band: null                   # band when the facts exist and `when` is false; null = say nothing
  text_id: vastu.rule.kitchen_se    # texts in content/vastu/text/{mr,hi,en}.yaml
  basis: {text: brihat_samhita, chapter: 53, verse: "118", page: null, quote: "...", verified: true, variants: []}
  source_type: classical            # classical|traditional|modern
  fear_rewrite: null                # required (a text id) when the source states a fear
```

`when` is a tree: `{all: [...]}`, `{any: [...]}`, `{not: {...}}` or a leaf:

| fact | extra keys | meaning |
|---|---|---|
| `room_zone` | `room`, `in` (8 zones or `center`), `zones: 8|16` | the room's centroid zone |
| `room_in_center` | `room` | the room overlaps the Brahmasthana |
| `room_on_marma` | `room` | the room covers a marma point |
| `entrance_pada` | `in: [N1..N8, E1..E8, S1..S8, W1..W8]` | the main door's outer square |
| `entrance_obstruction` | `in: [tree, road, pillar, well, corner, temple, mud, water_drain, ...]` | something opposite the door |
| `door_fault` | `in: [...]` | self-opening, lop-sided, too tall/low, ... |
| `water_zone` | `in` (zones) | well, borewell or open tank |
| `tree` | `species`, `side` (zones) | a tree of that kind on that side |
| `slope_down` | `in` (zones or `level`) | direction the ground falls |
| `site_test` | `name`, `equals` | pit_refill, pit_water, lamp, flower, soil_colour, soil_smell |
| `shape` | `in: [square, rectangle, irregular]` | outline shape |
| `corner` | `zone` (NE, SE, SW, NW), `state: cut|extended` | against the bounding rectangle |

Pada ids: side + 1..8 clockwise seen from above: N1 starts at the north-west corner, E1 at the north-east, S1 at the
south-east, W1 at the south-west. Zones: `N, NE, E, SE, S, SW, W, NW` are 45 degree sectors centred on the direction
(N = 337.5 to 22.5); 16 zones are 22.5 degree sectors (`NNE`, `ENE`, ...); the 32 compass sectors are 11.25 degrees.
The 32 outer padas are places on the outline, not angles.

`mandala.yaml`: for grids 81 and 64: square numbering (as the text gives it, with the verse), the 45 deities
`{id, names: {mr, hi, en}, cells: [[row, col]], body_part, outer: bool}` (row 0 = north side, col 0 = west side), the
Brahmasthana cells, marma points and diagonals in grid coordinates, each with its `basis`.

`ayadi.yaml`: per value (aya, vyaya, riksha, yoni, vara, tithi, amsha): formula, cycle, per-remainder
`{name: {mr, hi, en}, favourable: bool|null, basis}`, the aya > vyaya rule, the riksha/janma-nakshatra rule, units.

## Engine (`engine/vastu/`, owner: engine agent) — pure functions, no database

`geometry` (polygon area, centroid, bounding rectangle, missing/extended corners), `compass` (zones, circular mean of
readings, declination via a licensed World Magnetic Model), `mandala` (grid over the outline rotated by north;
room/door to squares), `ayadi` (seven values, checks, dimension search within ±10%), `rules` (load, validate, evaluate
→ `{rule_id, band, basis, checked, missing: []}`), `score` (counts by band, top 3 strengths, up to 5 to look at, the
suggestion ladder no-cost → low-cost → "consult an architect/engineer").

Plan facts (the input of `rules.evaluate`, also the stored plan JSON):

```json
{"units": "ft", "north_deg": 0, "outline": [[0,0],[30,0],[30,40],[0,40]],
 "rooms": [{"type": "kitchen", "polygon": [[...]]}], "entrance": {"point": [15, 0]},
 "obstructions": ["tree"], "door_faults": [], "water": [{"point": [28, 2]}],
 "trees": [{"species": "peepal", "point": [..]}], "slope_down": "NE", "site_tests": {"pit_refill": "surplus"}}
```

`north_deg`: direction of true north measured clockwise from the plan's "up" (the -y axis). Plan coordinates: x right,
y down. Room types: entrance, kitchen, puja, master_bedroom, bedroom, toilet, bathroom, living, dining, store,
staircase, overhead_tank, underground_tank, septic_tank, balcony, open_space, parking, study, guest_room, utensil_store,
treasury.

Muhurta: new kinds `bhoomi_puja`, `door_fixing`, `griha_pravesh_renovation` in `engine/muhurta.py`, from the sources that
module uses or `verified: false`.

## API (`backend/app/vastu/`, owner: backend agent), under `/api/v1/vastu`, all need a signed-in account

| Route | Notes |
|---|---|
| `GET/POST /properties`, `GET/PUT/DELETE /properties/{id}` | type house/flat/plot/shop/office/factory; name, city/place, lat, lon, owner profile id, spouse profile id, year, floor, entrance facing; consent on first create |
| `GET /properties/{id}/history` | changed fields and when |
| `GET/PUT /properties/{id}/plans/{floor}` | plan JSON above; size limits; optimistic `version` |
| `POST/GET/DELETE /properties/{id}/plans/{floor}/image` | png, jpg or pdf up to 5 MB, type checked, stored encrypted |
| `POST /properties/{id}/compass` | readings `[{heading, accuracy}]`; returns magnetic, declination, true, spread |
| `GET /properties/{id}/mandala?grid=81` | squares, deities, rooms and door per square |
| `GET /properties/{id}/checks?lang=` | results with texts, `not_checked`, summary, ladder |
| `POST /ayadi`, `POST /ayadi/find` | length, breadth, unit, nakshatra or profile |
| `POST /properties/{id}/muhurta` | kind, from, to; uses the existing muhurta service and limits |
| `GET /guide/site?lang=` | site and soil-test checklist |
| `GET /properties/{id}/report/pdf?lang=` | flag `vastu_report`; free of charge only when a price is 0 is NOT allowed: off until priced; `?demo=1` in non-production for tests. Serves the bought report (the ready one in `lang`, else the newest ready); 409 `priceUnavailable` when nothing was bought, `reportNotReady` while it is being written |
| `GET /properties/{id}/report` | `{product_id: "vastu", price_paise, currency, on_sale, waiting, orders: [report order views]}`; `waiting`: an unpaid order whose payment may still arrive (payment open, quote not expired) |
| `POST /properties/{id}/report/orders` | header `Idempotency-Key`; `{platform, country, coupon, alternative_billing, lang, floor, quote_id, pay_with: new_payment/wallet}` returns `{order, quote, payment}` as `POST /reports/orders` does; a quote may be asked first with `POST /quotes {product: "report", product_id: "vastu"}`. 409 `vastuPlanNeeded` without an outline, 409 `priceUnavailable` without a price, 422 `needConsent`; one open purchase per property: 409 `reportOrdered` while a paid one is not written yet, and an unpaid one is cancelled by the next (money that still arrives for it is refunded) |
| `POST /properties/{id}/share {session_id, consent}`, `GET /shares/{session_id}` (expert), expert notes | flag `vastu_experts`; per-session consent, snapshot of plan and results |

Shapes: saving a property needs the storage consent (`needConsent`); `nakshatra` is 1 (Ashwini) to 27; `GET
/shares/{session_id}` answers `{as, shared, property, floor, plan, checks, compass, notes: [{text, at}]}`; the expert
adds a note with `POST /shares/{session_id}/notes {text}`; `/learn` hides the `vastu-*` articles while `vastu` is off.
Screenshots and sample reports: `python tools/screenshots_vastu.py <e2e database>`.

The bought report is one `report_orders` row with `property_id`: written by the worker from the property as it is then, listed and invoiced like other reports, downloadable until the property or account is deleted (a paid report not yet written is refunded, also when its floor was deleted or left without an outline before the worker wrote it).

Export and deletion of an account include every table; `vastu_retention_days` setting (0 = keep while the account lives).

Tables (migration 0016, after bank payouts 0015): `vastu_properties`, `vastu_property_changes`, `vastu_plans`,
`vastu_readings`, `vastu_shares`. Addresses, plans, images and coordinates are personal data.

## App (`app/lib/screens/vastu/`, owner: app agent)

Home entry "वास्तु / Vastu"; property list and form; detail tabs Plan, Compass, Mandala, Checks, Ayadi, Muhurta, Report;
site guide. Plan editor works at 360 px (pan and pinch-zoom, snap to grid, undo/redo, room picker, autosave). Android
compass uses the magnetometer (figure-8 prompt, accuracy, metal warning, average of 2-3 places); web enters degrees or
turns the north arrow. Colours by meaning (green, amber, grey) with words or icons too; every screen carries the
disclaimer.

## Texts (owner: content agent)

`content/vastu/text/{mr,hi,en}.yaml` (rule and result texts), `content/vastu/learn/<lang>/*.md` or `content/learn/`,
app strings in `backend/i18n/strings.yaml` (keys `vastu*`). The validator rejects death, disease, accident, poverty,
cure, guarantee and "dosha will destroy" wording in any Vastu output, in all three languages.

## Tests

Grids 81/64 and numbering, centroid, zone boundaries, declination, every rule condition, validator, Ayadi keys of the
change order (remainder 0 = last value, provisional), four sample properties end to end; outputs in `docs/review/vastu/`,
screenshots in `docs/screenshots/vastu/`.

## Amendments from the source work (`ee38734`)

`when: null` marks a reference rule (shown in guides, never evaluated); Ayadi rules are picked by `ayadi.yaml`
`rules.*.rule_ids`; 64-grid deities have `half_cells`; 81-grid sides have 9 squares and 8 pada names (`side_padas.cells`);
door obstructions `tree, road, corner, well, pillar, temple, water_drain, mud, crossroad`; door faults `self_opening,
self_closing, too_large, too_low, door_over_door, narrow, not_closing, crooked, bent_in, bent_out, centre`; site tests
`pit_refill` surplus/equal/deficit, `pit_water` full/partial/dry, `flower` fresh/faded, `soil_smell` pleasant/unpleasant,
`soil_colour` (`equals` may be a list); tree species also `thorny, milky, fruit`; an `underground_tank` room counts for
`water_zone`; `content/vastu/muhurta.yaml` drives the building muhurtas. An obstruction farther than twice the house
height does not count (BS 53.76): `entrance_obstruction_distance` and `building_height` are optional plan facts.

## Interfaces (fixed so that the agents can work in parallel)

`engine.vastu` (all pure, plain dicts/pydantic in and out):
- `load_library(root="content/vastu") -> Library` (rules, mandala, ayadi, muhurta, site guide)
- `evaluate(library, plan: dict, *, modern=False) -> {"results": [{rule_id, category, band, text_id, fear_rewrite, basis,
  source_type, rooms: []}], "not_checked": [{rule_id, category, missing: []}]}`
- `summarise(library, evaluation) -> {"counts": {favourable, neutral, needs_attention, not_checked}, "strengths": [..3],
  "look_at": [..5 each with "step": "no_cost"|"low_cost"|"professional", "step_text_id"]}`
- `mandala_overlay(library, plan, grid=81) -> {"grid", "outline", "squares": [{row, col, polygon, deities: [], brahma}],
  "marmas": [], "diagonals": [], "rooms": [{type, cells}], "entrance_pada": str|None}`
- `zone_of(heading, n=8) -> str`; `average_heading(readings) -> {magnetic, spread}`;
  `declination(lat, lon, date) -> float`; `shape(outline) -> {kind, centroid, cut: [], extended: []}`
- `ayadi(length, breadth, unit, *, nakshatra=None) -> {values: {name: {value, name_key, favourable}}, aya_gt_vyaya,
  nakshatra_relation, all_favourable}`; `find_dimensions(length, breadth, unit, *, nakshatra=None) -> [..ranked]`
- `engine.muhurta.find_muhurta` accepts the three building kinds.

API replies return these shapes, with every `text_id` also resolved to `text` in the requested language, and
`{"disclaimer": "..."}`. `compass` returns `{magnetic, declination, true, zone8, zone16, zone32, spread, accuracy}`.

## Reply keys, citations and new facts

- `checks` (and a share's `checks`): besides `results`, `not_checked` and `summary`, `no_rule_rooms: [room type]`,
  `silent_rooms: [{type, index}]`, `silent_trees: [{species, index}]`. Each result has `rooms` and `room_indices`
  (places in the plan's room list); one rule id can appear twice (the rooms that meet it and those that do not).
- `mandala`: `entrance_cell: [row, col] | null`, `entrance_unclear: bool` and, when true, `entrance_unclear_text`.
- `ayadi`: `length_shorter: bool` and, when true, `length_text`.
- Facts `entrance_unclear` and `obstruction_far` (no extra keys); `corner` may name `towards: [N|E|S|W]`; `water_zone`
  may be `center`; a rule may have `else_text_id`.
- `basis` in replies: `{text, chapter, verse, page, quote (English replies only), verified, variants: [{text, ref,
  pages, says: {mr, hi, en}, verified}]}`. Variants marked `internal: true` never leave the server, nor words the
  wording check refuses. Unverified: no chapter, verse, pages, ref or quote; clients show it as "traditional guideline".
- Writes (property PUT, plan, image, compass, share, expert note) need the storage consent; withdrawing it also
  withdraws every share. An expert sees a share only after accepting the session, and not while the client's account
  waits to be deleted.
- Images: floors 0 to 5, 30 files and 70 MiB (as stored) per account (`vastuImageLimit`).
