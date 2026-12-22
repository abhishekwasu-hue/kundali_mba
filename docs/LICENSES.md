# Licences of third-party code, fonts and data

Rule: nothing under AGPL or GPL may be in production code, the production image or the server.
"Allowed" below means: allowed in a closed-source commercial web service. Versions and licences are re-checked by
reading the installed package metadata / LICENSE file; add a row before adding a dependency.

## Production - engine

| Item | Licence | Allowed because |
|---|---|---|
| Skyfield | MIT | permissive |
| jplephem | MIT | permissive |
| sgp4 (dependency of Skyfield, unused) | MIT | permissive |
| NumPy | BSD-3-Clause | permissive |
| certifi (dependency of Skyfield) | MPL-2.0 | file-level copyleft only; used unmodified |
| NASA JPL DE440s (`de440s.bsp`) | public domain (US Government work) | no restriction |
| Pydantic, pydantic-core | MIT | permissive |
| PyYAML | MIT | permissive |
| timezonefinder | MIT | permissive code |
| timezonefinder-data (boundaries from OpenStreetMap via timezone-boundary-builder) | ODbL-1.0 | allowed; attribution shown on the About screen; share-alike applies only if the boundary database itself is redistributed in changed form |
| tzdata (IANA) | Apache-2.0 package, public-domain data | permissive |
| h3, flatbuffers, cffi, pycparser (dependencies) | Apache-2.0 / MIT-0 / BSD | permissive |

## Tests and tools only - never shipped

| Item | Licence | Note |
|---|---|---|
| pyswisseph / Swiss Ephemeris | **AGPL-3.0** (or commercial, not held) | **tests/tools only**, offline oracle |
| PyJHora | **AGPL-3.0** | **tests/tools only**, offline oracle |
| PyQt6 (needed by PyJHora) | **GPL-3.0** | **tests/tools only**, oracle virtualenv |
| pytest, pytest-cov, pytest-asyncio, ruff | MIT / Apache-2.0 | development |

The oracle outputs stored in `tests/golden/*.json` are numbers computed by those programs; no AGPL code is stored.
`engine/tools/check_agpl.py` fails CI when `swisseph` or `jhora` is imported outside `tests/` and `tools/`.

## MIT "Vedic helper" libraries

None is used. The Vedic layer (ayanamsa, sidereal conversion, nodes, angles, sunrise) is written here on Skyfield, so no
helper such as openephem or ndastro-engine had to be checked.
