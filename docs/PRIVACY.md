# Privacy

## What is stored, why and for how long

| Data | Why | Where | Kept |
|---|---|---|---|
| Email address | sign-in by one-time code | `users`, encrypted, with a keyed hash for lookup | until the user deletes the account data |
| One-time code | sign-in | `otp_codes`, keyed hash only | valid 10 minutes; an expired row is deleted by the next hourly purge |
| Gateway notifications (payment, call, courier events) | to apply each once and to look into a dispute | `webhook_events`, encrypted; payer email, phone, card, UPI id and address are cut out before storing | body blanked after `WEBHOOK_RETENTION_DAYS` (180); id and times stay |
| Replies to repeated requests | so that a retried payment request is not applied twice | `idempotency_keys`, encrypted | `IDEMPOTENCY_RETENTION_DAYS` (30), and with the account |
| Vastu properties: name, address, coordinates, plans, plan images, compass readings, shares | the Vastu module | encrypted | account: until deleted (`VASTU_RETENTION_DAYS`, 0 = no age limit) |
| Name, birth date / time / place, gender (optional) | to calculate the kundli; gender only for grammar | encrypted | account: until deleted; guest: 7 days (`GUEST_RETENTION_DAYS`) |
| Work and routine details, questions | to make the guidance practical | encrypted | same |
| Generated report | to show it again and make the PDF | encrypted | same |
| Token counts and cost per report | to run the service | `report_costs`, no personal data | kept; the link to the report is removed on deletion |
| Improvement consent | optional, off by default | a yes/no flag | with the report |

- Store orders, puja bookings and live tickets: what was ordered and the delivery or devotee details (encrypted). The
  address is removed when the account is deleted; the order and its invoice stay without a name.

The consents given for single consultations are kept after the account is deleted, without the profile, for the same
period as the other consents (`consent_retention_days`), as proof of what was agreed.

Not yet limited: the staff and money audit log (`audit_log`: random ids, the action, amounts, the reason a staff member
typed) is append-only and nothing removes it. How long it must be kept is for the owner and a lawyer to decide.

## Uploaded kundlis (module upload, flag `kundli_upload`)

A photo or PDF of the person's own kundli (with whatever is written on it: name, birth details), the signs typed from
it and the explanation made of them: `kundli_uploads`, encrypted, shown only to their owner, under the age and storage
consents. Kept until the person deletes them; a guest's for `GUEST_RETENTION_DAYS`. They are in the data export, and go
with account deletion and with erasure on withdrawing the storage consent. Nothing is sent to any other service: the
text layer of a PDF is read on our server to fill in the form, and is not stored. Files are not logged.

## Protection

- Application-level encryption (Fernet: AES-128-CBC with HMAC-SHA256) with `DATA_ENCRYPTION_KEY` from `.env`. A database
  dump alone reveals no birth detail or question.
- HTTPS only, secure headers, rate limits, input size limits, no secrets in the repository.
- PDF files are made on request and are not kept with a personal file name on the server.

## What the AI provider receives

Only with `NARRATOR_MODE=llm` (Anthropic, Claude): the calculated chart facts, the gender if given, work, routine,
responsibilities, goals and the typed questions, and the rules text written from these. **No name** is sent (a
placeholder stands for the first name and is filled in here), and no birth date, time or place. In free text, the
person's name and birth town (also in the other script where recognised), "my name is ..." introductions, dates,
clock times, the birth year, phone numbers, email addresses, payment handles and links are removed first
(`backend/narrator/redact.py`). This is best effort: another person's name, a nickname or an unusual spelling can get
through, and the privacy notice says so. Writing the report asks no consent separate from the notice.

The check of premium reports (`docs/AI_REVIEW.md`, off by default) sends the sentences of a bought report, the verdicts
and dates of its periods, the age, gender, kind of work, marital status and number of children, with the same clean-up
and no name, birth date, time or place. The dates of planetary periods are calculated from the birth moment, so they are
not anonymous in the strict sense. Free kundlis are not sent.

"Ask about my kundli" (M7, off by default) sends nothing without a separate consent. With it: the topic, the sentences
of the rules answer (the first name replaced by a placeholder) and the typed question, only when nothing in it looks like
a birth or contact detail or a name or birth-place word. That check is best effort, and the consent text says so. The
model can only pick and order the sentences. A message about self-harm is answered by a fixed text: it is not sent,
stored or counted. Questions and answers are stored encrypted, are in the data export, and go with the profile or
account; erasing stored data blanks the words and keeps the date for the daily limit. Referral codes and joins are
stored with the account.

## Deleting

**Settings -> Delete my data** deletes a guest's data at once. A signed-in account is deleted after
`ACCOUNT_DELETE_AFTER_DAYS` (7), during which the person can cancel; then every profile, report and Vastu property
goes. Guests
can delete the kundli on the device, which also deletes the server copy. Nightly backups expire after 14 days, so a
deleted record can remain inside an encrypted-field backup for at most 14 days; the privacy notice says so.
`deploy/backup.sh` deletes older files on the server and in the offsite destination, and cuts a longer
`BACKUP_KEEP_DAYS` to 14. Copies the owner makes by other means (provider snapshots, versioned storage) need the same
14-day rule.

## Processors

Each gets only what its task needs: the payment gateway (Razorpay) or app store (Google Play, Apple); the SMTP and SMS
providers; Google and Apple sign-in; Anthropic (above); the courier of a store order; astrologers and experts the person
shares with; the hosting and offsite backup providers. Calls run on our own server. Agreements with processors are
for the owner and a lawyer.

## Contact

The contact address is the setting `PRIVACY_CONTACT_EMAIL`, shown in the privacy notice.
