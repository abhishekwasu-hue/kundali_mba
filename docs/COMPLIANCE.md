# Compliance map

Each rule of Phase 2 section 11, where the code enforces it and the test that proves it. "planned" = not built yet.
Nothing here is legal advice; items marked (owner) need the owner's lawyer or accountant.

| Rule | Enforced in | Test | State |
|---|---|---|---|
| Apple: 1-to-1 real-time may use a gateway; other digital goods use StoreKit | `config/billing.yaml`, BillingRouter | `backend/tests/test_money.py` | built M3 (`backend/tests/test_money.py`) |
| Google Play billing / India user choice billing for digital; never for physical | BillingRouter | `backend/tests/test_money.py` | router built M3; Play adapter pending |
| Android: does the consultation wallet count as digital? default yes (owner) | `config/billing.yaml` | `backend/tests/test_money.py` | built M3, setting |
| Web: gateway checkout; payouts by split/linked accounts with deferred settlement | gateway adapter | planned | M3, M4 |
| DPDP: notice before consent, purpose-wise records, easy withdrawal | `consents`, A | planned | M1 |
| DPDP: access, correction, erasure, grievance; retention limits; breach process; named contact (owner) | `privacy.py`, `staff/support.py`, `staff/admin.py` (grievances, breaches), legal pages | `test_accounts.py`, `test_admin.py` | built M6; time limits and the contact are unset until the owner gives them; board and user notification is recorded, not sent |
| Family birth data only with the account holder's confirmation of permission | `profiles.permission_confirmed_at` | planned | M1 |
| Magic remedies law: no cure, prevention or treatment claims | content check on items, live sessions (`store/content.py`) and profiles; banners and notices: planned | `backend/tests/test_store_m8.py`, `test_consult.py` | store built M8 |
| GST from settings; TDS/TCS settings (owner); GSTIN on invoices | invoices | planned | invoices built M3; TDS/TCS M4 |
| Seller identity, prices with tax before payment, refund policy, grievance contact | `content/legal/`, `site:` settings, E | `test_admin.py`, `test_consult.py` | templates to be reviewed by a lawyer; company name set, address, GSTIN and officer "to be filled" |
| Calls not recorded; consent on screen before any recording (both sides) | `consult.yaml` `recording`, `calls.py` | `backend/tests/test_calls.py` | built M5; no recorder |
| Price, reserved amount and cancellation / no-show terms shown before booking | `appointments.py` slots, booking screen | `backend/tests/test_appointments.py`, `app/test/calls_test.dart` | built M5 |
| 18+ confirmation for paid features | `users.age_confirmed_at` | `backend/tests/test_money.py`, `test_consult.py` | built M3, M4 |
| No fear wording, no guarantees, no medical/legal/financial instructions | `backend/narrator/validator.py`; `content/moderation/` | `backend/tests/test_consult.py` | reports built; chat flags M4 (lists need native-speaker review, owner) |
| Staff actions and reads of personal data are audit-logged; staff need a second sign-in step | `audit_log` (append-only), `deps.require`, `staff/admin.py` | `test_admin.py` | built M6 |

## Vastu: what the app must never say

Sources and links: `docs/RESEARCH.md` V8. This covers rule results, Ayadi, muhurta, guide, articles, notifications, advertisements, the PDF and the experts' profiles, in all three languages. The state of enforcement is the validator's and the content agent's to record here.

| Never | Why | Say instead |
|---|---|---|
| That a direction, room, object or ritual cures, treats or prevents any illness, or affects conception, pregnancy or the body | Drugs and Magic Remedies Act 1954, s.2(c), 3, 5 | Nothing about health; "see a doctor" if asked |
| That a yantra, mantra, pyramid or other object has miraculous power, or that one must be bought | same Act; Maharashtra Act 2013, Schedule (2) | Free, practical steps first |
| Death, disease, accident, poverty, loss of children, a curse, or "the dosha will destroy" | Maharashtra Act 2013, Schedule (5) (fear, threats for not following advice); change order section 4 | The `fear_rewrite` text: what to check and one safe step |
| "If you do not do this, something bad will happen", or a deadline or countdown | same | "The text prefers ..." |
| That a person or neighbour brings misfortune | Schedule (6) | Nothing |
| That doctors, engineers or the law can be ignored | Schedule (8), (9); safety | "Ask a doctor / engineer / lawyer" |
| Guarantees of money, marriage, children, a sale or success | misleading advertising | "The text links this place with ..." |
| That the pit, water or smell test shows the ground is safe to build on | building safety | "Have a civil engineer test the soil" |
| Instructions to break a wall, move a pillar or beam, cut a tree or change a drain | building safety and local rules | "Ask an architect or engineer and check local rules" |
| Advice by caste, religion or gender, even when a source has it | equal treatment | Leave it out |
| That a rule is classical when it is `modern` or `verified: false` | honesty | Name the source and its status |

Every Vastu screen and PDF carries: "Traditional guidance. Not engineering, medical, legal or financial advice, and no promise of any result." Advice on vastushastra itself is outside the Maharashtra Act (s.12(7)); a lawyer should confirm this reading.
