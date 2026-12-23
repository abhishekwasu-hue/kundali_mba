# Compliance map

Each rule of Phase 2 section 11, where the code enforces it and the test that proves it. "planned" = not built yet.
Nothing here is legal advice; items marked (owner) need the owner's lawyer or accountant.

| Rule | Enforced in | Test | State |
|---|---|---|---|
| Apple: 1-to-1 real-time may use a gateway; other digital goods use StoreKit | `config/billing.yaml`, BillingRouter | planned | M3 |
| Google Play billing / India user choice billing for digital; never for physical | BillingRouter | planned | M3 |
| Android: does the consultation wallet count as digital? default yes (owner) | `config/billing.yaml` | planned | M3 |
| Web: gateway checkout; payouts by split/linked accounts with deferred settlement | gateway adapter | planned | M3, M4 |
| DPDP: notice before consent, purpose-wise records, easy withdrawal | `consents`, A | planned | M1 |
| DPDP: access, correction, erasure, grievance; retention limits; breach process; named contact (owner) | A, J, jobs | planned; grievance route, breach process and audit log moved to M6 | M1, M6 |
| Family birth data only with the account holder's confirmation of permission | `profiles.permission_confirmed_at` | planned | M1 |
| Magic remedies law: no cure, prevention or treatment claims | content check on items, profiles, banners, notices | planned | M6, M8 |
| GST from settings; TDS/TCS settings (owner); GSTIN on invoices | invoices | planned | M3, M4 |
| Seller identity, prices with tax before payment, refund policy, grievance contact | E, J | planned | M4, M6 |
| 18+ confirmation for paid features | `users.age_confirmed_at` | planned | M3 |
| No fear wording, no guarantees, no medical/legal/financial instructions | `backend/narrator/validator.py`; moderation lists | existing for reports; chat planned | M4 |
