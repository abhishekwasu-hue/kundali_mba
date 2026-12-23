# B. Free astrology

Milestone: M2. Flags: flags per feature: `horoscope, panchang, calendar, matching, muhurta, varshaphal, alerts, dasha_explorer, vargas, kp, numerology (off), tarot (off), learn`.

## API

- `GET /horoscope?profile=|moon_sign=&period=day|week|month|year&date=`
- `GET /panchang?date=&lat=&lon=&tz=   and /panchang/month`
- `GET /festivals?year=&tradition=mr|hi&lat=&lon=`
- `POST /matching {a, b} ; GET /matching/{id} ; GET /matching/{id}/pdf`
- `POST /muhurta {kind, from, to, place, profile_ids}`
- `GET /profiles/{id}/varshaphal?year=`
- `GET /profiles/{id}/alerts ; GET /profiles/{id}/dasha?system=vimshottari|yogini|char&level=&at=`
- `GET /profiles/{id}/vargas/{n} ; /chalit ; /kp`
- `GET /learn, /learn/{slug}`

## Tables

horoscope_cache, horoscope_sentences_seen, matchings, muhurta_searches

## Screens

today, week/month/year, panchang + month view, festival calendar, matching form and report, muhurta, annual chart, alerts, dasha timeline, chart viewer, learn

## Notes

