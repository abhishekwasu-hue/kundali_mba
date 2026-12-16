# Style guide: upgrade IGNOU MBA solved papers into "live", examiner-friendly answers

The student wants every answer to feel original and alive, not copied from the book:
simple language, a clear layout, charts / flowcharts / diagrams, some real data, and a proper conclusion.

You are REWRITING an existing solved-paper Markdown file in place (same path, same file name).
Keep its header block and the `Source:` line of every answer. Keep every question (all OR
alternatives, all short notes, all case parts). Keep the substance and facts that are correct.

## Template for every long answer (aim ~450–650 words; short notes ~200–250)

1. `### Introduction` — 2–4 plain sentences: what the topic is and why it matters. A one-line
   definition in **bold** is good.
2. **Body** — headings that follow the question's own wording (so the examiner can tick each part).
   - Simple language: short sentences (mostly < 20 words), everyday words, explain jargon once.
     Write the way a good student writes, not the way a textbook reads.
   - Points as numbered/bulleted lists with a **bold keyword** + one or two lines of explanation.
3. **At least ONE visual per long answer** (two if the question is broad), chosen to fit:
   - Process / steps / cycle → Mermaid `flowchart LR` or `TD`
   - Classification / types → Mermaid flowchart tree (topic at top, branches below) or `mindmap`
   - Comparison (A vs B) → Markdown table
   - Evolution / history → Mermaid `timeline`
   - Shares / composition → Mermaid `pie`
   - 2×2 frameworks (BCG, Ansoff, Johari, SWOT) → Markdown table grid (or `quadrantChart`)
   - Numericals → tables of working + the formula in a box (blockquote)
   Put a one-line italic caption under each visual: `*Figure: … (draw this as a simple box diagram in the exam)*`.
   Mermaid rules (must render on GitHub): use only `flowchart`, `mindmap`, `timeline`, `pie`,
   `quadrantChart`; keep node labels short; wrap labels with spaces/punctuation in quotes,
   e.g. `A["Planning (sets goals)"]`; no parentheses/colons outside quotes; no HTML.
4. **"Real-world example / data" box** — a blockquote starting `> **Example:**` or `> **Data point:**`
   with a concrete Indian (or well-known global) example. Use data ONLY if it is well established
   and you are confident it is correct; always give the year and the source body
   (e.g. "RBI, 2024", "Economic Survey 2024-25", "company annual report FY24"). Prefer rounded
   figures ("about", "over"). If not sure of a number, use an example without numbers, or an
   illustration clearly labelled *hypothetical*. NEVER invent statistics presented as real.
5. `### Conclusion` — 2–4 sentences that sum up and give a balanced/forward-looking view.
   Every long answer must have one. Short notes end with a one-line takeaway.
6. Keep the existing `Source: Block X, Unit Y …` line at the end of the answer.

## Other rules
- Originality: do not reproduce sentences from the IGNOU book; paraphrase in simple words.
- Numericals: keep the verified working and results unchanged (re-check with python if you touch
  any number). Present working in tables, then a clear final answer line.
- Keep notes already in the file about book errors / outdated data / misprints.
- Don't touch PDFs, don't run git. Read the existing file fully before rewriting it.
- After writing, self-check: every long answer has Introduction, ≥1 visual, an example/data box,
  Conclusion and Source; every Mermaid block uses an allowed type and quoted labels.

## Highlighting (student's standing rule — UPDATED)
- Minimal: bold only 1–2 truly key terms per paragraph (shown as a light tint in the PDF; the tool drops extra bold).
  Do not bold labels, names, dates or whole phrases.
- PDF: dark background, Times New Roman (Liberation Serif) 13 pt, justified text, Marathi font same size as English.

## Marathi help (student's standing rule)
Follow /tmp/claude-0/s/384638282085/scratchpad/MR-PAPERS.md points 1–4 (top note, logical Marathi meanings in
brackets, green `> **मराठीत समजून घ्या:**` box with `**परीक्षेत लिहिताना:**` after every answer).
