# Vastu module review: defects

Four fresh-context reviewers checked commit `fb4bc37`. Each row is a finding with how it showed and what was done.
Fix commits: `afc2b10` (engine, content), the app branch (`6fa5f92`, `83a212b`) and the backend branch (`49f01bf`), each
with regression tests. Fixes were not reviewed a second time.

| Review | Critical | Major | Minor |
|---|---|---|---|
| Sources and calculation (SRC) | 0 | 5 | 11 |
| Language (LV) | 0 | 16 | 26 |
| Screens (UI) | 1 | 6 | 11 |
| Security and privacy (SEC) | 0 | 2 | 7 |

## Critical and major (all fixed)

| ID | Steps → actual (expected) | Severity |
|---|---|---|
| UI-01 | Room list sheet: delete "kitchen", row stays, next tap deletes another room; chips lose choices (sheet follows each change) | critical |
| UI-02 | Zoom, tap a room → view resets (zoom stays) | major |
| UI-03 | Draw 4 corners, leave the tool → "Saved" but lost on reload (kept or warned) | major |
| UI-04 | Edit offline or within 1.5 s, leave → edit lost silently (warn, retry) | major |
| UI-05 | Plan changed elsewhere (409) → easy to miss, Checks shows old results (clear warning) | major |
| UI-06 | Type north 90, close sheet → stays 0 (saved) | major |
| UI-07 | Switch tabs → compass readings and Ayadi input gone (kept) | major |
| SRC-01 | Slightly trapezoid plot → four corner findings, one wrong (at most one per sloping side) | major |
| SRC-02 | L plot: room on the centroid judged NW (counts as centre) | major |
| SRC-03 | House turned ~45°: 1° changes the door verdict (no firm verdict, measure again) | major |
| SRC-04 | `ss48.shape.extended_*` cited a verse about building faults (cite BS 53.116-117) | major |
| SRC-05 | SS 35.1-3 first-stone stars missed, Pushya blocked (added, disagreement logged) | major |
| LV-01, LV-02 | Source variants shown in English or as citations when unverified (localised, or "traditional guideline") | major |
| LV-03 | Ayadi formulas not marked unverified (note added) | major |
| LV-04, LV-05 | "खोली" for depth; झुकाव for declination (corrected) | major |
| LV-06 | "दुसरा अंश" reads as amsha 2 (reworded) | major |
| LV-07, LV-08, LV-09 | Raw NNE, pada "N5", rule ids in the PDF (names) | major |
| LV-10, LV-11 | Ayadi in PDF and tab incomplete: no units, names, aya>vyaya (printed) | major |
| LV-12 | Article promises "no rule" notice the app did not give (rooms listed) | major |
| LV-13 | Treasury / grain store labels led to the wrong rule (relabelled) | major |
| LV-14, LV-15 | No closing effort line in PDF; no disclaimer on Vastu articles (added) | major |
| LV-16 | Door-over-door finding had a door-size fix (own text) | major |
| SEC-01 | No image quota; listing loaded every image (quota 30 files / 70 MiB, deferred column) | major |
| SEC-02 | Withdrawing storage consent did not stop Vastu writes (stops them, withdraws shares) | major |

## Minor

SRC-06…16 (S6 band kept neutral and logged V20; page numbers; variants; vanished answers; length/breadth order; marma
note; centre-door note; several rooms of one type; slope wording), LV m1…m26 (wording and labels), UI-08…18 (mandala
readability, legend, scroll cue, north arrow, semantics, guide sources, unit switch), SEC-03…09 (PDF header CSS, HTML
entities, muhurta flag, expert before acceptance and during account deletion, NaN latitude, note race).

Left as they are: the city name "Pune" shows in Latin letters in the Marathi property list (no localised place name
reaches the app); a check result does not say which of several same-type rooms it is about.
