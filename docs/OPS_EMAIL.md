# Email for subscription updates: Amazon SES (owner steps)

Nothing is sent until these are done and the flag `email_notices` is on. Keys go in the server's `.env` only.

## 1. Domain and DNS
1. In SES (region e.g. `ap-south-1`) create a *domain identity* for the sending domain, with Easy DKIM (2048 bit).
2. **DKIM**: publish the three CNAME records SES shows (`<token>._domainkey.<domain>` -> `<token>.dkim.amazonses.com`).
3. **SPF**: set a custom MAIL FROM domain (e.g. `bounce.<domain>`) and publish
   `MX bounce.<domain> 10 feedback-smtp.<region>.amazonses.com` and
   `TXT bounce.<domain> "v=spf1 include:amazonses.com -all"`.
4. **DMARC**: publish `TXT _dmarc.<domain> "v=DMARC1; p=none; rua=mailto:dmarc@<domain>"`. After two weeks of clean
   reports move to `p=quarantine`, later `p=reject`.
5. Verify in SES that identity, DKIM and MAIL FROM all read "verified"; then check one delivered mail's headers for
   `spf=pass`, `dkim=pass`, `dmarc=pass`.

## 2. Account
1. Ask AWS to move the account out of the SES sandbox (describe: opted-in subscription updates, one-click
   unsubscribe, bounces and complaints handled).
2. Create SMTP credentials (SES console, "SMTP settings"). They are not the IAM access key.

## 3. Bounces and complaints
1. Create an SNS topic. In the identity (or a configuration set) publish **Bounce**, **Complaint** and **Delivery**
   to it.
2. Set `SES_SNS_TOPIC_ARN` and restart, then subscribe the topic by HTTPS to
   `https://<your domain>/api/v1/webhooks/ses`. The server checks Amazon's signature and confirms the subscription.
   Leave "raw message delivery" off.
3. A permanent bounce or a complaint stops every non-account mail to that address (only its hash is kept).

## 4. Settings
    EMAIL_PROVIDER=ses
    SES_REGION=ap-south-1
    SES_SMTP_USER=...
    SES_SMTP_PASSWORD=...
    SES_FROM=Kundli <updates@your-domain.example>
    SES_CONFIGURATION_SET=          # optional
    SES_SNS_TOPIC_ARN=arn:aws:sns:...
    PUBLIC_BASE_URL=https://your-domain.example   # required: the unsubscribe link

Every non-account mail carries `List-Unsubscribe` and `List-Unsubscribe-Post` (RFC 8058); without `PUBLIC_BASE_URL`
no update mail is sent. Unsubscribe keeps working with every module off.

`EMAIL_PROVIDER=smtp` (default) uses the `SMTP_*` relay that sign-in codes use; it reports no bounces.
