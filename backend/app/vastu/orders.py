"""Buying the Vastu report of one property, through the paid-report orders and the billing router: the price is the
catalogue's (none until the owner sets one), the worker writes the report once it is paid, and the order is listed,
invoiced, refunded and downloaded like any other (/reports/orders, /me/invoices)."""

from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import Field

from backend.app.db import now
from backend.app.deps import DB, Me, write_limit
from backend.app.flags import feature
from backend.app.money import billing, core
from backend.app.money.models import ReportOrder
from backend.app.money.routes import Id, Key, Purchase, buyer, order_view
from backend.app.security import encrypt, new_id
from backend.app.vastu import report, routes
from backend.narrator.schema import Lang

PRODUCT_ID = "vastu"  # its row in config/reports.yaml

router = APIRouter(prefix="/api/v1/vastu", tags=["V"], dependencies=[feature("vastu"), feature("vastu_report")])


class VastuOrderIn(Purchase):
    lang: Lang | None = None
    floor: int | None = Field(None, ge=-5, le=100)  # default: the property's floor, else the lowest drawn
    quote_id: Id | None = None
    pay_with: Literal["new_payment", "wallet"] = "new_payment"


@router.get("/properties/{property_id}/report")
def offer(property_id: str, db: DB, me: Me, lang: Lang = "en"):
    """The price, whether it is on sale, and this property's paid orders (the one the download serves first)."""
    row = routes.property_of(db, routes.account(me), property_id)
    price = billing.catalogue(db)[PRODUCT_ID]["price_paise"]
    return {"product_id": PRODUCT_ID, "price_paise": price, "currency": "INR", "on_sale": bool(price),
            "orders": [order_view(o) for o in report.bought(db, me.id, row.id, lang)]}  # fmt: skip


@router.post("/properties/{property_id}/report/orders", status_code=201, dependencies=[write_limit])
def create_order(property_id: str, db: DB, me: Me, body: VastuOrderIn, key: Key = None):
    buyer(routes.account(me))

    def work() -> dict:
        row = routes.writable(db, me, property_id)  # locked, under the storage consent
        floor, plan = routes.chosen_plan(db, row, body.floor)
        if not plan.get("outline"):  # nothing to report on: not sold
            raise HTTPException(409, "vastuPlanNeeded")
        if body.quote_id:
            quote = billing.take_quote(db, me.id, body.quote_id, "report", PRODUCT_ID)
        else:
            quote = billing.make_quote(
                db, me.id, "report", PRODUCT_ID, platform=body.platform, country=body.country, coupon=body.coupon,
                alternative_billing=body.alternative_billing)  # fmt: skip
            quote.used = True
        order = ReportOrder(
            id=new_id(), user_id=me.id, report_id=PRODUCT_ID, property_id=row.id, lang=body.lang or me.lang or "mr",
            status="awaiting_payment", data_enc=encrypt({"floor": floor, "as_of": str(now().date())}),
        )  # fmt: skip
        db.add(order)
        db.flush()
        if body.pay_with == "wallet":
            payment = core.pay_from_wallet(db, me, quote, order.id)
            intent = {"payment_id": payment.id, "path": "wallet", "amount_paise": payment.amount_paise}
        else:
            intent = core.create_intent(db, me, quote, order.id)[1]
        return {"order": order_view(order), "quote": billing.quote_view(quote), "payment": intent}

    return core.idempotent(db, me.id, "vastu_report_order", key,
                           {"property": property_id, **body.model_dump(mode="json")}, work)  # fmt: skip
