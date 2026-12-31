# The AI check of premium reports

The code calculates the chart and writes every report. For premium reports, Claude can read the finished text before
the buyer gets it. Off until the owner switches it on: admin web app, page "AI check".

- **Free kundlis are never sent**, so they never cost anything. Which paid reports are checked is a setting
  (at first the complete and the detailed patrika).
- **The report of a person under 18 is never sent.**
- **Claude does not write the report.** It returns a short list of faults with small repairs. Code checks each repair:
  the same numbers, dates, planets, signs, houses, months and negations, no banned word, about the same length. The
  whole report then passes its usual checks again. A repair that fails is dropped.
- **Contradictions and unsuitable advice are never changed by the model**, only shown to staff, because they show a
  fault in the rules that should be repaired there, for every report.
- **The buyer always gets the report.** No answer, an error, a limit reached or too long a wait: the code's own report
  goes out.

## Which way, and what it costs

| Way | Price | Wait | Notes |
|---|---|---|---|
| `batch` (API) | half | usually within an hour, at most a day | the cheapest; the wait has a limit in the settings |
| `api` | full | minutes | |
| `cli`, Claude Code on the server | the same as `api` | minutes | the same API key; must be installed on the server |

**A personal Claude subscription (Pro, Max) can't be used on the server for customers' reports.** Anthropic's terms ask
for an API key when a product serves other people: <https://code.claude.com/docs/en/legal-and-compliance>. So Claude
Code on the server saves nothing over the API.

The most that one detailed patrika in Marathi can cost (measured on a sample, before the reports were shortened, at
₹85 to the dollar; the real cost is lower):

| Model | at once | in batches |
|---|---|---|
| Haiku 5.5 | ₹2.50 | ₹1.30 |
| Sonnet 5.6 | ₹51 | ₹25 |
| Opus 5.6 | ₹101 | ₹51 |

Start with Haiku in batches. Compare models on a fictional person before changing:

    python -m backend.tools.ai_review_trial --lang mr --model claude-haiku-5-5 --most-inr 10

Two limits hold: rupees for one report and rupees for a month. The most a call can cost is set aside before it is made.

**Free of charge for each report:** `python -m backend.tools.ai_review_trial --lang mr --pack OUT` writes the prompt and
the sentences of a fictional person's report to a folder. The owner can read them in their own Claude, as work on their
own product. A fault repaired in the library this way is repaired in every report, free ones included.

## Switching it on

1. Make an API key in the Claude Console, with a monthly spend limit there too. Put it in the server's `.env` as
   `ANTHROPIC_API_KEY` and restart. Keep `NARRATOR_MODE=rules`: the other value lets Claude reword the free kundlis,
   which costs money for each.
2. Admin, "AI check": choose the way, the model and both limits.
3. Read what it finds in the first ten reports ("Look"). Each look is written to the audit log.

## The prompt

`backend/app/ai_review/prompts/system.md`, with a part for each language (`mr.md`, `hi.md`, `en.md`). It names seven
faults in order of importance, says how to repair each, what is not a fault, and gives examples. The rules in
`backend/app/ai_review/apply.py` hold even when the model does not follow it.

## What is sent

The report's sentences once each, the verdicts and dates of its periods, the reader's age, gender, kind of work, marital
status and number of children. Not the name, birth date, birth time, birth place or contact details; what the reader
typed is cleaned as in `docs/PRIVACY.md`. Tables, charts and sources stay here. The findings are stored encrypted in the
order and are erased with it.
