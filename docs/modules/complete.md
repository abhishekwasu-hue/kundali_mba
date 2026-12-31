# Complete patrika (change order 18)

Spec: `docs/owner/PROMPT_18_COMPLETE_PATRIKA_100.md`. Settings (sections, page budget, price, windows, limits):
`config/report_complete.yaml`. Flag: `report_complete` (default off).

## Parts
| part | where |
|---|---|
| computed chapters, window engine, past-event check, birth-time sensitivity, dasha phala | `engine/complete/` (`compute_complete`) |
| form details (kept inside the encrypted profile data) | `engine/complete/inputs.py` (`CompleteInputs`) |
| document: reused patrika sections and own chapters, fitted to the page budget | `backend/app/complete/builder.py`, `sections/` |
| words (mr, hi, en) and answers to the person's questions | `backend/app/complete/phrases/`, `questions.py` |
| checks before a report is stored | `backend/app/complete/validator.py` (`validate`, `page_problems`) |
| sale | `backend/app/money/reports.py` (`compose_complete`), format `complete` |

The document has the detailed patrika's block contract (`backend/app/detailed/contract.py`, `kind: complete`), so the
same PDF template and app screen draw it.

## Page budget
`build` renders the PDF and counts pages; over the maximum it shortens its lists (`builder.FIT`, at most four
renders). `dasha_phala`, `income` and `career` are also shortened to their own budgets (`builder._ADAPTIVE`). A budget
is an upper limit: there is no minimum and nothing is padded (owner, December 2026). Every section
is checked with `validator.section_page_problems` (B1100, B1101). The font never changes.

## Validators (C4)
Detailed-patrika checks over this section list; scale-neutral words; a card under every weakening rule; personality
before every verdict chapter; the sensitivity note once; dated rows as DD-MM-YYYY with a period or transit; words about
relationships outside the marriage only in `questions`. Page count: `page_problems`.

A private answer's blocks carry `id: "private"`; lines made from what the person typed on the order form carry
`id: "typed"`. `GET /reports/orders/{id}/pdf?share=true` gives a short copy to share
(`backend/app/complete/share.py`, PROMPT 17 B2). It fails closed: an allow list of sections (`SECTIONS`; a new section
is left out until added), no private or typed blocks, and a word screen (mr, hi, en) for marriage, partners, children,
health and relationships over every remaining paragraph, list item, table row and card. The buyer's own copy is not
changed. Family views read no report; any later one must use `without_private`.
When the wording of `same_spans` or a new block type changes, check `share.py`.

## Answer keys and review pack
`tests/fixtures/complete/*.json`: a fictional birth, the form details, the report date, the expected direction of each
verdict (favourable, mixed, care) and windows (within one pratyantar). The values were taken from the engine, so they
guard against change; they are not an astrologer's reading. `backend/tests/test_complete_rules.py` checks them.

    python tools/export_complete_samples.py --check   # CI: validators and page count of all six
    python tools/export_complete_samples.py           # docs/review/complete_patrika/*.pdf (needs fonttools)
    python tools/screenshots_p18.py                   # order-form screenshots (after flutter build web)

Ages: every dated window of a purpose or question topic is cut to `ages` in `config/report_complete.yaml`, judged
at the window's own dates (`engine/complete/windows.py`, `age_span`); business phases follow `business_start`.
