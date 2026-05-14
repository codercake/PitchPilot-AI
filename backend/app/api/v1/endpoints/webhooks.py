"""
PitchPilot AI — Webhook Handler
"""

import json
from fastapi import APIRouter, Request, Header, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.services.payment_service import payment_service
from app.models.invoice import Invoice, InvoiceStatus
from app.models.payment import Payment, PaymentStatus
from app.models.subscription import Subscription, SubscriptionStatus

router = APIRouter()

@router.post("/razorpay")
async def razorpay_webhook(
    request: Request,
    x_razorpay_signature: str = Header(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Handle incoming webhooks from Razorpay.
    """
    body = await request.body()
    
    # 1. Verify Signature
    if not payment_service.verify_webhook_signature(body, x_razorpay_signature):
        raise HTTPException(status_code=400, detail="Invalid signature")

    event_data = json.loads(body)
    event_type = event_data.get("event")

    # 2. Handle Events
    if event_type == "payment_link.paid":
        link_id = event_data["payload"]["payment_link"]["entity"]["id"]
        result = await db.execute(select(Invoice).where(Invoice.razorpay_payment_link_id == link_id))
        invoice = result.scalar_one_or_none()
        
        if invoice:
            invoice.status = InvoiceStatus.PAID
            # Record payment details if needed
            await db.commit()

    elif event_type == "subscription.activated":
        sub_id = event_data["payload"]["subscription"]["entity"]["id"]
        result = await db.execute(select(Subscription).where(Subscription.razorpay_subscription_id == sub_id))
        sub = result.scalar_one_or_none()
        
        if sub:
            sub.status = SubscriptionStatus.ACTIVE
            await db.commit()

    return {"status": "success"}
