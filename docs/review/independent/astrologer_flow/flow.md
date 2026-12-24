# Astrologer flow: Pt. Demo Joshi with Rohan

Money: no live gateway; `consult_chat` on in this stack only, fake payment gateway. API steps and results:

- **apply**: `"applied"`
- **test submitted**: `"test"`
- **admin test review**: `{"status": "interview", "score": 100}`
- **interview**: `{"status": "interview"}`
- **agreement**: `"interview"`
- **approve**: `{"status": "approved"}`
- **payout account**: `200`
- **rate**: `200`
- **online**: `200`
- **chat request with an empty wallet (money off)**: `[409, "{\"detail\":\"walletBalanceLow\"}"]`
- **test-mode recharge through the fake gateway, balance**: `50000`
- **request**: `"requested"`
- **messages**: `{"items": [{"type": "message", "seq": 1, "sender": "user", "client_id": "chpdb7fqjc0-0", "text": "चाचणी संदेश: करिअरबद्दल विचारायचे आहे.", "at": "2026-12-24T05:28:59.498961Z", "delivered": true, "read": true}, {"type": "message", "seq": 2, "sender": "astrologer", "client_id": "chpdb7ia234-0", "text": "Test reply for the review only.", "at": "2026-12-24T05:29:03.768143Z", "delivered": true, "read": true}], "next_cursor": null}`
- **end**: `"ended"`
- **summary templates**: `{"template_keys": ["summaryTemplateGuidance", "summaryTemplateFollowUp"]}`
- **summary**: `[201, "{\"ok\":true}"]`
- **review**: `{"id": "7b684d54be3efa89dfa3b0ddb87a4640", "status": "pending"}`
- **dispute**: `{"id": "a5bfcb8f9883c227886d10515e720f90", "status": "open"}`
- **admin disputes**: `{"items": [{"id": "a5bfcb8f9883c227886d10515e720f90", "session_id": "853b1c0df4ee27049bcd8a15e3f44d76", "refund_paise": 0, "reason": "Test dispute for the review.", "at": "2026-12-24T05:29:44.062234Z"}]}`
- **admin resolve**: `{"status": "rejected", "refund_paise": 0}`
- **session at end**: `{"id": "853b1c0df4ee27049bcd8a15e3f44d76", "astrologer_id": "862bec2ef995c65944d10641b36d2cb9", "astrologer_name": "Pt. Demo Joshi", "as": "user", "type": "chat", "state": "resolved", "rate_paise": 2000, "billing_unit": "minute", "hold_paise": 10000, "billed_seconds": 60, "cost_paise": 2000, "refunded_paise": 0, "ends_by": null, "extension_minutes": 0, "shared_profile": true, "end_reason": "userEnded", "preview_shared": false, "created_at": "2026-12-24T05:28:46.577048Z", "started_at": "2026-12-24T05:28:54.771302Z", "ended_at": "2026-12-24T05:29:15.995450Z", "summary": "Test session summary for the review only. No real advice.", "dispute": {"status": "rejected", "refund_paise": 0}, "review": `
- **wallet at end**: `48000`
