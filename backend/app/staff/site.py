"""The owner's company details and contacts. Nothing is assumed: a missing value is shown as 'to be filled'."""

import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.money.models import MoneySetting

PREFIX = "site:"
TEXT_KEYS = ("company_name", "company_address", "gstin", "contact_email", "grievance_name", "grievance_email",
             "grievance_phone", "data_contact_email", "legal_effective_date", "jurisdiction")  # fmt: skip
NUMBER_KEYS = ("grievance_ack_hours", "grievance_resolve_days")  # unset = no due time


def values(db: Session) -> dict:
    rows = db.scalars(select(MoneySetting).where(MoneySetting.key.startswith(PREFIX)))
    return {r.key.removeprefix(PREFIX): json.loads(r.value) for r in rows}
