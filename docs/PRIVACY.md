# Privacy

## What is stored, why and for how long

| Data | Why | Where | Kept |
|---|---|---|---|
| Email address | sign-in by one-time code | `users`, encrypted, with a keyed hash for lookup | until the user deletes the account data |
| One-time code | sign-in | `otp_codes`, keyed hash only | 10 minutes |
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

## Protection

- Application-level encryption (Fernet: AES-128-CBC with HMAC-SHA256) with `DATA_ENCRYPTION_KEY` from `.env`. A database
  dump alone reveals no birth detail or question.
- HTTPS only, secure headers, rate limits, input size limits, no secrets in the repository.
- PDF files are made on request and are not kept with a personal file name on the server.

## What the AI provider receives

First name only (for grammar), the calculated chart facts, work and routine details and the questions. **Never** the full
name, email, phone, birth place or exact birth time. Email addresses and phone numbers typed inside a free-text field are
removed before sending.

"Ask about my kundli" (M7, off by default) sends nothing without a separate consent. With it: the topic, the sentences
of the rules answer (which may name the person by first name) and the typed question, only when nothing in it looks like
a birth or contact detail or a name or birth-place word. That check is best effort, and the consent text says so. The
model can only pick and order the sentences. A message about self-harm is answered by a fixed text: it is not sent,
stored or counted. Questions and answers are stored encrypted, are in the data export, and go with the profile or
account; erasing stored data blanks the words and keeps the date for the daily limit. Referral codes and joins are
stored with the account.

## Deleting

**Settings -> Delete my data** deletes every profile and report of the account immediately and confirms on screen. Guests
can delete the kundli on the device, which also deletes the server copy. Nightly backups expire after 14 days, so a
deleted record can remain inside an encrypted-field backup for at most 14 days; the privacy notice says so.
`deploy/backup.sh` deletes older files on the server and in the offsite destination, and cuts a longer
`BACKUP_KEEP_DAYS` to 14. Copies the owner makes by other means (provider snapshots, versioned storage) need the same
14-day rule.

## Contact

The contact address is the setting `PRIVACY_CONTACT_EMAIL`, shown in the privacy notice.
