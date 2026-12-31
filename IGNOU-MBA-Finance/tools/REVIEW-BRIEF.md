# Review and audit brief — IGNOU MBA study notes (Sem 1–2)

Reader: a Marathi-speaking working student with weak English, writing the exam in English.
The student said: "Fully review and audit the notes. Make the layout simple-worded and attractive. Give the *logical* Marathi
meaning of terms in brackets. Do NOT give the translated meaning; give the meaning that comes out of the subject."
Visual design is done by the builder. Your job is the words, the facts and the Marathi.

You own ONE file: scratchpad/rev/<CODE>/<part>.md (part A or B of the subject). Edit it in place. `<part>.orig.md` is the untouched
original (never edit). SCR = /tmp/claude-0/s/384638282085/scratchpad

## Job 1 — Audit facts (read the whole file, in chunks)
Sources: book text SCR/text/<CODE>/Block-*.txt; question papers SCR/text/<CODE>/QP_*.txt (some are OCR); solved papers in
/home/user/Nse_Option_Chain/IGNOU-MBA-Finance/Semester-*/<CODE>*/Question-Papers/.
- Every topic/section of the book unit is covered? (compare the book's section headings) Add a short section if something real is missing.
- Definitions, lists, classifications, names, dates, laws, formulas: right? Check doubtful ones against the book.
- Every numerical: recompute with python, not by eye. Totals in tables too.
- Every "Asked in" exam reference: check against the QP text files (write a small script/grep). Wrong or doubtful → fix or remove.
- Real-world data/claims without a source, or stale: fix, mark as hypothetical, or remove. Do not add new facts you are not sure of.
- Books' own errors that the notes copied: correct.
Do not "fix" what is already right. Log each real error in the audit log (below).

## Job 2 — Marathi brackets: subject meaning, not translation
Workflow: `python3 SCR/tools/gloss.py list <file> > SCR/rev/<CODE>/<part>.rows.tsv`, read ALL rows, write `<part>.new.tsv` with
`id<TAB>new Marathi` ONLY for rows that need change (`-` removes the bracket), then `gloss.py apply <file> <part>.new.tsv` once.
Do this BEFORE Job 3 (ids depend on the text). Judge every row by one test:
**"If the student reads only this bracket, does the student understand what the term means IN THIS SUBJECT?"**
If it is only the Marathi dictionary word for the English word, it fails. Examples:
| Term | ✗ translated | ✓ meaning in the subject |
|---|---|---|
| Investment decision | गुंतवणूक निर्णय | कोणत्या मालमत्तेत पैसा लावायचा हे ठरवणे |
| Liquidity | तरलता | गरज पडताच लगेच रोख मिळण्याची सोय |
| Cost of capital | भांडवलाचा खर्च | पैसा वापरण्यासाठी द्यावा लागणारा किमान मोबदला |
| Unity of command | आदेशाची एकता | एका कर्मचाऱ्याला एकच वरिष्ठ आदेश देणार |
| Decentralisation | विकेंद्रीकरण | निर्णयाचा अधिकार खालच्या पातळीपर्यंत देणे |
| Consideration (law) | विचार / मोबदला | कराराच्या बदल्यात मिळणारी किंमत |
| Elasticity of demand | मागणीची लवचिकता | किंमत बदलली की मागणी किती बदलते |
| Job enrichment | कार्य समृद्धी | कामात जबाबदारी व निर्णयाची संधी वाढवणे |
Rules:
- Natural, simple spoken-level Marathi, correct grammar and spelling; ideally 3–8 words. No Sanskrit-heavy textbook words, no
  Hindi words, no English words in Devanagari (मॅनेजर→व्यवस्थापक, ऑर्डर→आदेश, मीटिंग→बैठक, टीम→गट, ऑफिस→कार्यालय) unless truly
  the everyday word (बँक, कंपनी, शेअर, चेक).
- A Marathi word everyone uses (नफा, कर्ज, मागणी, पगार) may stay as is. A well-known commerce term may be kept WITH the meaning:
  Depreciation (घसारा — वापरामुळे दरवर्षी घटणारी किंमत).
- Remove (`-`) brackets on easy words (example, answer, table, branch, five units, important), on names, and repeats of the same term
  within a unit after the first explanation. Fewer, better brackets.
- Headings (kind H): short meaning of what the section teaches, 3–8 words, e.g. "Financial decisions (पैसा कुठे लावायचा, कुठून आणायचा,
  नफा कसा वाटायचा)". Keep the fixed ones as they are: मुख्य कल्पना, उदाहरण, परीक्षेत महत्त्व, ५ ओळींत उजळणी.
- Mindmap (M) and diagram (D): at most 5 words; remove if the English is easy or it is explained in the text.
- Kind C (whole cell of a "मराठी अर्थ" column): give the real meaning; keep the standard term first if it is a known commerce word,
  then ` — meaning`. The student may need the standard term.
- For cross-subject terms use SCR/rev/CORE-GLOSSARY.tsv wording (adapt grammar if the context needs it).
- NEVER bracket inside the English in a way that breaks a sentence, and do not put ( ) or " inside a bracket.
Also read the green boxes: rewrite any that merely translate the English, sound mechanical, contain needless English/Hindi words, or
whose everyday example does not match the concept. Good ones stay.

## Job 3 — Simple words, attractive to read
- Under every numbered content h3 (all except "1. Key idea", Example, Exam importance, 5-line revision, key-terms table) add directly below the
  heading: a line `> **In short:** <one plain English sentence, max 20 words, that the student could write in the exam>` with blank lines around.
- Paragraphs over ~75 words: split, or turn a hidden list ("first… second… third…") into a numbered list. Keep the content.
- Hard sentences/words → simple ones (max ~20 words a sentence). Explain a hard term the first time. Exam terms stay in English.
- Use `> **Exam tip:** …` for at most 1–2 really useful tips per unit, `> **Remember:** …` or `> **Caution:** …` rarely.
- Repeated hidden comparisons → a small table. Do not add padding, do not shrink the coverage, no new h1/h2, keep all heading text,
  numbering, [§..] references, 📘 lines and fenced blocks. Bold at most 1–2 terms per paragraph; no HTML tags; no tables wider than 9 columns.
- A nested/empty/ugly table, broken markdown, wrong figure caption, duplicated text: fix.

Do bulk edits with python scripts holding (old, new) pairs, asserting each old text occurs exactly once. Do not rewrite the whole file from
memory. Work unit by unit.

## Finish
1. `python3 SCR/tools/gloss.py check <file>` → clean (justify leftovers).
2. Compare with the original: same `## ` headings, same number of fences, no lost sections (`diff <(grep '^##' orig) <(grep '^##' new)` shows only bracket changes).
3. Build once: `cd SCR/rev/<CODE> && python3 SCR/tools/notes2html.py <part>.md SCR/rev/<CODE>/<part>.html SCR/rev/<CODE>/<part>.pdf` → output to SCR/rev/<CODE>/<part>.html / .pdf; fix mermaid errors.
   Look at 3–4 pages at `pdftoppm -r 60`. Four agents share 4 CPUs: build only once or twice.
4. Write SCR/rev/<CODE>/<part>.audit.tsv, one line per real error corrected: `Unit<TAB>type (fact|number|exam-ref|coverage|stale|marathi|language|format)<TAB>was<TAB>now`
   (for marathi/language log only wrong or misleading ones, not every improvement).
Do not commit, do not touch the repo or other agents' files. Final report under 200 words: counts (brackets changed/removed, In short added,
errors by type), the 5 most important corrections, anything you could not verify.

## Lessons from the pilots
- Sub-lists need a 4-space indent (2–3 spaces collapse in the builder).
- gloss.py does not list Marathi inside mermaid labels without ( ) (e.g. after <br/>): fix those by hand. Never empty a mindmap/diagram node label.
- One id covers all repeats of the same term+bracket; remove later repeats by hand/script if they clutter.
- "unknown ids" for table cells that were already changed as kind C are harmless. `-` does nothing for kind C.
- `check` false alarms: key-terms sections and bullet lists.
- Never claim "almost every paper": give real counts from the QP files. Keep ₹ (not Rs) in the notes.
- A Marathi box can state the opposite of the English or a wrong number: check its logic and figures too.

## Student's decisions (approved after the pilots)
- Style of the two pilots is approved. Models to imitate: SCR/rev/MMPC-001/A.md (theory), SCR/rev/MMPC-014/A.md (numerical).
- Green boxes and brackets: WRITTEN but simple Marathi everywhere (करणे, माणसे, यंत्रे, सगळे, असे, होते), not colloquial forms
  (करणं, माणसं, यंत्रं, सगळं, असं, होतं). Convert existing colloquial boxes; keep quotes of speech natural.
- Semester 1 subjects (MMPC-001…007) have no book references. Add `*📘 IGNOU reference: <CODE>, Block N "<title>", Unit N "<title>" — sections N.1–N.k*`
  directly under each `## Unit` heading and `[§N.x]` at the end of each content h3 (after the Marathi bracket), honestly from the book text; skip where none exists.
- Facts you correct against the book from general knowledge, or update: list them in SCR/rev/<CODE>/<part>.verify.txt (one per line) so they can be web-checked.
