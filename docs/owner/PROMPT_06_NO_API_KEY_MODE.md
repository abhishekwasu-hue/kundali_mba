CHANGE ORDER 4 — full kundli reports without any API key (work non-stop; log questions with a provisional default in docs/OPEN_QUESTIONS.md and continue)

Goal: the app must produce a complete, high-quality kundli report in Marathi, Hindi and English with NO API key configured. The rule-based narrator is the primary product path, not a fallback. The LLM narrator stays optional: when a key is present it may only polish wording of the same findings; it never adds findings.

1. Mode switch: `NARRATOR_MODE = rules | llm` in config. Default `rules`. If `llm` is set but the key is missing or the call fails, use `rules` silently and log it. No page, button or report may show an error or empty section because the key is missing.

2. Interpretation library (data, not code): `content/interpretations/{mr,hi,en}/` as YAML, one entry per finding type, keyed by the engine's finding IDs:
   - planet in house (9 × 12), planet in sign (9 × 12), house lord in house (12 × 12);
   - dignity (exalted, own, friend, neutral, enemy, debilitated, neecha-bhanga), combust, retrograde;
   - every yoga the engine detects;
   - Mahadasha and Antardasha lord meanings by the lord's house lordship and placement;
   - transit of each planet through each house from lagna and from Moon, with BAV high / medium / low variants;
   - SAV strength bands per house;
   - the user's stated work, hours and karma inputs (how the finding applies to that work).
   Each entry: 3–5 sentence variants per strength band (strong / medium / weak), written benefit first with the reason in brackets, positive and action-based per docs/KUNDLI_RULES.md. Write original text from classical principles (BPHS, Phaladeepika, Saravali as sources of meaning); do not copy any modern translation or commentary. Record the source principle for each entry in a `basis` field.

3. Composer: build each report section by selecting entries for the native's findings, ordered by the same importance scores (focus planets first). Pick variants deterministically from a seed of the chart ID so the same chart always gives the same text and two charts do not read identically. Join with connective phrases from a per-language connectives file. Never repeat the same sentence twice in one report.

4. Combination rules: where two findings point the same way or conflict (e.g. good dasha lord placed weakly, strong house with a weak lord), use combination templates that state the net result and what to do, so the report never reads as a list of disconnected lines.

5. User questions without a key: classify the question by keyword lists per language into topics (career, money, trading/investing, education, marriage/partners, children, home, health routine, travel, spiritual practice, timing). For the topic, answer from the computed findings of the relevant houses, their lords, karakas, running dasha and current transits, using the library, at least 150 words, with dated windows from the timeline and practical steps. If no topic matches, show the closest two topics as choices. Store the question and the answer.

6. Validator: run the same validator on rules-mode output (dates, degrees, signs, lengths, banned words, no fear wording).

7. Quality bar: rules-mode reports for the 9 samples must meet every length rule of Change Order 3 and the language rules. Add a test that fails if any section is empty, below its length minimum, or contains a placeholder or a missing-key string.

8. Tests and review: unit tests for composer determinism, no repeated sentences, question classification (at least 10 sample questions per language), and rules-mode end to end without any key in the environment. Regenerate the 9 samples in all 3 languages in rules mode and put them in docs/review/ as Markdown and PDF.

9. Update docs/PROGRESS.md and report: library entry counts per language, test counts, and anything left in OPEN_QUESTIONS.
