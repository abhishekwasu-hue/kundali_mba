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
| pygeomag 1.1.0 (Python port of the NOAA WMM code) | MIT, Copyright (c) 2023 Justin Myers | permissive |
| WMM2025 coefficients (`WMM_2025.COF`, bundled in pygeomag), valid 2025.0-2030.0 | public domain ("not licensed or under copyright", NCEI) | no restriction; cite: NOAA NCEI Geomagnetic Modeling Team; British Geological Survey (2024), World Magnetic Model 2025, doi:10.25921/aqfd-sd83 |
| Pillow 13.0.0 (backend, module upload: checks photos) | MIT-CMU | permissive |
| pypdf 7.4.2 (backend, module upload: text layer of an uploaded PDF) | BSD-3-Clause | permissive |
| pypdfium2 5.16.0 with PDFium (backend, module upload: page pictures and text) | BSD-3-Clause / Apache-2.0; PDFium BSD-3-Clause | permissive; bundled third-party notices ship inside the wheel |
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
| pypdf | BSD-3-Clause | development |

The oracle outputs stored in `tests/golden/*.json` are numbers computed by those programs; no AGPL code is stored.
`engine/tools/check_agpl.py` fails CI when `swisseph` or `jhora` is imported outside `tests/` and `tools/`.

## MIT "Vedic helper" libraries

None is used. The Vedic layer (ayanamsa, sidereal conversion, nodes, angles, sunrise) is written here on Skyfield, so no
helper such as openephem or ndastro-engine had to be checked.

## Production - backend

| Item | Licence | Allowed because |
|---|---|---|
| FastAPI, pydantic-settings, SQLAlchemy, Alembic, Mako, anyio, annotated-types, annotated-doc, h11, jiter, docstring-parser, typing-inspection | MIT | permissive |
| Uvicorn, Starlette, click, python-dotenv, Jinja2, MarkupSafe, idna, httpx/httpcore, python-dateutil | BSD-3-Clause | permissive |
| pg8000 (PostgreSQL driver), scramp, asn1crypto | BSD / MIT-0 / MIT | permissive; chosen over psycopg to avoid LGPL |
| cryptography | Apache-2.0 or BSD-3-Clause | permissive |
| anthropic SDK, opentelemetry-api, truststore, sniffio, distro | Apache-2.0 / MIT | permissive |
| greenlet, typing-extensions | MIT and PSF-2.0 | permissive |
| Playwright for Python | Apache-2.0 | permissive |
| Chromium (installed by Playwright) | BSD-3-Clause and bundled third-party notices | used as a separate program on the server |

## Production - app (Flutter)

| Item | Licence | Allowed because |
|---|---|---|
| Flutter SDK, Dart packages from the Flutter and Dart teams, material_ui, cupertino_ui, go_router, http, shared_preferences, url_launcher, intl | BSD-3-Clause | permissive |
| flutter_riverpod, riverpod, state_notifier, uuid, yaml | MIT | permissive |
| clock, material_color_utilities | Apache-2.0 | permissive |
| Flutter engine (`sky_engine`) bundled third-party notices | various; some notices mention GNU licences with linking exceptions | shipped by every Flutter app; the Flutter licence page lists them |

| in_app_purchase and its platform packages, web | BSD-3-Clause | permissive |
| Google Play Billing Library (Android build, through in_app_purchase_android) | Android SDK terms (proprietary) | free to ship in an app on Play |
| Razorpay Checkout (`checkout.js`, loaded from Razorpay in the browser, not shipped) | Razorpay's terms | only when configured |
| livekit_client, livekit_ffi (M5) | Apache-2.0 | permissive |
| flutter_webrtc, dart_webrtc, webrtc_interface, dart_jsonwebtoken, sdp_transform, logger, synchronized, posix, archive, petitparser, xml, mime_type, pointycastle | MIT | permissive |
| connectivity_plus, device_info_plus, asn1lib, convert, json_annotation, protobuf, win32_registry | BSD | permissive |
| dbus, nm | MPL-2.0 | pulled in by connectivity_plus for Linux desktop only; not in the web or Android build |
| libwebrtc binaries (io.github.webrtc-sdk, via flutter_webrtc) | BSD-3-Clause with bundled notices | permissive |

## Fonts and data

| Item | Licence | Allowed because |
|---|---|---|
| Mukta, Tiro Devanagari Marathi, Tiro Devanagari Hindi, Inter | SIL OFL 1.1 (`fonts/OFL.txt`) | may be bundled and embedded in PDFs; not sold on their own |
| GeoNames gazetteer | CC BY 4.0 | commercial use with attribution, shown in Settings and in the PDF |

## Server images

PostgreSQL (PostgreSQL licence), Nginx (BSD-2-Clause), Debian/Alpine base packages (their own licences, used as
unmodified separate programs), certbot (Apache-2.0).
LiveKit server (Apache-2.0) and coturn (BSD-3-Clause), M5: unmodified separate programs; commercial use allowed.

## Full list and checks

`docs/LICENSES_INVENTORY.md` lists every production Python package and every Dart package with version and licence
(`python tools/licenses.py --write`). CI fails on a GPL, AGPL or unknown licence in the Python production set
(`--check`). Native Android libraries downloaded by Gradle are not listed there. GnuPG (GPL-3.0) is used by the backup
scripts as an unmodified system program; it is not linked into or shipped with the product.

Vulnerability check (2026-12-23): `pip-audit -r backend/requirements.txt` found none; pub.dev advisories for the
packages in `app/pubspec.lock` list none that affect the locked versions. Android (Gradle) libraries were not checked.
CI runs `pip-audit` as an advisory job.

## Payment SDK in the app

| Item | Licence | Allowed because |
|---|---|---|
| razorpay_flutter 1.4.7 (plugin) | MIT | permissive |
| Razorpay Android SDK `com.razorpay:checkout` 1.6.41 (pinned), with `standard-core` and `core` | **Proprietary** (Razorpay) | not open source; used unmodified under Razorpay's merchant terms, which the owner accepts with the account; approved by the owner for Android payments (2026-12-24) |

## Vastu module (app)

`sensors_plus` (compass readings) and `file_selector` (floor-plan upload): BSD-3-Clause, with Apache-2.0 Android parts.
