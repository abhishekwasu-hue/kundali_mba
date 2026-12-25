# Independent review 2 - area "ui" (commit 97dd69e, 2026-12-25)

**No Android emulator or phone was available.** Android was judged only through the Flutter web build (same Dart UI) and
widget tests; native checkout, Play Billing, sensors (compass), system text scaling, TalkBack, file pickers and calls on a
device are untested.

## What was checked
- One `flutter build web`, served locally against a real API and PostgreSQL with a full GeoNames gazetteer. Flags all on
  except `signin_google`, `signin_apple`, `vastu_map`; fake payment gateway, call and shipping providers. The default
  (flags-off) configuration was not swept.
- Widget sweep of 76 route/user combinations (signed-in user, astrologer, no token, second user) against the same API:
  360 px (mr, hi at 100%; mr, hi, en at 130%), 390 px (en, mr at 100%; mr at 130%), 1280 px (en 100%, mr 130%);
  Flutter tap-target, tap-label and contrast guidelines at 390 px (en, mr; light, dark). Script: `sweep_test.dart.txt`.
  Result: no RenderFlex overflow or render error; tap-target and tap-label guidelines passed. Contrast guideline hits
  (text fields, scrolled table cells) looked like measurement artefacts and are **not** reported.
- Browser flows: kundli form (empty, unknown place, 31-02-2000, unknown time, London), generation and result, language
  switch mid-form, matching result, muhurta griha pravesh Pune, panchang Pune and London, horoscope, email sign-in
  (wrong code), Vastu property/checks/report tab, offline state on 30 routes (all show a message or a retry).
- Astrologer flow in the UI: apply, skills test, agreement; admin test review, interview, approval; payout account,
  rate, online; Rohan's chat request, accept, messages, chart, end, summary, review, dispute; admin resolve and publish;
  earnings, wallet, invoices. The balance and refund figures shown were consistent (1000 - 40 + 20 = 980).
- Admin panel: 18 pages at 1280 light en, 390 dark mr, 360 light hi 130% (no page scrolls sideways). Public site: all
  117 sitemap URLs at 390 light, 360 dark 130%, 1280 light (no sideways scroll, no errors); two 404 pages.

## Defects
Basis: R = reproduced, C = by code. Screenshot paths are in this folder.

| ID | Sev | Where | Steps | Expected / actual | Basis, evidence |
|---|---|---|---|---|---|
| UI2-1 | major | every `AlertDialog` / `SimpleDialog` title; `app/lib/theme.dart:75-90` | Default (dark) theme: end a session, delete a saved person, dispute a charge | Readable title (WCAG AA, DESIGN_SYSTEM sec. 8) / title is black (0,0,0) on (48,41,33), about 1.46:1. Cause (C): `textTheme: TextTheme(...)` replaces the whole theme, so `headlineSmall` has no colour | R+C, dialog_titles_dark.jpg; **fixed in 60673c9** |
| UI2-2 | major | `/panchang`, "Panchang place"; `app/lib/screens/pages.dart:115-116`, `const PanchangDay()` at `:109` | Choose London as the place | Panchang for London / header and all times stay Pune (sunrise 07:07; no new request) while the field shows London. Only after Next/Previous or re-entry does it show London (08:12). The `const` child is not rebuilt. Also (C) the `setState` arrow returns a Future, which asserts in debug builds | R+C, panchang_place.jpg; **fixed in 60673c9** |
| UI2-3 | minor | consult session, `consult/session.dart:860-865` (needs flags `vastu` and `vastu_experts`; the second is off by default) | Open any ended chat where no property was shared, tap "Shared property" (either side) | Button hidden or "nothing shared" / "Something did not work. Please try again." (404 `/vastu/shares/{id}`), retry can never succeed | R, shared_property.jpg; **fixed in 60673c9 (the screen says nothing was shared; the button stays)** |
| UI2-4 | minor | astrologer desk, private notes and skills test | Read the web semantics tree | Each text area named / notes area and the three test areas have no accessible name | R (semantics), astrologer_flow.jpg; **fixed in 60673c9** |
| UI2-5 | minor | `consult/astrologer.dart:298` | Skills-test load fails | Error with retry / error swallowed, placeholder shown for ever | C; **fixed in 60673c9** |
| UI2-6 | minor | skills test | Apply as astrologer | "3 test charts" (MASTER_PROMPT_PHASE2 line 110) / only date, time and raw latitude, longitude; no chart, no place name | R, astrologer_flow.jpg; **not fixed: a chart and place name need new test data from the server** |
| UI2-7 | minor | cut-off text: `/new`, `/astrologer`, `/vastu/new` and other app bars | 390 px 100%: Month field shows "Mo..."; 360 px mr 130%: "महि...", titles such as "नवीन वास्तू ज..."; place hints, call-rate labels, property name truncated | Full label / ellipsis (list in sweep, CUT lines) | R, cutoff_text.jpg; **partly fixed in 60673c9 (date fields, app bar titles); place hints, call-rate labels and property names still cut** |
| UI2-8 | minor | `/panchang` 360 px, en, 130% | Look at "Yamaganda" | Whole word / word split over two lines | R (widget test); **fixed in 60673c9** |
| UI2-9 | minor | `/horoscope` | Signed-in user with a saved "Myself" profile (Moon in Taurus) opens Horoscope | Own profile preselected / "Moon sign: Aries" (`free/horoscope.dart`, default `s0`) | R+C, key_390_light_hi.jpg; **fixed in 60673c9** |
| UI2-10 | minor | `/kundlis` | Keep two kundlis of one name (exact and unknown time) | Rows distinguishable / two identical "Rohan Deshpande - Ready"; both delete buttons of saved people are labelled only "Delete person" | R; **partly fixed in 60673c9 (delete buttons name the person); kundli rows not changed: the list sends no birth details** |
| UI2-11 | minor | pushed screens (`context.push`, e.g. astrologer profile, request) | Reload the page on such a screen | Same screen / URL never changed, reload goes back to the earlier screen | R; **not fixed: putting pushed screens in the URL changes history and Back behaviour across the app** |
| UI2-12 | minor | `/astrologer/earnings`, Vastu Report tab | Open with nothing to pick | Label or empty-state text / blank "Monthly statement" and "Consultation" dropdowns | R, astrologer_flow.jpg, money_screens_flags_on.jpg; **fixed in 60673c9** |
| UI2-13 | minor | admin tables at 1280, `staff/web/admin.css` `overflow-wrap:anywhere` | Open Orders and refunds, Shop, Audit | Amounts on one line / "₹1000.0 / 0", "₹499.0 / 0", headers "Provide r", "Refun d" | R, admin_1280_tables.jpg; **fixed in 60673c9** |
| UI2-14 | minor | admin "Test review" | Press OK with the default `{}` | Fields per criterion / raw JSON box; "This did not work. (badScores)"; criteria names are only in the "View" JSON | R; **fixed in 60673c9** |
| UI2-15 | minor | admin mr/hi | Settings, flags, tables | Translated / keys and values such as `company_name`, `approved`, `physical` stay English | R, admin_narrow.jpg; **not fixed: needs a translation set for setting keys and status values** |
| UI2-16 | minor | public site and admin | Measure link/button heights at 390 px | 48 px (DESIGN_SYSTEM sec. 8) / public header, nav, footer links 25-39 px; most admin controls under 44 px | R (DOM), public_pages.jpg; **fixed in 60673c9 (public site; admin at phone width)** |

Counts: critical 0, major 2, minor 14.

## Screens with money flags on
Reports, plans, shop, puja, live, wallet, invoices, Vastu report offer and astrologer earnings render at all widths
without overflow (money_screens_flags_on.jpg). Payment could not be finished in the browser (no access to the gateway's
checkout script; the app then says "No connection"); captures were sent as signed fake-gateway webhooks.

## Not tested
Android/iOS devices and TalkBack; a real screen reader; real checkout sheet; voice/video call screens with media;
appointment booking to completion, store/puja/live order to completion, report order to delivery, coupons; phone
sign-in; account deletion/export; astrologer bank-payout path; push notifications; flags-off layout; PDF appearance
(another reviewer's area); Vastu drawing by gesture and compass.

## Notes
- Other screenshots: key_1280.jpg (mr, dark), key_390_light_hi.jpg, astrologer_flow.jpg.
- My first API port (8631) was already in use by another local server, so one health check and one sign-in-code request
  for a dummy address went there before I moved to port 8947 (the built bundle's address was patched to match).

## Re-review (25-12-2026, branch `claude/review2-fixes` at 820c394)

`flutter test`: 193 passed. Web build against a real API and PostgreSQL (GeoNames loaded), driven in Chromium. No
Android or iOS device.

| ID | Result | What was seen |
|---|---|---|
| UI2-1 | verified | Delete-person dialog titles readable in dark (en, mr 130%) and light (hi). |
| UI2-2 | verified | Choosing London changes the header and times at once (sunrise 08:12). |
| UI2-3 | verified | "No property has been shared for this consultation." (opened with an unknown session id). |
| UI2-4 | verified | The three test areas have names; the private notes area by its widget test only. |
| UI2-5 | verified | With the test request blocked: error and "Try again". |
| UI2-7 | verified as far as claimed | Date fields and app bar titles whole at 360 px mr 130%; the place hint is still cut. |
| UI2-8 | verified | "Yamaganda" on one line, 360 px en 130%. |
| UI2-9 | verified | The "Myself" profile is preselected. |
| UI2-10 | verified as far as claimed | Delete buttons name the person; kundli rows unchanged. |
| UI2-12 | verified | "Choose a month" on Earnings; the Vastu Report tab shows text instead of an empty list. |
| UI2-13 | verified, small remainder | Amounts and headings stay whole at 1280. The row button still breaks as "Refun / d" in Orders and refunds. |
| UI2-14 | verified | One number field per criterion; the review saves (score 80). OK with empty fields still says "badScores". |
| UI2-16 | verified | Public header, nav and footer links 48 px at 360 and 390 (12 of the 117 pages sampled); admin controls 48 px at 390. |
| UI2-6, 11, 15 | not fixed | As the report says; not re-tested. |

New: the divisional charts screen opens on an error for a person without a birth time (V2-S1 in the astrology report).
