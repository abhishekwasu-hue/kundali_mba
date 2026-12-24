INDEPENDENT REVIEW of all work so far (Phase 1 + M0–M5, and M6 as far as built). Work non-stop; log questions with a provisional default in docs/OPEN_QUESTIONS.md. Follow Section 0A (minimum tokens).

Goal: a full, independent review of everything built — user interface, coding logic, astrology calculations, report text, PDFs and their layout, money paths, security, privacy and languages — by agents that did not build it, using the dummy data below. Pause M6 feature work until the review report is written; fixes come after.

1. Reviewers (fresh context each; at most 5 running at once; they get only the code on main, the contracts in docs/modules/, docs/KUNDLI_RULES.md, the style guides and this prompt):
   a) Astrology-calculation reviewer: positions, lagna, nakshatra/pada, vargas, dasha (all levels), Ashtakavarga, Shadbala, yogas, transits and timeline, focus-planet ranking, panchang, matching, muhurta, varshaphal. Compare against the pyswisseph/PyJHora test oracle and the answer key in item 4.
   b) Report and PDF reviewer: every report section in Marathi, Hindi and English; PDF layout (page breaks, tables, fonts, Devanagari rendering, cut-off or overlapping text, empty sections, headers/footers, charts drawn correctly); report text matches the computed findings; KUNDLI_RULES (benefit first, reason in brackets, positive, no fear wording, no medical/legal/financial instructions).
   c) UI/UX reviewer: every screen of the web app and the Android build at widths 1280, 390 and 360, light and dark; overflow, contrast, cut-off text, tap targets, empty states, loading and error states, language switch, font scaling to 130%, screen-reader labels; the full user flow and the astrologer flow end to end.
   d) Code and security reviewer: architecture vs contracts, dead code, error handling, input validation, auth and permissions, rate limits, secrets, dependency audit, OWASP top 10, logs without personal data, data export/delete, consent records.
   e) Money-path reviewer: wallet ledger, webhooks, idempotency, session billing, refunds, payouts, invoices, tax settings, reconciliation, BillingRouter per platform (gateway test mode only), and that every money feature is off by flag.

2. Dummy data (fictional people; create them as test users and profiles):
   - Rohan Deshpande, male, 15-08-1990, 10:30, Pune (18.5204 N, 73.8567 E, IST). Software engineer, 9 hours/day, goal: start own business. Language: Marathi.
     Questions: "माझ्या करिअरमध्ये पुढील दोन वर्षांत काय बदल होईल?", "मी स्वतःचा व्यवसाय कधी सुरू करावा?", "पैशांची बचत कशी वाढवू?"
   - Meera Kulkarni, female, 26-01-1995, 05:45, Nagpur (21.1458 N, 79.0882 E, IST). Teacher, 7 hours/day, goal: higher studies. Language: Hindi.
     Questions: "मेरी पढ़ाई के लिए अगला साल कैसा रहेगा?", "शादी के लिए अच्छा समय कब है?"
   - Arjun Patil, male, 02-11-1978, 22:15, Nashik (19.9975 N, 73.7898 E, IST). Businessman, 10 hours/day, goal: expand to a second city. Language: English.
     Questions: "Is the coming year good for expanding my business?", "How should I manage stress and health routine?", "Which months are best for big decisions?"
   - Sara Khan, female, 11-03-2001, 23:58, London (51.5074 N, 0.1278 W, UTC+0). Student. Language: English. Purpose: time-zone and near-midnight edge case.
     Question: "What should I focus on in my studies?"
   - Edge cases: Rohan's profile with birth time unknown; a profile with an invalid place and an impossible date (31-02-2000) — the form must reject them clearly.
   - Matching: Rohan + Meera (Guna Milan, Manglik, report and PDF).
   - Muhurta: griha pravesh in Pune for the next 60 days. Panchang: today, Pune and London.
   - Astrologer flow: a dummy astrologer "Pt. Demo Joshi" — apply, test, approve, go online, receive Rohan's chat request (money off: use the test/demo mode), session summary, review, dispute.

3. For each dummy profile produce: the full kundli report in its language (screen + PDF), answers to its questions, daily/monthly horoscope, transits section; then the matching report. Save all outputs to docs/review/independent/<name>/ (PDF + Markdown + screenshots at 1280 and 390).

4. Answer key (give it to reviewer (a) only after it has written its own values; any mismatch beyond 1 arc-minute for lagna/Moon, or a different sign, nakshatra, pada or dasha, is a defect):
   - Rohan: lagna Virgo 27°18′; Moon Taurus 18°55′, Rohini pada 3; Sun Cancer 28°23′; dasha on 24-12-2026 Jupiter–Venus. Note: lagna near the sign border — check the birth-time sensitivity note in the report.
   - Meera: lagna Sagittarius 23°17′; Moon Scorpio 5°23′, Anuradha pada 1; Sun Capricorn 11°46′; dasha on 24-12-2026 Mercury–Saturn.
   - Arjun: lagna Gemini 20°36′; Moon Scorpio 10°22′, Anuradha pada 3; Sun Libra 16°20′; dasha on 24-12-2026 Venus–Saturn.
   - Sara: lagna Scorpio 1°39′; Moon Virgo 28°38′, Chitra pada 2; Sun Aquarius 27°36′; dasha on 24-12-2026 Jupiter–Saturn. Note: lagna and Moon near sign borders.
   (Lahiri ayanamsa, whole-sign houses, Vimshottari with a 365.25-day year.)

5. Review report: docs/review/INDEPENDENT_REVIEW.md with
   - a summary table: area, items checked, pass, defects (critical / major / minor);
   - every defect with: ID, area, screen or file and line, steps to reproduce, expected vs actual, screenshot path, severity;
   - the answer-key comparison table;
   - a list of what could not be tested and why (real gateway, real phone calls, VPS).
   Do not fix anything during the review except crashes that block the review itself (log them too).

6. After the report: fix all critical and major defects, add a regression test for each, rerun the affected reviewers, update the report with "fixed in <commit>", open one PR "Independent review fixes", merge it when CI is green, then resume M6.

7. Report to the owner: the summary table, counts of defects found and fixed, the review folder path, and the PR link.
