# Launch checklist

Order agreed by the owner (2026-12-23): web and Android first, iOS later. Phase A = free features and paid reports,
phase B = chat, phase C = calls; each behind its flag in `config/features.yaml` or the admin panel. Everything that
takes money stays off until the owner gives keys and prices. A box is ticked only when someone has seen it work.

## 1. The owner provides

Company and legal
- [ ] Registered address, GSTIN, SAC code of Northbound Private Technologies (`SELLER_*`, `SAC_CODE`; now empty)
- [ ] Grievance officer and data-protection contact: name, email (admin, Settings)
- [ ] Lawyer's review of `content/legal/` (mr, hi, en), the astrologer agreement, retention periods, refund and
      cancellation rules, and the question whether the consultation wallet is "digital" on Google Play
- [ ] Accountant's decision on GST rate and inclusion, TDS and TCS (both 0 now)

Accounts and keys (test keys first)
- [ ] VPS, domain with DNS, TLS email
- [ ] SMTP relay and sender domain with SPF, DKIM, DMARC
- [ ] Razorpay keys and webhook secret; Route (linked accounts) for payouts, or bank transfers by hand (section 2)
- [ ] Google Play developer account
- [ ] SMS / OTP provider, WhatsApp provider (only if those flags go on)
- [ ] Anthropic API key and monthly cap (only for the AI narrator or assistant), `ASSISTANT_HELPLINE`
- [ ] Push (FCM) project: not built, the app registers no device

Product
- [ ] Final application ID and names (`app/identity.json`); **the ID cannot change after the first Play upload**
- [ ] Icon, feature graphic and other brand assets
- [ ] Report and plan prices, recharge packs, commission, refund windows, no-show and late-cancel fees
- [ ] Play product ids for reports, plans and recharges (`config/reports.yaml`, `config/billing.yaml`)
- [ ] First astrologers to onboard
- [ ] Only for the shop, puja booking and live sessions (flags off; B122-B126): HSN/SAC codes and GST rates,
      shipping partner and fee, cancel and return windows, address retention period
- [ ] An off-server place for backups (`BACKUP_OFFSITE`) and where alerts go (`ALERT_CMD`)

## 2. Verify before switching on

Server
- [ ] `deploy/setup_vps.sh` on the real VPS; Let's Encrypt certificate and its renewal
- [ ] On a server shared with other apps: `docs/DEPLOY_SHARED.md` instead of `setup_vps.sh`
- [ ] A sign-in code arrives by email (inbox, not spam)
- [ ] `bash deploy/backup.sh` writes a file; the file is copied off the server; `deploy/restore.sh` restores it on a
      scratch machine with the stored key (the compose path of both scripts has not been run)
- [ ] `.env` and the backup key stored away from the server
- [ ] `deploy/watch.sh` alerts reach a person; an uptime check from outside the server watches `/api/health/ready`
- [ ] Load on the real VPS (`tools/load_consult.py`, scratch database only) before chat opens

Content
- [ ] Native-speaker review of Marathi and Hindi (`docs/review/`, `HOW_TO_REVIEW.md`)
- [ ] An astrologer checks the tables marked `verified: false` and the ranking (B23, B27, B52)

Money (before phase A sells)
- [ ] Razorpay test mode: purchase, webhook, refund, reconciliation; then live keys with one small real purchase
- [ ] The app has both checkouts now (Razorpay on the web, Google Play in the Android app) and the server has the
      Play adapter, built from the providers' documentation and tested against stand-ins only. Set up as in section 2a.
- [ ] Android app: physical goods and puja bookings go to the card gateway by the routing rules, and the app has no
      card gateway (only the website has). Sell them on the web, or have the Razorpay Android SDK added.
- [ ] Payouts verified in Razorpay test mode before `RAZORPAY_PAYOUTS_LIVE=true`
- [ ] Or astrologer payouts by bank transfer (no Route): lawyer and CA confirm that the company is the seller and the
      TDS rate, yearly threshold and no-PAN rate (B153-B155); set them under consultation settings `payout`; set
      `BANK_PAYOUTS_ENABLED=true`. Then: astrologer enters bank details, finance verifies them, run payouts, export
      the XLSX, make the transfers, record each UTR. Try the file with the bank and one small transfer first.

## 2a. Setting up the payment providers

Nothing is offered until the keys are there: `/api/v1/meta` shows `payments: {gateway, play}`.

Razorpay (website)
- [ ] `.env`: `PAYMENT_GATEWAY=razorpay`, `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET`; then
      `docker compose up -d` (the web container adds Razorpay to its content security policy from these)
- [ ] Dashboard webhook `https://DOMAIN/api/v1/webhooks/razorpay` with that secret: `payment.captured`,
      `payment.failed`, `order.paid`, `refund.processed`, `refund.failed`, `subscription.charged`,
      `subscription.cancelled`, `subscription.completed`, `subscription.halted`
- [ ] Automatic capture on; website and business details approved by Razorpay; a plan per subscription price
- [ ] In a test-mode payment (card, UPI, netbanking, one subscription), watch the browser console: Razorpay publishes
      no content-security-policy list, so a blocked host must be added to `deploy/nginx/web-csp.sh`
- [ ] The web app now has a content security policy (only its start page was tried under it): with the console open,
      see astrologer photos (`PHOTO_HOSTS`), a voice and a video call, a PDF download and share

Google Play (Android app)
- [ ] Play Console: payments profile; the app uploaded to a test track; one-time products for each report, recharge
      amount and paid live session, one subscription with one base plan for each plan. Ids go into
      `config/reports.yaml`, `config/billing.yaml` (`play_product_id`, and `play_base_plan_id` for plans: without it a
      plan is not sold on Play) and each live session
- [ ] **Prices in Play must equal the server's prices, tax included, in INR; sell these products in India only.** The
      server reads the listed price of each order (orders API), not the amount paid, so Google-funded discounts and
      Play Points are fine; another listed price or currency is refused and refunded
- [ ] No offers, free trials or introductory prices on any of these products: a purchase with an offer is refused
- [ ] On every base plan, turn **Resubscribe off**. A resubscription made in the Play Store after expiry carries no
      account id of ours, so it is not acknowledged and Google refunds it after three days (license testers always see
      the button)
- [ ] Google Cloud: enable the Google Play Android Developer API; a service account with a JSON key, invited in Play
      Console with access to orders and subscriptions ("View financial data", "Manage orders and subscriptions")
- [ ] Pub/Sub topic; give `google-play-developer-notifications@system.gserviceaccount.com` the publisher role; a push
      subscription to `https://DOMAIN/api/v1/webhooks/play` with authentication on (its own service account; audience =
      that URL). In Play Console, Monetisation setup: the topic, "subscriptions, voided purchases and all one-time
      products"; send a test notification
- [ ] `.env`: `PLAY_PACKAGE_NAME`, `PLAY_SERVICE_ACCOUNT_B64`, `PLAY_PUSH_AUDIENCE`, `PLAY_PUSH_SERVICE_ACCOUNT`
- [ ] License testers; `PLAY_ALLOW_TEST_PURCHASES=true` only while testing. Buy, cancel, refund with revoke, a
      renewal, a slow-card (pending) purchase, a purchase with the app closed before it returns
- [ ] Keep user choice billing (`play_user_choice`) off: the app does not collect the token Google needs to have such
      a payment reported
- [ ] A purchase that cannot be delivered (hold expired, order cancelled, wrong product, plan or price) is never
      consumed or acknowledged; it is refunded with revoke. Watch the `refundInStore` alert: it means that call failed
      (Google then refunds an unacknowledged purchase itself after three days; an acknowledged subscription's renewal
      must be refunded by hand)
- [ ] A refund that leaves the purchase with the buyer is not listed by Google's voided purchases: refund with revoke
- [ ] The privacy text names Razorpay and Google as payment processors

Calls (before phase C)
- [ ] LiveKit and coturn on the VPS: firewall ports, a call between two phones on mobile data, the measurement in
      `docs/REALTIME.md` (all numbers there are estimates; the image tags have not been run)
- [ ] TURN over TLS is not configured: networks that allow only port 443 cannot make calls

Android
- [ ] Upload key made and kept safe (`docs/RELEASE.md`); release `.aab` built with the real `API_BASE`
- [ ] The debug APK from CI, then the release build, tried on real phones (sign-in, kundli, PDF, share, deep links,
      pinch-zoom, screen reader). No device or emulator was used so far.

iOS (later): the Flutter project has an `ios` folder, never compiled. Apple sign-in in the app, APNs, StoreKit and the
App Store listing are not prepared.

## 3. Google Play listing

- Privacy policy URL `https://DOMAIN/#/privacy`; account-deletion URL (the privacy centre in the app and web).
- Data safety form: fill from the lawyer-reviewed privacy text and the flags that are actually on.
- Permissions declared by the app: camera and microphone (calls), Bluetooth (headsets). If phase A ships without
  calls, decide whether to remove them from the manifest for that release.
- Content rating questionnaire; target audience 18+.
- Screenshots in three languages from `docs/screenshots/`.

Draft listing text: free features only, no claim about accuracy or results. Needs native review. Add paid features
only when their flags are on.

| | Name | Short description (80 characters at most) |
|---|---|---|
| mr | कुंडली | जन्मकुंडली, पंचांग आणि गुणमिलन मराठी, हिंदी आणि इंग्रजीत |
| hi | कुंडली | जन्म कुंडली, पंचांग और गुण मिलान मराठी, हिन्दी और अंग्रेज़ी में |
| en | Kundli | Birth chart, panchang and matching in Marathi, Hindi and English |

**mr:** जन्मतारीख, वेळ आणि ठिकाण देऊन तुमची कुंडली तयार करा आणि PDF उतरवून घ्या. रोजचे पंचांग, सण आणि व्रते, राशिभविष्य,
गुणमिलन, मुहूर्त आणि ज्योतिष शिकण्यासाठी लेख. ज्योतिष हा श्रद्धेचा विषय आहे; आरोग्य, कायदा किंवा पैशांच्या
निर्णयांसाठी तज्ज्ञांचा सल्ला घ्या.

**hi:** जन्म तिथि, समय और स्थान देकर अपनी कुंडली बनाइए और PDF डाउनलोड कीजिए। दैनिक पंचांग, त्योहार और व्रत, राशिफल,
गुण मिलान, मुहूर्त और ज्योतिष सीखने के लेख। ज्योतिष आस्था का विषय है; स्वास्थ्य, कानून या धन के निर्णयों के लिए
विशेषज्ञ की सलाह लें।

**en:** Enter a date, time and place of birth to make your kundli and download it as a PDF. Daily panchang, festivals
and fasting days, horoscope by sign, guna matching, muhurta and articles for learning astrology. Astrology is a matter
of belief; for health, legal or money decisions, ask a qualified professional.
