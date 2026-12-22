"""All settings come from the environment (.env). No secret has a usable default in production."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"  # "production" enforces secrets and hides the API docs
    app_name: str = "Kundli"
    database_url: str = "postgresql+pg8000://kundli:kundli@localhost:5432/kundli"
    data_encryption_key: str = ""
    secret_key: str = ""
    admin_emails: str = ""
    privacy_contact_email: str = "privacy@example.com"

    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = ""

    llm_provider: str = "anthropic"  # "anthropic" or "template"
    anthropic_api_key: str = ""
    llm_model_analysis: str = "claude-opus-5-6"
    llm_model_simple: str = "claude-sonnet-5-6"
    llm_effort: str = "medium"
    usd_inr: float = 85.0
    # Which sections are free. "*" = everything (Phase 1). Payments are not built.
    free_sections: str = "*"

    max_questions: int = 5
    guest_retention_days: int = 7
    generate_limit_per_hour: int = 10
    otp_limit_per_hour: int = 5
    pdf_workers: int = 2
    chromium_path: str = ""  # empty = the browser installed by Playwright
    run_worker_in_api: bool = True
    cors_origins: str = ""

    @property
    def production(self) -> bool:
        return self.app_env == "production"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
