# Module upload: "explain my own kundli"

Owner's request: a person who already has their kundli, as a photo or a PDF, can upload it and have it explained.
Free. Flag `kundli_upload` (on). Languages mr, hi, en.

## Flow (app route `/upload`)

1. Age and storage consent, then a JPG, PNG, WebP or PDF. The file is shown beside the form (a PDF as page pictures).
2. **Birth details known**: the form (name, date, time, place) is filled from the text layer of a PDF where labels are
   found, and the person checks and confirms; the place is always picked from the gazetteer. The kundli is then made by
   the ordinary `POST /api/v1/kundli` (same report, same PDF). Activity is `other`, no questions.
   Optionally the signs on their chart are typed too: `POST /uploads/compare` lists where ours differs, with likely
   reasons (time, place, date, ayanamsa), before the kundli is made. Neither chart is called wrong.
3. **Only the chart**: lagna sign and the sign of each of the nine planets. `POST /uploads/reading` explains lagna,
   houses, dignity, house lords, conjunctions and the yogas that need only signs (`backend/narrator/signs.py`, from the
   interpretation library), checked by `validator.validate_signs`, and says why no degrees, nakshatra-pada, dasha,
   timing, transit periods or divisional charts are given. Impossible input is refused: Rahu and Ketu not opposite,
   Mercury more than one sign from the Sun, Venus more than two. PDF download. The upload step can be skipped.

## API, under `/api/v1/uploads` (contract `openapi/upload.json`)

| Route | Notes |
|---|---|
| `POST ""` | the file is the body; 5 MB; type by content; PDF at most 10 pages and no password; image at most 40 megapixels; needs age and storage consent; returns `{id, type, pages, prefill}` |
| `GET ""`, `GET /{id}`, `DELETE /{id}` | the owner's own only |
| `GET /{id}/page/{n}` | the photo, or a PDF page as PNG |
| `POST /reading` | `{upload_id?, name, positions, lang, consent_age, consent_storage}` |
| `POST /compare` | `{birth, positions}`; nothing stored |
| `GET /{id}/pdf-key`, `GET /{id}/pdf` | as for kundlis |

Message codes: `uploadBadFile` (413, 415), `uploadLimit` (409: 10 items or 30 MiB per account), `uploadNodes`,
`uploadMercury`, `uploadVenus`, `needConsent`, `rateLimited`
(30 files an hour from one address; guests together also 150 MB a day from one address), `busy` (two files are being read).

## Safety and privacy

- The file is opened in a separate process with no environment, a CPU and memory limit and a time limit
  (`backend/app/upload/pdfwork.py`). It writes no file and leaves no core dump; at most two files are read at once,
  apart from the calculations' slots. It runs under the API's system user (OPEN_QUESTIONS U8).
- Only `POST /api/v1/uploads` (and the Vastu plan image) may send more than 32 KB, in the API (with a genuine token)
  and in nginx (`deploy/nginx/locations.inc`).
- Encrypted at rest (`kundli_uploads`, migration 0019), in the export (`uploads/kundli-N.ext`), deleted with the
  account and with erasure; guests' rows expire. No OCR service and no AI model; nothing leaves the server; files are
  never logged.

## Limits

- Photos and scanned PDFs are not read: the person types the details.
- Reading a text layer is best effort. Devanagari in many PDFs comes out with letters lost or words split, so the place
  in particular may need retyping. Only birth labels are matched ("जन्म तारीख", "Date of Birth" and the like); a numeric
  date is read as day/month/year.
