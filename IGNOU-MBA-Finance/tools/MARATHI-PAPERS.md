# Task: add Marathi help to solved IGNOU MBA papers (student is Marathi-speaking, weak in English)
Model to copy (approved by the student — read it first):
/home/user/Nse_Option_Chain/IGNOU-MBA-Finance/Semester-1/MMPC-001 Management Functions and Organisational Processes/Question-Papers/MMPC-001-Solved-June-2026.md

Edit each assigned .md in place. Do NOT rewrite/shorten English answers, facts, numbers, diagrams' meaning, or Source lines.
1. Top: after the title/instructions block, add (separated from any previous quote box by a line `<!-- -->`):
   `> **मराठीत समजून घ्या:** प्रत्येक उत्तराखाली हिरव्या चौकटीत मराठी स्पष्टीकरण दिले आहे. उत्तर इंग्रजीतच लिहायचे आहे; मराठी फक्त समजण्यासाठी.`
2. Marathi meaning in brackets after important concepts the first time they appear in each answer (10–25 per answer).
   LOGICAL, not mechanical: natural Marathi as in Marathi-medium commerce books; standard term if one exists
   (घसारा, ताळेबंद, नफा-तोटा पत्रक, मागणीची लवचिकता, भांडवल अंदाजपत्रक) plus a 2–4 word hint if unclear.
   Never transliterate English as a "meaning", never word-for-word calques; no brackets on easy words or on names.
3. After EVERY answer (after its Conclusion, before its Source line): a green box, 4–7 lines of natural spoken Marathi
   explaining the whole answer simply with an everyday example (दुकान, शेती, घर, बँक, कार्यालय), then a line
   `**परीक्षेत लिहिताना:**` with 2–3 points. Must start exactly `> **मराठीत समजून घ्या:**`; every line of the box starts with `> `.
   For numerical answers, explain in Marathi what each step does and why. Avoid Hindi words and needless English loanwords.
   Box following another quote box: separate with `<!-- -->` line so they do not merge.
4. Optional: short Marathi on key diagram labels where it fits (keep labels in double quotes).
Bold: do not add new bold except the box label and "परीक्षेत लिहिताना:".
Then rebuild the PDF (same name .pdf) — run from /home/user/Nse_Option_Chain/IGNOU-MBA-Finance:
python3 -I /tmp/claude-0/s/384638282085/scratchpad/tools/md2pdf.py "<path>.md" "<path>.pdf" "<CODE> June 2026"
Check 2 pages visually (pdftoppm -r 60 -f N -l N -png <pdf> /tmp/claude-0/s/384638282085/scratchpad/mr/<CODE>p, then Read the png).
Do not commit. Report per file: boxes added, page count.
