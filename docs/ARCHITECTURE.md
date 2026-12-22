# Architecture

## 1. Layout

```
/engine            calculation package + its tests (no web code, no network)
/backend           FastAPI app, findings, narrator, PDF, gazetteer, job queue
/app               Flutter app (web + android, iOS-ready)
/docs              all documents
/deploy            docker-compose.yml, nginx conf, scripts, backup script
/tests/golden      golden charts (JSON) and the oracle generator
```

The repository also holds an older, unrelated Streamlit program (`app.py`, `requirements.txt`, `fonts/`). Nothing here
imports it and nothing here changes it.

## 2. Data flow

```
form (Flutter) --POST /kundli--> api --> engine.compute_chart()        deterministic, < 1 s
                                  |        -> Chart (Pydantic)
                                  |-----> findings.build(chart, profile)  deterministic, sourced
                                  |-----> jobs table (Postgres)
worker  <-------------------------|
   |--> narrator: static rules (cached) + findings JSON -> LLM -> strict JSON
   |--> validator: rejects anything not in the data; regenerates that section
   '--> reports table (encrypted)
GET /kundli/{id}      -> status, Part 1 data, Part 2 sections when ready
GET /kundli/{id}/pdf  -> Jinja2 HTML -> Chromium -> PDF
```

Part 1 never waits for the LLM. If the LLM fails, Part 1 is shown and the job is retried with back-off.

## 3. Why each choice

| Choice | Reason |
|---|---|
| Separate `engine/` package | Testable against an oracle without a server; no astrology logic can leak into web code. |
| Ephemeris adapter (`engine/ephemeris/base.py`) | Production uses Skyfield (MIT) + DE440s (public domain). Swiss Ephemeris is AGPL and appears only in offline test oracles (`docs/LICENSES.md`). |
| PyJHora only as an offline oracle | It is AGPL. It runs in its own virtualenv to write JSON into `tests/golden/`; `engine/tools/check_agpl.py` fails CI if `jhora` is imported outside `tests/`. |
| Findings layer between engine and LLM | The LLM receives facts, never raw positions to interpret, so it cannot invent astrology. |
| Postgres as queue | `SELECT ... FOR UPDATE SKIP LOCKED` is enough for one VPS; no extra service. |
| Chromium for PDF | Correct Devanagari shaping. |
| Flutter | One codebase for web, Android and iOS. |
| Glossary as one JSON file | App, backend and style guides are generated from it; the same concept always uses the same word. |

## 4. House strength

`backend/findings/scoring.py`; every number below lives in `backend/findings/weights.yaml`.

    score(h) = 10 * ( 0.30*SAV + 0.15*dignity + 0.15*placement + 0.15*shadbala + 0.15*influence + 0.10*d9 )

Each component is scaled to 0..1:

| Component | Definition |
|---|---|
| `SAV` | `clamp((points - 18) / (38 - 18))`; 28 (the average) gives 0.5 |
| `dignity` | sign dignity of the house lord: exalted 1.0, moolatrikona 0.9, own 0.85, friend 0.65, neutral 0.5, enemy 0.3, debilitated 0.1 (0.6 when Neecha-bhanga applies) |
| `placement` | house occupied by the lord: its own house or 1/4/5/7/9/10 = 1.0, 2/11 = 0.75, 3 = 0.55, 6/8/12 = 0.25 |
| `shadbala` | `clamp((ratio - 0.6) / (1.5 - 0.6))` of the lord |
| `influence` | 0.5, +0.15 per natural benefic occupant, -0.10 per natural malefic occupant (+0.10 in 3/6/10/11), +0.08 per benefic aspect, -0.05 per malefic aspect, +0.15 when the lord occupies or aspects the house; clamped |
| `d9` | dignity value of the lord in the Navamsa |

Aspects are whole-sign Parashari graha drishti (BPHS, chapter on aspects): 7th for all; also 4/8 Mars, 5/9 Jupiter,
3/10 Saturn. Rahu and Ketu give the 7th aspect only.

When the birth time is unknown, houses are counted from the Moon and the same formula applies.

## 5. Finding strength

    natal  = mean score of the area's houses / 10, blended with the area's karaka planet (Shadbala)
    dasha  = strength of the running lord and its connection (lordship, occupation, aspect) with the area's houses
    transit = BAV bindus of the transiting Saturn / Jupiter and double transit on the area's houses

    strength = 0.45*natal + 0.35*dasha + 0.20*transit

A finding needs **two agreeing factors**. A single-factor observation is stored with `supporting: true` and strength
capped at 0.3; it may only be used as supporting detail. Dasha outranks transit: a transit can never flip the polarity
that natal + dasha agree on.

## 6. Time handling

Local civil time -> UTC in `engine/timezones.py`. The override table for Bombay Time, Calcutta Time and Indian war time
is applied before IANA data. Ambiguous births return `flags`, and the app asks which standard was used.

## 7. Models and cost

`LLM_MODEL_ANALYSIS` and `LLM_MODEL_SIMPLE` are settings. The static block (rules, style guide, glossary) comes first
and carries the cache marker. Each call's tokens and cost in INR go to `report_costs`.
