# Design system - "calm night sky"

## 1. Theme

- **Dark (default):** deep indigo-to-navy gradient `#0F1226 -> #1B1F4A` with a very subtle, slowly twinkling star field:
  at most **60 stars**, low opacity, static when the OS asks for reduced motion.
- **Light:** warm white `#FBF8F3` with the same accents, darkened where text needs contrast.

| Token | Dark | Light | Use |
|---|---|---|---|
| `primary` | `#FFB74D` | `#E07A1F` | the one primary action per screen |
| `teal` | `#4DD0E1` | `#00727F` | links, information |
| `strength` | `#7BC67E` | `#2E7D32` | strengths |
| `attention` | `#E0A21F` | `#8A5A00` | "plan for it" |
| `surface` | `#23284F` | `#FFFFFF` | cards |
| `text` | `#F4F2FA` | `#1D2040` | body |
| `textMuted` | `#C0C3DC` | `#555A78` | secondary text |

**No red anywhere in astrology results.** Form-validation errors use amber plus an icon, for the same calm feeling.
Text on a `primary` button is `#1D1300` in both themes (AA contrast).

## 2. Typography

- Devanagari body: **Mukta**. Devanagari headings: **Tiro Devanagari Marathi** / **Tiro Devanagari Hindi**. Latin: **Inter**.
- Body at least 16 sp on phone, 17 px on web. Line height 1.5-1.6.
- "Larger text" in Settings: +20 %.
- Fonts are bundled (OFL); nothing is fetched at run time.

## 3. Layout

- Mobile first. Content max width **1100 px** on web with comfortable margins.
- Cards: 16 px radius, soft shadow, 16-24 px padding. Spacing scale 4 / 8 / 12 / 16 / 24 / 32 / 48.
- One primary action per screen.

## 4. Screens

- **Home:** hero card with a softly glowing lagna-chart illustration, one line of promise, a big "Create free kundli"
  button; below it "My kundlis" and today's panchang.
- **Form:** 4 steps, progress bar on top, back / next, draft saved locally.
- **Progress:** 4 stages with a gentle mandala and an estimated time.
- **Result:** sticky section menu; Part 1 chart section, then Part 2 analysis.

## 5. Navigation

Bottom navigation on phone (Home, My Kundlis, Panchang, Settings); top bar on web (width >= 800 px). The language
switcher (मराठी / हिंदी / English) is always visible in the top bar.

## 6. Charts

CustomPainter in the app, SVG in the PDF. Readable on a 360 px wide phone, pinch-zoom on phone, tap a planet for a short
explanation sheet. SAV circles: green >= 30, amber 25-29, light grey < 25. Shadbala bars: green >= 1, amber < 1.
Markers: `व`/`R` retrograde, `अ`/`C` combust, `उ`/`+` exalted.

## 7. Motion

Page transitions, skeleton loaders, mandala. Every transition is at most **300 ms**. All motion is off under reduced
motion.

## 8. Accessibility

WCAG AA contrast in both themes (checked by a unit test on the tokens), screen-reader label on every icon and chart, tap
targets at least 48 px, and no information carried by colour alone.

## 9. States

Empty, error and offline states each have a friendly illustration, one sentence and one clear action, in all languages.

## 10. Before each UI commit

Screenshots at 390 px and 1280 px, both themes, three languages for home, form and result, saved in
`docs/screenshots/`. Check overflow, cut-off text and contrast.
