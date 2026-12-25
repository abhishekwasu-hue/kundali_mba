from datetime import timedelta
from sqlalchemy import select,func
from backend.app import db, privacy, otp, worker
from backend.app.db import OtpCode
from backend.app.money.models import WebhookEvent, IdempotencyKey
from backend.app.money import events, gateway
from backend.app.security import decrypt
import json
with db.session() as s:
    otp.issue(s,"f"*64)
    body=json.dumps({"event":"payment.captured","payload":{"payment":{"entity":{"id":"pay_ret1","order_id":"order_unknown","amount":100,"currency":"INR","email":"rohan@example.com","contact":"+919800000001"}}}}).encode()
    g=gateway.get_gateway(); events.receive(s,"razorpay",g.parse_webhook({"x-razorpay-signature":g.sign(body),"x-razorpay-event-id":"ret1"},body),body)
    later=db.now()+timedelta(days=4000)
    privacy.purge(s,later)
    print("expired otp rows after purge at +4000 days:",s.scalar(select(func.count()).select_from(OtpCode).where(OtpCode.expires_at<later)))
    rows=s.scalars(select(WebhookEvent)).all()
    print("webhook rows",len(rows),"payer email still stored:",any("rohan@example.com" in str(decrypt(r.raw_enc)) for r in rows))
    print("idempotency rows",s.scalar(select(func.count()).select_from(IdempotencyKey)))
