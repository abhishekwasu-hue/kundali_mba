"""The partner identity and what other parts ask of the partner code (contract: plan.md)."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.partners.models import ROLES, PartnerRole, ServicePartner
from backend.app.security import new_id


def partner_of(db: Session, user_id: str) -> ServicePartner | None:
    return db.scalar(select(ServicePartner).where(ServicePartner.user_id == user_id))


def ensure_partner(db: Session, user_id: str) -> ServicePartner:
    """The account's one partner row, made if missing. The caller commits."""
    row = partner_of(db, user_id)
    if row is None:
        row = ServicePartner(id=new_id(), user_id=user_id, display_name="", photo_url="", languages="",
                             experience_years=0, kyc_status="none", public_listing=False)  # fmt: skip
        db.add(row)
    return row


def ensure_role(partner: ServicePartner, role: str) -> PartnerRole:
    """The partner's row for a role, added as `applied` if missing. The caller commits.
    For `astrologer` use consult.onboarding (an Astrologer row is needed too)."""
    if role not in ROLES:
        raise ValueError(role)
    row = partner.role(role)
    if row is None:
        row = PartnerRole(partner_id=partner.id, role=role, user_id=partner.user_id, status="applied",
                          rating_sum=0, rating_count=0)  # fmt: skip
        partner.roles.append(row)
    return row


def is_approved(partner: ServicePartner, role: str) -> bool:
    """Approved in this role, with the shared identity check done."""
    row = partner.role(role)
    return row is not None and row.status == "approved" and partner.kyc_status == "verified"
