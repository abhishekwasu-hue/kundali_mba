"""Attributes of `Astrologer` that live in `service_partners` or in its `astrologer` role. On an instance they read and
write the related row; in a query they are a correlated subquery, so `where(Astrologer.status == ...)` still works.
A bulk `update(Astrologer)` cannot set them: update `ServicePartner` / `PartnerRole` instead."""

from sqlalchemy import select
from sqlalchemy.ext.hybrid import hybrid_property

from backend.app.partners.models import PartnerRole, ServicePartner

IDENTITY = ("display_name", "photo_url", "languages", "experience_years", "bio_enc", "kyc_status",
            "linked_account_id", "bank_enc", "pan_enc", "public_listing")  # fmt: skip
PER_ROLE = ("status", "verified_at", "commission_bps", "rating_sum", "rating_count")
ROLE = "astrologer"


def identity(name: str) -> hybrid_property:
    def get(self):
        return getattr(self.partner, name)

    def put(self, value):
        setattr(self.partner, name, value)

    def query(cls):
        found = select(getattr(ServicePartner, name)).where(ServicePartner.id == cls.partner_id)
        return found.correlate(cls.__table__).scalar_subquery()

    get.__name__ = name
    return hybrid_property(get, fset=put, expr=query)


def per_role(name: str) -> hybrid_property:
    def get(self):
        return getattr(self.partner.role(ROLE), name)

    def put(self, value):
        setattr(self.partner.role(ROLE), name, value)

    def query(cls):
        found = select(getattr(PartnerRole, name)).where(
            PartnerRole.partner_id == cls.partner_id, PartnerRole.role == ROLE
        )
        return found.correlate(cls.__table__).scalar_subquery()

    get.__name__ = name
    return hybrid_property(get, fset=put, expr=query)
