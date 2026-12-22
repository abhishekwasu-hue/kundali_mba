# Progress log

| Step | Built | Tested | Pending |
|---|---|---|---|
| 1. Docs | rules, style guides, glossary, architecture, design, privacy | glossary tables generated from one source | - |
| 2. Engine | time zones, positions, houses, 16 vargas, dashas, Shadbala, Ashtakavarga, yogas, Jaimini, transits, panchang, CLI | 161 tests, 97 % coverage, 64 golden charts + 200 Swiss reference moments | hand-verified charts from the owner (`tests/golden/manual/`) |
| Change order 1 | Swiss Ephemeris removed from production; Skyfield + DE440s adapter and own Vedic layer; `requirements-dev.txt`; `LICENSES.md`; CI check extended | planets/ascendant within 0.001 degree, Lahiri within 0.00004 degree of the oracle | - |
