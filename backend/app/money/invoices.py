"""Tax invoices and credit notes, numbered without gaps per financial year (April to March, India time)."""

from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.config import get_settings
from backend.app.db import User, now
from backend.app.money import billing
from backend.app.money.ledger import insert_if_missing
from backend.app.money.models import CreditNote, Invoice, InvoiceCounter, Payment, Quote, Refund
from backend.app.security import decrypt, encrypt, new_id


def financial_year(at: datetime) -> str:
    local = at + timedelta(hours=5, minutes=30)
    start = local.year if local.month >= 4 else local.year - 1
    return f"{start % 100:02d}-{(start + 1) % 100:02d}"


def next_number(db: Session, series: str, at: datetime) -> str:
    """The counter row stays locked until commit, and a rollback gives the number back: no gaps."""
    key = f"{series}/{financial_year(at)}"
    insert_if_missing(db, InvoiceCounter, fy=key, last_number=0)
    query = select(InvoiceCounter).where(InvoiceCounter.fy == key).with_for_update()
    counter = db.scalars(query.execution_options(populate_existing=True)).one()
    counter.last_number += 1
    db.flush()
    return f"{key}/{counter.last_number:06d}"


def issue(db: Session, payment: Payment, description_key: str) -> Invoice:
    quote, s, at = db.get(Quote, payment.quote_id), get_settings(), now()
    user = db.get(User, payment.user_id)
    taxable, tax, total = quote.taxable_paise, quote.tax_paise, quote.total_paise
    if payment.amount_paise != total:  # a renewal charged at another price: the invoice says what was charged
        total = payment.amount_paise
        taxable, tax, _ = billing.tax_of(total, quote.tax_rate_bps, True)
    buyer = None
    if user:
        buyer = encrypt({"email": decrypt(user.email_enc) if user.email_enc else None,
                         "phone": decrypt(user.phone_enc) if user.phone_enc else None})  # fmt: skip
    row = Invoice(
        id=new_id(), user_id=payment.user_id, payment_id=payment.id, number=next_number(db, "KM", at),
        taxable_paise=taxable, rate_bps=quote.tax_rate_bps, inclusive=quote.tax_inclusive,
        tax_paise=tax, total_paise=total, description_key=description_key,
        sac=billing.tax_setup(payment.product_type, s)[1],
        gstin=s.seller_gstin, seller_enc=encrypt({"name": s.seller_name, "address": s.seller_address}),
        buyer_enc=buyer, issued_at=at,
    )  # fmt: skip
    db.add(row)
    db.flush()
    return row


def credit_note(db: Session, payment: Payment, refund: Refund) -> CreditNote | None:
    """Tax is returned in the invoice's proportion; the last note takes what rounding left."""
    invoice = db.scalars(select(Invoice).where(Invoice.payment_id == payment.id)).first()
    if invoice is None:
        return None
    standing = select(CreditNote).join(Refund, Refund.id == CreditNote.refund_id).where(
        CreditNote.invoice_id == invoice.id, Refund.status != "failed")  # fmt: skip
    earlier = list(db.scalars(standing))
    total = refund.amount_paise
    tax = (invoice.tax_paise * total + invoice.total_paise // 2) // invoice.total_paise
    if total + sum(n.total_paise for n in earlier) >= invoice.total_paise:
        tax = invoice.tax_paise - sum(n.tax_paise for n in earlier)
    at = now()
    taxable = total - tax
    if invoice.taxable_paise + invoice.tax_paise < invoice.total_paise:  # part of it passed on to a partner, untaxed
        taxable = (invoice.taxable_paise * total + invoice.total_paise // 2) // invoice.total_paise
        if total + sum(n.total_paise for n in earlier) >= invoice.total_paise:
            taxable = invoice.taxable_paise - sum(n.taxable_paise for n in earlier)
    row = CreditNote(id=new_id(), user_id=payment.user_id, invoice_id=invoice.id, refund_id=refund.id,
                     number=next_number(db, "CN", at), taxable_paise=taxable, tax_paise=tax, total_paise=total,
                     issued_at=at)  # fmt: skip
    db.add(row)
    db.flush()
    return row


def view(db: Session, row: Invoice) -> dict:
    notes = db.scalars(select(CreditNote).where(CreditNote.invoice_id == row.id).order_by(CreditNote.number))
    return {
        "id": row.id, "number": row.number, "issued_at": row.issued_at.isoformat() + "Z",
        "description": row.description_key, "taxable_paise": row.taxable_paise, "tax_rate_bps": row.rate_bps,
        "tax_inclusive": row.inclusive, "tax_paise": row.tax_paise, "total_paise": row.total_paise,
        "currency": "INR", "sac": row.sac, "gstin": row.gstin, "seller": decrypt(row.seller_enc),
        "buyer": decrypt(row.buyer_enc) if row.buyer_enc else None,
        "credit_notes": [
            {"number": n.number, "issued_at": n.issued_at.isoformat() + "Z", "taxable_paise": n.taxable_paise,
             "tax_paise": n.tax_paise, "total_paise": n.total_paise}
            for n in notes
        ],
    }  # fmt: skip
