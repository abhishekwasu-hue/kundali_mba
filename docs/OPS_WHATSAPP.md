# WhatsApp: Meta Cloud API (owner steps)

No BSP. Nothing is sent until these are done and the flag `whatsapp` is on.

## 1. Meta accounts
1. Create a Meta Business portfolio and complete **business verification** (legal name and documents).
2. At developers.facebook.com create a Business app and add the WhatsApp product.
3. Add a **phone number** that is not in use on WhatsApp; set and get the display name approved.
4. In billing, set the currency to **INR** and add the payment method (the currency cannot be changed later).
5. Create a system user with a permanent token (`whatsapp_business_messaging`, `whatsapp_business_management`).

## 2. Settings (`.env`)
    WHATSAPP_PROVIDER=meta
    WHATSAPP_ACCESS_TOKEN=...
    WHATSAPP_PHONE_NUMBER_ID=...
    WHATSAPP_BUSINESS_ACCOUNT_ID=...
    WHATSAPP_APP_SECRET=...        # app settings, basic
    WHATSAPP_VERIFY_TOKEN=...      # any long random string you choose

## 3. Webhook
In the app's WhatsApp configuration set the callback `https://<your domain>/api/v1/webhooks/whatsapp` with the verify
token, and subscribe: `messages`, `phone_number_quality_update`, `message_template_status_update`,
`message_template_quality_update`.

## 4. Templates
1. Review and approve the texts in the admin panel (ids `wa:<name>`, and the message templates `update_<kind>`).
   Unapproved texts are never sent.
2. `python -m backend.tools.submit_whatsapp_templates` prints what will be sent; add `--send` to submit.
3. Meta's answer arrives by webhook. It may re-class a template; never word marketing content as utility.
4. A changed text needs a new approval and a new submission (edit in WhatsApp Manager or use a new name).

Categories: `update_*` are **marketing** (budget at that rate), `notice_*` and `account_notice` are **utility**,
`sign_in_code` is **authentication** (used for phone sign-in behind the flag `signin_phone`).

## 5. What the server does
- Links in messages open the web app (`APP_URL`, else `PUBLIC_BASE_URL`, then `/#/updates/<id>`): set it first.
- Sends only with the consent `whatsapp_updates`. STOP, थांबवा or रोको turns it off at once and confirms.
- At most 2 marketing templates per user in 24 hours; on error 131049 no retry for 24 hours, app and email instead.
- Keeps within the daily unique-user tier (starts at `config/updates.yaml`, follows Meta's webhook); excess waits.
- Low quality pauses marketing sends and alerts admins in the inbox; an admin lifts the pause.
- Kill switch per channel in the admin panel.
- Questions written within 24 hours are answered; replies are counted per number and month.

Confirm current prices and the free service allowance on Meta's pricing page before launch.
