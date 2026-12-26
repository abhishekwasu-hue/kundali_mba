# Data model (Phase 2)

Existing: `users` (serves as `accounts`), `otp_codes`, `profiles`, `kundlis`, `jobs`, `report_costs`, `places`,
`place_names`. `E` = included in the user's export; `D` = deleted or anonymised with the account (`P` below means both); `L` =
append-only. Email and phone are stored as a keyed hash plus ciphertext; free-text bodies (reviews, disputes, tickets,
addresses, notes) are encrypted.

| Table | Key columns | | Module |
|---|---|---|---|
| users | email, phone, google_sub, apple_sub, role, lang, age_confirmed_at, delete_after | P | A |
| profiles | user_id, relation, birth_enc, permission_confirmed_at, daily_horoscope | P | A |
| profile_history | profile_id, birth_enc, changed_at | P L | A |
| consents | user_id, purpose, version, given_at, withdrawn_at | P L | A |
| exports | user_id, status, path, expires_at | P | A |
| devices, notification_settings, notifications | user_id, token / categories, quiet_from, quiet_to / kind, payload, read_at | P | H |
| horoscope_cache, horoscope_sentences_seen | profile_id, period, date, lang / sentence_hash, shown_on | P | B |
| matchings, muhurta_searches | user_id, input_enc, result_enc | P | B |
| astrologers, astrologer_applications | user_id, status, bio, languages, skills, verified_at, linked_account_id, kyc_status, bank_enc, pan_enc | P | E |
| payout_items | payout_id, earning_id, amount_paise | | money |
| astrologer_rates, availability_slots, favourites | astrologer_id, type, paise_per_minute / from, to / user_id | | E |
| sessions | user_id, astrologer_id, type, state, rate_paise, hold_paise, started_at, ended_at, billed_seconds | P | E |
| session_events | session_id, kind, at | L | E |
| messages, transcripts | session_id, sender, body_enc, delivered_at / delete_after | P | E |
| wallets | user_id, cached_balance_paise (derived) | | money |
| wallet_accounts, wallet_ledger | txn_id, account_id, amount_paise signed, kind, ref, funding_path, at; each txn sums to 0 | L | money |
| payments, payment_events | UNIQUE(provider, provider_ref), amount_paise, status, platform, path | | money |
| webhook_events | UNIQUE(provider, event_id), body without payer details, blanked after `WEBHOOK_RETENTION_DAYS` | L | money |
| quotes, credit_lots, credit_notes | priced totals and tax / path, payment, remaining, promo / refund documents | | money |
| reconciliation_runs, reconciliation_alerts | | | money |
| user_roles | user_id, role | P | A |
| refunds.claimed_until, answer_unknown; users.delete_by_staff | a provider call in progress or unanswered; who asked for the deletion | | money, I |
| staff_totp | user_id, secret_enc, confirmed, last_step (deleted with the account, not exported) | | I |
| grievances | user_id, ticket_id, source, status, summary_enc, received_at, ack_by, resolve_by, resolution_enc | P | I |
| breach_records | detected_at, summary_enc, affected_count, actions_enc, notified_at (never deleted by the app) | | I |
| user_roles, grievances, breach_records, retention_settings | | | A, I |
| session_preview_consents | session_id, user_id, profile_id, version, given_at, withdrawn_at | P | E |
| appointments, session_consents, session_summaries, astrologer_notes, astrologer_strikes | | P | E |
| assistant_questions | profile_id, data_enc, created_at | P | F |
| outbox | user_id, channel, category, code, params_enc, send_after, attempts | P | H |
| refunds, payouts, earnings | ledger txn ids, gateway refs, status | | money |
| invoices, invoice_counters | number (gap-free per year), taxable_paise, rate, inclusive, tax_paise, sac, gstin, buyer and seller snapshot / fy, last_number | L | money |
| subscriptions, entitlements, report_orders | user_id, plan_id or report_id, path, status, period_end | P | C, D |
| reviews, reports_flags, blocks, disputes | session_id, stars, text, status | P | E |
| tickets, ticket_messages | user_id, category, status, subject_enc, body_enc, closed_at; kept under a random key after account deletion, purged `TICKET_RETENTION_DAYS` after closing | P | J |
| referrals | user_id | P | H |
| coupons | code, percent_off or paise_off, products, gateway_offer_id, starts_at, ends_at, total_uses, uses_per_user, active (uses are counted from payments and quotes) | | H, money |
| banners | lang, title, body, link (in-app page), starts_at, ends_at, active | | I |
| content_versions | key, lang, version (0 = draft), status, revision, body, updated_by, published_by | | I, J |
| store_items, puja_slots, live_sessions | catalogue written by staff; prices, stock, seats | | G |
| puja_partners | temple or pandit: name, contact_enc, bank_enc (encrypted), commission_bps; written by staff | | | G |
| partner_earnings, partner_payouts, partner_payout_items | a partner's share per performed puja and finance's manual transfers; no user data | | | G |
| store_orders | user_id, kind, ref_id, lines_enc, address_enc, return_reason_enc (both cleared on deletion and N days after completion), total_paise, status, tracking, cancelled_at, closed_at | P | G |
| content_entries, content_versions | key, lang, state draft/reviewed/published, body | | I |
| feature_flags, settings, audit_log | who, what, when, before, after | L (audit) | I |

## past_period_answers (0020)

`kundli_id` (key), `user_id`, `answers_enc` (encrypted `{period id: true|false}`), `updated_at`. Owner only; part of
the data export; deleted with the report, the account, a guest purge and a withdrawn storage consent.

## Account deletion, per table

- Delete: profiles, profile_history, kundlis, past_period_answers, exports, devices, notifications, horoscope and matching data, assistant
  questions, consents older than the legal retention period, addresses.
- Anonymise (user reference replaced by a random key): wallet_ledger, payments, invoices, credit_notes, earnings,
  sessions, report_orders, subscriptions, reviews.
- Retain until the retention date, then delete: messages and transcripts (dispute window), disputes, tickets, audit_log.
