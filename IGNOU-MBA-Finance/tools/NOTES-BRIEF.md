# Notes brief v2 (FINAL rules) — IGNOU MBA (Financial Management) descriptive study notes

Reader: a Marathi-speaking working student whose English is weak. The student approved MMPC-001 notes in this style.
Reference example of the approved style (read ~150 lines of it first to copy the format and tone):
/home/user/Nse_Option_Chain/IGNOU-MBA-Finance/Semester-1/MMPC-001 Management Functions and Organisational Processes/Notes/MMPC-001-Notes.md

## Sources (read; never copy sentences)
- Book text: /tmp/claude-0/s/384638282085/scratchpad/text/<CODE>/Block-*.txt
- Past papers: /tmp/claude-0/s/384638282085/scratchpad/text/<CODE>/QP_*.txt (Dec 2021 → Jun 2026)
- Solved answers: /home/user/Nse_Option_Chain/IGNOU-MBA-Finance/Semester-*/<CODE>*/Question-Papers/<CODE>-Solved-<Month>-<Year>.md
  (none exist for Dec 2021 and Jun 2022)

## Writing
- DESCRIPTIVE: explain every topic of the book unit in full flowing paragraphs (4–8 sentences): what it is, why it
  matters, how it works, a small example, merits/limits. List items get 1–3 explanatory sentences. Cover ALL topics.
  No page limit — quality first. Simple English, short sentences, explain hard words.
- Numerical subjects (accounting, costing, statistics, finance): for every formula/technique give the formula,
  meaning of each symbol, and at least one fully WORKED numerical example step by step (check the arithmetic twice;
  use a markdown table for working). Show the format of statements (e.g. P&L, cost sheet) as tables.
- Correct book errors silently in the notes where certain (and mention in your report). Never invent statistics;
  real data needs year + source; otherwise label "Example (hypothetical):".
- Highlight: bold only 1–2 truly key terms per paragraph. Do not bold labels, names, dates, whole phrases
  (use *italic* for run-in labels like *Merits.*).

## Marathi (logical, not mechanical)
- After important concepts give a Marathi meaning in brackets that helps UNDERSTAND the idea — natural Marathi as in
  Marathi-medium commerce books. Standard term if one exists (नियोजन, विकेंद्रीकरण, घसारा, ताळेबंद), plus a 2–4 word
  hint if unclear. Never transliterate English as a "meaning" (हॉथॉर्न परिणाम ✗), never word-for-word calques
  (Grapevine = द्राक्षवेल ✗ → अनौपचारिक कुजबुज / अफवांचे जाळे ✓). No brackets on easy words or names of people/places/firms.
- After every content h3 (and after Example): green box, 4–6 lines of natural spoken Marathi (like a teacher in
  Pune/Nashik), with an everyday example (दुकान, शेती, घर, बँक, कार्यालय). Avoid Hindi words and needless English
  loanwords (मॅनेजर→व्यवस्थापक, ऑफिस→कार्यालय, मीटिंग→बैठक, बॉस→वरिष्ठ). Must start exactly:
  `> **मराठीत समजून घ्या:**`

## Structure (exact heading levels; NO h1 in your part)
```
## Block N — <Block title> (<Marathi>)
2–3 line intro naming its units.

## Unit N — <Title> (<Marathi>)
```markmap
# <Unit title (मराठी)>
## branch (मराठी)
### sub-point
```                       (15–30 nodes)
### 1. Key idea in one paragraph (मुख्य कल्पना)
### 2..k. one h3 per main topic of the unit (use #### for sub-topics)
   - a definitions table per unit: Term | Simple meaning | मराठी अर्थ
   - ≥1 mermaid diagram per unit (flowchart TD / mindmap / timeline / pie). Every node label in "double quotes",
     ≤ 9 nodes, no & in labels. Caption after it: *Figure: ... (draw this in the exam)*
### Example (उदाहरण)     — Indian real or hypothetical, in a > blockquote
### ⭐ Exam importance (परीक्षेत महत्त्व)
   table Question (short) | Asked in (e.g. Jun 2024 Q2) — found by honestly reading the QP files;
   then lines "Solved answer: see <CODE>-Solved-June-2024.md Q2"
### 5-line revision (५ ओळींत उजळणी)  — 5 numbered one-line points
```

## Build check
mkdir -p /tmp/claude-0/s/384638282085/scratchpad/nb/<CODE>
python3 -I /tmp/claude-0/s/384638282085/scratchpad/tools/notes2html.py <part.md> /tmp/claude-0/s/384638282085/scratchpad/nb/<CODE>/_<part>.html /tmp/claude-0/s/384638282085/scratchpad/nb/<CODE>/_<part>.pdf
Fix any mermaid failure (read stderr). Render 3–4 pages (pdftoppm -r 60 -f N -l N -png ... into that nb/<CODE>/ folder)
and look at them: diagrams readable, Marathi renders, boxes green. Delete only your own temp files.

## Output
Write only your own part file into /tmp/claude-0/s/384638282085/scratchpad/notes/<CODE>/ (folder may need mkdir -p).
Do not commit. Report: path, pages, units covered, book errors corrected.

## IGNOU book reference (MANDATORY — the IGNOU block is the base text)
- The IGNOU course book is the primary source. Follow the book unit's own section order and cover every section.
- Directly under each `## Unit N — ...` heading (before the markmap) add one line:
  `*📘 IGNOU reference: <CODE>, Block N "<block title>", Unit N "<unit title>" — sections N.1–N.k*`
- At the end of each content h3 heading add the book section number in brackets where one exists, e.g.
  `### 3. Types of Information Systems (माहिती प्रणालीचे प्रकार) [§5.3]`
- Anything not from the book (updates, extra examples) must say "(not in the IGNOU book — addition)".
