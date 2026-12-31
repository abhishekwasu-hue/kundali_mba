# Brief — improve the solved question papers (IGNOU MBA, Semester 1–2)

Reader: a Marathi-speaking working student with weak English who writes the exam in English, by hand, 3 hours.
The study notes were just audited and rewritten; the student asked for the solved papers to be improved "on the same lines".
SCR = /tmp/claude-0/s/384638282085/scratchpad · REPO = /home/user/Nse_Option_Chain/IGNOU-MBA-Finance

First read SCR/REVIEW-BRIEF.md **Job 2 (Marathi brackets)** and its last two sections: the same Marathi rules apply here.
Files: you edit SCR/pap/<CODE>/<Month-Year>.md in place (`.orig.md` = untouched copy, never edit). Do not touch the repo or other agents' files.

## Sources, in this order
1. The audited notes `REPO/Semester-*/<CODE>*/Notes/<CODE>-Notes.md` — facts, definitions, numbers, Marathi meanings and book § numbers must agree with them.
   Grep the unit you need; do not read the whole file. `SCR/rev/<CODE>/A.audit.tsv` and `B.audit.tsv` list errors found in the notes:
   the papers usually contain the same errors. Correct them here too.
2. Question papers `SCR/text/<CODE>/QP_*.txt` (some OCR). The question wording, sub-parts, marks, "attempt any N" and all data must match the paper.
3. Book text `SCR/text/<CODE>/Block-*.txt`.
Never invent statistics or cases. Unsure of a real-world fact → drop it or make a labelled *(hypothetical)* example. Updates not in the book: one line, marked "(not in the IGNOU book — addition)"; the book's position is the exam answer.

## Required form of a paper (exact strings matter: the PDF builder reads them)
```
# MMPC-0XX: <Subject name> — Solved Paper, <Month Year>

*<one line: 3 hours · 100 marks · attempt any five of eight · weightage 70% — from the real paper>*

## Paper at a glance (या पेपरमध्ये काय विचारले)
| Q | Topic | Unit | Type | Asked in how many papers |     <- one row per question/part; Type = Theory / Numerical / Case / Short notes
|---|...                                                      <- last column: real count by checking all QP files, e.g. "5 of 9"
> **परीक्षेत लिहिताना:** 2–4 lines in simple written Marathi: how to choose the questions in THIS paper, time per answer (must total 180 minutes).

## Q1. <question exactly as in the paper> (<Marathi: what the question really asks, 4–10 words>) [20 marks]

> **In short:** <the whole answer in 1–2 plain English sentences, max 35 words>

### Introduction
### <headings that follow the question's own words> (<short Marathi meaning>)
...
### Example          <- or a blockquote starting `> **Example:**`
### Conclusion

> **मराठीत समजून घ्या:** ...

> **परीक्षेत लिहिताना:** ...

*📘 Source: Block N, Unit N "<title>" — §N.x–N.y*
```
- `[20 marks]` at the end of every Q heading (real marks). Long case text/data: put it after the heading as `**The case (as given in the paper):**` text or a table, not in the heading; heading then = short form of the question.
- Sub-parts (a), (b) and short notes: h3 `### (a) <title> (<Marathi>)`, with h4 below. One green box + one परीक्षेत लिहिताना box per QUESTION is enough
  (for long separate parts a short green box per part is fine). Keep all alternatives and all sub-parts. Keep question order and numbers.
- No `---` lines, no HTML except `<!-- -->` between two neighbouring quote boxes (needs blank lines around it).

## Content of an answer
- What a good student can write in about 35 minutes for 20 marks: **600–850 English words** (15 marks: 450–650; a 10-mark part: 300–420; 5–6 marks: 150–220), plus diagram/table.
  Shorter old answers: extend from the notes. Longer: tighten. Answer every word of the question (define / explain / distinguish / examples).
- Simple English: sentences mostly under 18 words, everyday words, a hard term explained once. Not the book's sentences.
- Points as numbered/bulleted lists: **keyword** + one or two full, simple sentences (not bare word lists).
- At least one exam-drawable visual per long answer: mermaid `flowchart TD/LR` (≤ 9 boxes, labels ≤ 5 words, quoted), `timeline`, or a comparison table. Caption line
  `*Figure: … (draw this in the exam)*` / `*Table: …*`. For a numerical: working tables, formula, final-answer line; `graph` shapes only if useful. A pie only for real shares.
- One example: Indian, real only if well established (else hypothetical, labelled), tied to the concept.
- Conclusion 2–3 sentences. No promises of marks.
- Bold: at most 1–2 terms per paragraph/item. Numbers in Indian format with ₹.
- **Numericals: recompute every figure with python** (also totals, balance sheets, ratios). Show formula → substitution → answer, step by step, so the student can repeat it.
- The same question in another paper of this subject: same facts and same structure (small rewording is fine).
## Marathi
- Brackets: meaning in the subject, 8–18 per long answer, first occurrence only; no dictionary translation; none on easy words or names. Use the notes' wording.
- Green box `> **मराठीत समजून घ्या:**` 3–6 lines (50–90 words), simple WRITTEN Marathi (करणे, माणसे, असते), explains the idea with one everyday example (दुकान, शेती, घर, बँक).
  Not a translation or a list of the English points. No needless English/Hindi words, no English in Devanagari (मॅनेजर → व्यवस्थापक).
- `> **परीक्षेत लिहिताना:**` 2–3 short concrete points: what to draw, which names/figures not to forget, the common mistake. In Marathi.
- Quotation inside blockquote: every line begins with `> `.

## Working method
Papers already in the newer style (they have mermaid blocks) need restructuring to this form, better Marathi, corrected facts — keep what is good. Older ones need a fuller rewrite.
Write each paper with the Write tool or python, question by question. Then for EACH paper:
1. `python3 SCR/tools/papercheck.py SCR/pap/<CODE>/<Month-Year>.md` → fix everything it lists (justify leftovers).
2. Build: `cd SCR/pap/<CODE> && python3 SCR/tools/notes2html.py <Month-Year>.md /dev/null <Month-Year>.pdf` ; look at 2 pages of one or two papers (`pdftoppm -r 60 -png -f N -l N`). Fix mermaid errors. Build only when a paper is finished; other agents share the 4 CPUs.
3. Append real errors corrected (facts, numbers, wrong/missing question parts, wrong exam counts, stale law; NOT style changes) to `SCR/pap/<CODE>/<part>.audit.tsv`:
   `<Month-Year> Q<n><TAB>type (fact|number|question|coverage|stale|marathi)<TAB>was<TAB>now`.
4. Facts changed from general knowledge → `SCR/pap/<CODE>/<part>.verify.txt`.
Do the work yourself, do not spawn agents, do not commit. Final report under 150 words: papers done, errors by type, the 5 most important corrections, anything unverified.
## Lessons from the two approved pilots — imitate them: SCR/pap/MMPC-002/June-2025.md (theory), SCR/pap/MMPC-004/June-2025.md (numerical)
- Length: aim 650–750 English words for a 20-mark theory answer.
- Diagram labels in English (the student redraws them). The builder turns a simple chain `A --> B --> C` into a compact row of numbered boxes and one root with
  3–8 leaves into a compact tree, so prefer these two shapes; other shapes are drawn by mermaid (keep them small; LR may come out vertical).
- Numericals: tables `Step | Formula | Substitution | Answer`, not bulleted "= …" lines; end with `**Final answer:**`.
- Time plan in "Paper at a glance": same plan as in this subject's notes (exam section / last-day tips); if none: 5 min to choose + 5 × 35 min = 180.
- "Asked in how many papers": count over ALL QP files of the subject, each topic once per paper; same denominator in every paper of the subject.
- Exact quotations with an author's name only if the book or notes have them. No unsourced claims about named companies.
- Your 3–4 papers share many topics: write the facts of a topic once, reuse them, but fit each answer to its own question wording.
