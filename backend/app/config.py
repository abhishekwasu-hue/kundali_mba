"""All settings come from the environment (.env). No secret has a usable default in production."""

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"  # "production" enforces secrets and hides the API docs
    database_url: str = "postgresql+pg8000://kundli:kundli@localhost:5432/kundli"
    db_pool_size: int = 20  # up to three times this; keep it under PostgreSQL's max_connections
    data_encryption_key: str = ""
    secret_key: str = ""
    admin_emails: str = ""
    staff_totp: bool = True  # second step for staff; always on in production
    ticket_retention_days: int = 1095  # closed tickets are deleted after this (owner to confirm)
    tickets_per_day: int = 10
    ticket_idle_days: int = 30  # an answered ticket with no reply is closed after this
    grievance_retention_days: int = 1095  # resolved grievances are deleted after this (lawyer to confirm)
    privacy_contact_email: str = "privacy@example.com"

    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = ""

    # subscription updates (change order 16, docs/OPS_EMAIL.md, docs/OPS_WHATSAPP.md). All empty = nothing is sent.
    updates_file: str = ""  # empty = config/updates.yaml
    email_provider: str = "smtp"  # "smtp" (the SMTP_* relay), "ses", or "fake" (tests only)
    ses_region: str = ""
    ses_smtp_user: str = ""
    ses_smtp_password: str = ""
    ses_from: str = ""
    ses_configuration_set: str = ""
    ses_sns_topic_arn: str = ""  # the only topic whose bounce and complaint notices are accepted
    whatsapp_provider: str = "log"  # "log" (nothing is sent), "meta", or "fake" (tests only)
    whatsapp_access_token: str = ""
    whatsapp_phone_number_id: str = ""
    whatsapp_business_account_id: str = ""
    whatsapp_app_secret: str = ""  # signs Meta's webhooks
    whatsapp_verify_token: str = ""  # the webhook's verification handshake
    whatsapp_api_version: str = "v21.0"
    fcm_project_id: str = ""
    fcm_service_account_b64: str = ""  # the service account's JSON key file, base64

    # "rules": the report is composed from the interpretation library (the product's main path).
    # "llm": Claude rewords that same text; without a key, or when the call fails, the rules text is used.
    narrator_mode: str = "rules"
    anthropic_api_key: str = ""
    llm_model_analysis: str = "claude-opus-5-6"
    llm_model_simple: str = "claude-sonnet-5-6"
    llm_effort: str = "medium"
    usd_inr: float = 85.0
    # The check of premium reports (docs/AI_REVIEW.md) is switched on and priced in the admin web app; it needs the key
    # above. This is Claude Code on this server, for its mode "cli".
    claude_cli_path: str = "claude"
    # "Ask about my kundli". The model is used only with a key above, a monthly cap above zero and the user's consent.
    assistant_model: str = "claude-opus-5-6"
    assistant_effort: str = "low"
    assistant_monthly_cap_inr: float = 0.0
    assistant_daily_questions: int = 5
    assistant_daily_questions_subscriber: int = 20
    assistant_helpline: str = ""  # shown to a person in distress. Production needs it for the assistant
    public_base_url: str = ""  # of the public site, e.g. https://example.com: canonical links and the sitemap
    app_url: str = ""  # where the web app is served; empty = the public pages link to no app
    referral_max_invites: int = 50
    # Which sections are free. "*" = everything (Phase 1). Payments are not built.
    free_sections: str = "*"

    # phone codes: "log" (development; nothing is sent, the code is never logged), "msg91" or "twilio" (stubs)
    otp_sms_provider: str = "log"
    # OAuth client ids accepted as `aud`, comma separated. JWKS JSON overrides fetching the provider's keys.
    google_client_ids: str = ""
    apple_client_ids: str = ""
    google_jwks: str = ""
    apple_jwks: str = ""
    features_file: str = ""  # empty = config/features.yaml of the repository
    export_dir: str = "backend/data/exports"
    export_keep_days: int = 7
    account_delete_after_days: int = 7
    consent_retention_days: int = 1095
    webhook_retention_days: int = 180  # then a gateway event's body is blanked (owner and lawyer to confirm)
    idempotency_retention_days: int = 30  # then a stored reply to a repeated request is deleted (to confirm)
    vastu_retention_days: int = 0  # properties unchanged this long are deleted; 0 = kept while the account lives

    horoscope_no_repeat_days: int = 30
    horoscope_seen_keep_days: int = 430  # past the furthest date a horoscope can be asked for
    compute_limit_per_hour: int = 120  # heavy calculations per user or address
    public_compute_limit_per_hour: int = 20  # festival years and panchang months not in the cache, per address
    muhurta_max_days: int = 90  # longest range of one search; the app's date picker must match
    muhurta_days_per_hour: int = 720  # days searched per user
    max_questions: int = 5
    guest_retention_days: int = 7
    generate_limit_per_hour: int = 10
    otp_limit_per_hour: int = 5  # codes asked for by one network address
    otp_pair_limit_per_hour: int = 3  # by one address for one email or phone
    otp_identity_limit_per_hour: int = 20  # for one email or phone from all addresses together
    sms_daily_cap: int = 500  # phone codes a day for everyone together (counted in memory)
    write_limit_per_hour: int = 300  # changes per signed-in user
    pdf_workers: int = 2
    pdf_limit_per_hour: int = 30  # PDF downloads per account
    chromium_path: str = ""  # empty = the browser installed by Playwright
    run_worker_in_api: bool = True
    cors_origins: str = ""
    metrics_token: str = ""  # bearer token for /api/metrics; empty = the path does not exist

    # money (docs/modules/money_core.md). Nothing is sold until a gateway and prices are set.
    payment_gateway: str = ""  # "razorpay", or "fake" (tests and development only)
    razorpay_key_id: str = ""
    razorpay_key_secret: str = ""
    razorpay_webhook_secret: str = ""
    # Google Play Billing. All four are needed before anything is sold through Play.
    play_package_name: str = ""
    play_service_account_b64: str = ""  # the service account's JSON key file, base64
    play_push_audience: str = ""  # audience of the authenticated Pub/Sub push subscription
    play_push_service_account: str = ""  # the service account that subscription signs with
    play_allow_test_purchases: bool = False  # license testers' free purchases, granted in production only when true
    billing_file: str = ""  # empty = config/billing.yaml
    reports_file: str = ""  # empty = config/reports.yaml
    consult_file: str = ""  # empty = config/consult.yaml
    photo_hosts: str = ""  # hosts an astrologer's photo link may point to, comma separated; empty = no photos
    razorpay_payouts_live: bool = False  # only after transfers, lookup and reversal were verified in test mode
    bank_payouts_enabled: bool = False  # astrologer payouts by bank transfer made by hand (no Razorpay Route)
    body_timeout_seconds: float = 10.0  # a request body that does not arrive in this time is refused
    ws_max_sockets: int = 1000
    ws_per_side: int = 3
    consult_tick_seconds: float = 1.0  # billing clock of the API process; 0 = off (the worker still runs it)
    redis_url: str = ""  # set only when more than one API process serves chat
    # voice and video (docs/REALTIME.md). "livekit", or "fake" (tests and development only); empty = no calls
    call_provider: str = ""
    livekit_url: str = ""  # what the apps connect to (wss://...)
    livekit_api_url: str = ""  # the room service, from the API (http://livekit:7880)
    livekit_api_key: str = ""
    livekit_api_secret: str = ""
    turn_host: str = ""  # coturn's public name; empty = no TURN server is offered
    turn_secret: str = ""  # coturn static-auth-secret
    turn_ttl_seconds: int = 600
    quote_minutes: int = 15
    tax_rate_bps: int = 1800  # 18%
    tax_inclusive: bool = True  # catalogue prices already contain the tax
    seller_name: str = "Northbound Private Technologies"  # owner, 2026-12-23
    seller_address: str = ""
    seller_gstin: str = ""
    sac_code: str = ""
    # store goods and puja bookings have their own tax settings, to be filled by the owner; in production nothing
    # physical is sold while the rate or the code is unset
    store_tax_rate_bps: int | None = None
    store_hsn_code: str = ""
    puja_sac_code: str = ""
    puja_cancel_hours: int = 24
    # puja partners: our share of a puja's price before tax; unset = nothing is recorded or paid out
    puja_commission_bps: int | None = Field(None, ge=0, le=9000)
    # the staff member who changed a partner's bank details may not also mark a payout to them as paid; true only
    # where one person is all of finance
    partner_payout_single_person: bool = False
    # delivery of goods (docs/modules/money_core.md). "manual" = staff enter tracking; "fake" for tests only
    shipping_provider: str = "manual"
    shipping_webhook_secret: str = ""
    shipping_fee_paise: int = Field(0, ge=0, le=1_000_000)  # added to an order of goods
    shipping_free_above_paise: int | None = Field(None, ge=0)  # no fee from this goods total; unset = always
    store_return_days: int = 7
    store_max_open_orders: int = 3  # unpaid orders one person may hold at once
    store_max_units: int = 20  # units, places or tickets held in those unpaid orders
    store_address_days: int = 30  # an address is cleared this long after its order is over
    live_no_show_cancel_minutes: int = 10  # after this a buyer may cancel a session that has not started
    live_no_show_grace_minutes: int = 30  # after this it is called off and can no longer be started

    @field_validator("store_tax_rate_bps", "puja_commission_bps", "shipping_free_above_paise", mode="before")
    @classmethod
    def _unset(cls, value):
        return None if value == "" else value  # an empty line in .env means "to be filled"

    @property
    def production(self) -> bool:
        return self.app_env == "production"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
