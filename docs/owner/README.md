# Kundli app - research report (22 Dec 2026)

Report (Marathi, Claude Doc): https://claude.ai/artifact/3d2wtCfhR5uJgDxmcEQf98
Rules for report style: ../../personal/KUNDLI_RULES.md

## Key findings
- Market: India online astrology growing ~50%/yr (Redseer est. USD 165M FY25 -> 1.26B FY30). AstroTalk FY26 revenue Rs 1,823 cr, profit Rs 222 cr, ~91% from per-minute consultations, ads ~45% of revenue.
- AI: AstroSage AI astrologers ~Rs 91 cr in Jan-Nov 2026 (>half of revenue). KundliGPT / AstroSure fully AI.
- Gap: no serious Marathi-first, research-grade, positive kundli app (Marathi apps are panchang/calendars).
- Tech: compute in-house; Swiss Ephemeris Professional Licence CHF 700 (6 yrs); pyswisseph and PyJHora are AGPL (PyJHora = test oracle only); JPL DE440 + Skyfield public-domain path; validate ~200 charts vs Jagannatha Hora; Bombay Time to 1955 and War Time 1942-45.
- AI layer: LLM narrates computed JSON only; Marathi glossary + human review; ~Rs 9-10 per full report (large model) or < Rs 0.5 (small).
- Money: free chart -> Rs 199-499 report -> topic reports Rs 299-999 -> subscription Rs 99-199/mo -> expert-reviewed Rs 999+.
- Legal: DPDP rules full from ~May 2027; CCPA misleading claims; Drugs & Magic Remedies Act; Maharashtra anti-superstition Act 2013 (no fear, no miracle/cure claims); GST 18%, TCS 0.5% if marketplace; Apple 4.3(b) saturated category; Play Billing / India alternative billing.
- Roadmap: prep (m1) -> calc core + validation (m2-4) -> MVP web+Android (m5-6) -> AI + topic reports (m7-9) -> expansion (m10-12).

## Open items to verify
- Does the Swiss Ephemeris licence cover the pyswisseph binding?
- Sakal Marathi font embedding licence for commercial PDFs.
- Copyright status of BPHS translations for the rule base.

## Cost update (22 Dec 2026)
- AI per report (15k in / 8-15k out, $1~Rs 88): Opus 5.5 ($4/$20 per MTok) Rs 20-31, batch Rs 10-16; Sonnet 5.5 ($2/$10) Rs 10-16, batch Rs 5-8. Mixed Opus+Sonnet ~Rs 15-20. Source: platform.claude.com pricing.
- VPS: start Hostinger KVM 2 (2 vCPU, 8 GB RAM, 100 GB NVMe) Rs 779-799/mo intro, ~Rs 1,199 renewal; scale to KVM 4 (4 vCPU, 16 GB, 200 GB) ~Rs 1,099/mo. Keep separate from other projects (DPDP).
- Other: Swiss Ephemeris CHF 700 one-time; Google Play $25 one-time; Apple $99/yr; domain ~Rs 800-1,200/yr; SSL free; Play fee 15% (alt billing ~11%).
- Year-1 fixed (ex-AI): ~Rs 88,000-90,000; then ~Rs 12,000-15,000/yr + AI per report.
