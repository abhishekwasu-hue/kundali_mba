# Open questions

Decisions the owner must take. Each has a provisional default that is already applied, so work never waited for it.

| # | Question | Default applied | Why |
|---|---|---|---|
| E1 | Swiss Ephemeris licence | Not used in production (change order 1). Skyfield + DE440s | Owner holds no commercial licence. |
| E2 | True or apparent planet positions? | "True" (geometric) positions; `apparent_positions` setting switches | Matches the reference oracle's convention; the two differ by under 0.01 degree. |
| E3 | Rahu/Ketu mean or true node? | Mean node; `true_node` setting | Master prompt. |
| E4 | True Chitra ayanamsa differs from Swiss Ephemeris by up to 0.0057 degree (target is stated for Lahiri only) | Kept | Swiss applies aberration and nutation to the star Spica; we place its mean catalogue position at 180. |
| E5 | Supported years | 1850-2149 | DE440s covers 1849-12-26 to 2150-01-22. Outside it the API returns a translated message. |
| E6 | Exact day Bombay Time (1955) and Calcutta Time (1948) ended | Treated as in use for that whole year, and the user is asked | Published sources give the year only. |
| E7 | War time 1941-10 to 1942-05 | IST by default, user is asked | The tz database calls its only source dubious. |
| E8 | Births before 1906 | Madras Time by default, Local Mean Time offered | Railway standard before IST. |
| E9 | BPHS vs Varahamihira Ashtakavarga places (Moon, Venus) | Parashara tables; SAV total 337 | Matches the oracle for all 64 charts. |
| E10 | Shadbala differs from PyJHora by more than 2 % in many totals | Engine follows BPHS; nothing forced. Every case is in `SHADBALA_DIFFERENCES.md` | The oracle gives out-of-range Dig and Paksha values and uses other day-count epochs. Please verify a few charts in Jagannatha Hora. |
| E11 | Sun and Moon Cheshta bala | Not added again (B.V. Raman, V.P. Jain) | Their value is already inside Kala bala. |
| E12 | Planetary war winner and size | Northern planet wins; the whole strength difference moves | BPHS is brief here. |
| E13 | Combustion orbs | Surya Siddhanta ch. 9; separate retrograde orbs only for Mercury and Venus | Classical source. |
| E14 | Rahu/Ketu dignity | Exalted Taurus / Scorpio only | BPHS; other schools differ. |
| E15 | Vimshottari year | 365.25 days; setting | Master prompt. PyJHora's default (solar returns) differs by a few days. |
| E16 | Legal check of the ODbL time-zone boundary data | Used with attribution | Permissive for a web service; owner may wish to confirm. |
