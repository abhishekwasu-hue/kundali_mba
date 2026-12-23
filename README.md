# Kundli app

A free Vedic birth-chart (kundli) report in Marathi, Hindi and English, for the web and Android.

- All calculation is deterministic Python (Skyfield with the DE440s ephemeris). No AI calculates anything.
- The full report is written from a hand-kept interpretation library, with no API key. An AI model can optionally
  reword it (`NARRATOR_MODE=llm`); it never adds findings.
- PDF download, saved reports, guest use and email sign-in; birth details and questions are stored encrypted.

The interpretation library has not yet been reviewed by a native Marathi or Hindi reader or by an astrologer
(`docs/review/`, `docs/OPEN_QUESTIONS.md`).

## Layout

| Path | What it holds |
|---|---|
| `engine/` | calculations: positions, houses, vargas, dashas, Shadbala, Ashtakavarga, yogas, transits, panchang |
| `backend/` | FastAPI app, findings, narrator, PDF, gazetteer, job queue |
| `content/` | interpretation library and question keywords |
| `app/` | Flutter app |
| `deploy/` | Dockerfiles, nginx, server setup and backup scripts |
| `tests/golden/` | reference charts and the generators that use the test-only libraries |
| `tools/` | content lint, sample and review-pack builders, end-to-end and screenshot scripts |
| `docs/` | rules, architecture, privacy, licences, release guide, open questions, progress |

## Run it locally

    python -m venv .venv && . .venv/bin/activate
    pip install -r backend/requirements.txt pytest pytest-asyncio ruff pypdf && playwright install chromium
    python engine/tools/download_ephe.py
    # PostgreSQL 16 with a database "kundli"; copy .env.example to .env, then
    alembic upgrade head && python -m backend.tools.load_gazetteer
    uvicorn backend.app.main:app --reload
    cd app && flutter run -d chrome --dart-define=API_BASE=http://127.0.0.1:8000/api/v1

Server and store release: `docs/RELEASE.md`.

## Check it

    pytest                          # engine and backend
    python tools/lint_content.py    # interpretation library
    cd app && flutter analyze && flutter test

## Licences

See `docs/LICENSES.md`. Swiss Ephemeris and PyJHora (AGPL) are used only as offline test oracles and are never part of
the product.
