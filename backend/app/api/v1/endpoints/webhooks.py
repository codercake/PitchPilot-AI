"""
PitchPilot AI — Webhook Handler

Full Razorpay event reconciliation. Every handler is idempotent: payments
are keyed by razorpay_payment_id so replaying the same event never creates
a duplicate Payment row.
"""

import json
from datetime import datetime, timezone
from typing import Any, Dict

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.payment_service import payment_service
from app.models.invoice import Invoice, InvoiceStatus
from app.models.payment import Payment, PaymentStatus
from app.models.subscription import Subscription, SubscriptionStatus

router = APIRouter()


async def _get_or_create_payment(
    db: AsyncSession,
    razorpay_payment_id: str,
    defaults: Dict[str, Any],
) -> Payment:
    """Return an existing payment for this razorpay id, else create one."""
    result = await db.execute(
        select(Payment).where(Payment.razorpay_payment_id == razorpay_payment_id)
    )
    payment = result.scalar_one_or_none()
    if payment:
        return payment

    payment = Payment(
        razorpay_payment_id=razorpay_payment_id,
        status=PaymentStatus.PENDING,
        **defaults,
    )
    db.add(payment)
    await db.flush()
    return payment


def _entity(payload: Dict[str, Any], kind: str) -> Dict[str, Any]:
    return payload.get(kind, {}).get("entity", {}) or {}


def _amount_paise(amount: Any) -> float:
    try:
        return float(amount) / 100
    except (TypeError, ValueError):
        return 0.0


@router.post("/razorpay")
async def razorpay_webhook(
    request: Request,
    x_razorpay_signature: str = Header(...),
    db: AsyncSession = Depends(get_db),
):
    """Handle incoming webhooks from Razorpay (idempotent reconciliation)."""
    body = await request.body()

    # 1. Verify Signature
    if not payment_service.verify_webhook_signature(body, x_razorpay_signature):
        raise HTTPException(status_code=400, detail="Invalid signature")

    event_data = json.loads(body)
    event_type = event_data.get("event")
    payload = event_data.get("payload", {})

    # ------------------------------------------------------------------
    # One-time invoice payments (payment links)
    # ------------------------------------------------------------------
    if event_type in ("payment_link.paid", "payment_link.expired"):
        link_id = _entity(payload, "payment_link").get("id")
        inv_res = await db.execute(
            select(Invoice).where(Invoice.razorpay_payment_link_id == link_id)
        )
        invoice = inv_res.scalar_one_or_none()

        if event_type == "payment_link.paid" and invoice:
            payment_entity = _entity(payload, "payment")
            rzp_payment_id = payment_entity.get("id")
            if rzp_payment_id:
                payment = await _get_or_create_payment(
                    db,
                    rzp_payment_id,
                    {
                        "invoice_id": invoice.id,
                        "org_id": invoice.org_id,
                        "amount": _amount_paise(payment_entity.get("amount")),
                        "currency": payment_entity.get("currency") or invoice.currency,
                        "method": payment_entity.get("method"),
                        "purpose": "one_time",
                    },
                )
                payment.status = PaymentStatus.CAPTURED
            invoice.status = InvoiceStatus.PAID
            invoice.paid_at = datetime.now(timezone.utc)
        elif event_type == "payment_link.expired" and invoice:
            payment_entity = _entity(payload, "payment")
            rzp_payment_id = payment_entity.get("id")
            if rzp_payment_id:
                payment = await _get_or_create_payment(
                    db,
                    rzp_payment_id,
                    {
                        "invoice_id": invoice.id,
                        "org_id": invoice.org_id,
                        "amount": _amount_paise(payment_entity.get("amount")),
                        "currency": payment_entity.get("currency") or invoice.currency,
                        "purpose": "one_time",
                    },
                )
                payment.status = PaymentStatus.FAILED

        await db.commit()
        return {"status": "success"}

    # ------------------------------------------------------------------
    # Payment lifecycle events (orders/subscriptions share this shape)
    # ------------------------------------------------------------------
    if event_type in ("payment.authorized", "payment.captured", "payment.failed", "payment.disputed"):
        payment_entity = _entity(payload, "payment")
        rzp_payment_id = payment_entity.get("id")
        if not rzp_payment_id:
            return {"status": "success"}

        payment = await _get_or_create_payment(
            db,
            rzp_payment_id,
            {
                "amount": _amount_paise(payment_entity.get("amount")),
                "currency": payment_entity.get("currency") or "INR",
                "method": payment_entity.get("method"),
                "razorpay_order_id": payment_entity.get("order_id"),
            },
        )

        # Try to link to an invoice via stored notes if present.
        notes = payment_entity.get("notes") or {}
        if not payment.invoice_id and notes.get("invoice_id"):
            inv_res = await db.execute(
                select(Invoice).where(Invoice.id == notes["invoice_id"])
            )
            inv = inv_res.scalar_one_or_none()
            if inv:
                payment.invoice_id = inv.id
                payment.org_id = inv.org_id
                payment.purpose = "one_time"

        if event_type == "payment.authorized":
            payment.status = PaymentStatus.PENDING  # awaiting capture
        elif event_type == "payment.captured":
            payment.status = PaymentStatus.CAPTURED
            if payment.invoice_id:
                inv_res = await db.execute(
                    select(Invoice).where(Invoice.id == payment.invoice_id)
                )
                inv = inv_res.scalar_one_or_none()
                if inv:
                    inv.status = InvoiceStatus.PAID
                    inv.paid_at = datetime.now(timezone.utc)
        elif event_type == "payment.failed":
            payment.status = PaymentStatus.FAILED
        elif event_type == "payment.disputed":
            payment.status = PaymentStatus.PENDING

        await db.commit()
        return {"status": "success"}

    # ------------------------------------------------------------------
    # Subscription lifecycle events
    # ------------------------------------------------------------------
    if event_type.startswith("subscription."):
        sub_entity = _entity(payload, "subscription")
        sub_id = sub_entity.get("id")

        async def _load_subscription() -> Subscription | None:
            if not sub_id:
                return None
            res = await db.execute(
                select(Subscription).where(Subscription.razorpay_subscription_id == sub_id)
            )
            return res.scalar_one_or_none()

        sub = await _load_subscription()

        if event_type == "subscription.activated":
            if sub:
                sub.status = SubscriptionStatus.ACTIVE
                sub.current_period_start = sub_entity.get("current_start") and datetime.fromtimestamp(
                    sub_entity["current_start"], tz=timezone.utc
                )
                sub.current_period_end = sub_entity.get("current_end") and datetime.fromtimestamp(
                    sub_entity["current_end"], tz=timezone.utc
                )

        elif event_type in ("subscription.charged", "subscription.charged.retry"):
            payment_entity = _entity(payload, "payment")
            rzp_payment_id = payment_entity.get("id")
            if rzp_payment_id and sub:
                payment = await _get_or_create_payment(
                    db,
                    rzp_payment_id,
                    {
                        "subscription_id": sub.id,
                        "org_id": sub.org_id,
                        "amount": _amount_paise(payment_entity.get("amount")),
                        "currency": payment_entity.get("currency") or sub.currency,
                        "method": payment_entity.get("method"),
                        "purpose": "subscription",
                    },
                )
                if event_type == "subscription.charged":
                    payment.status = PaymentStatus.CAPTURED
                else:
                    payment.status = PaymentStatus.FAILED
                sub.status = (
                    SubscriptionStatus.ACTIVE
                    if event_type == "subscription.charged"
                    else SubscriptionStatus.PAST_DUE
                )

        elif event_type == "subscription.cancelled" and sub:
            sub.status = SubscriptionStatus.CANCELLED
            sub.cancelled_at = datetime.now(timezone.utc)

        elif event_type == "subscription.paused" and sub:
            sub.status = SubscriptionStatus.PAUSED

        elif event_type == "subscription.resumed" and sub:
            sub.status = SubscriptionStatus.ACTIVE

        await db.commit()
        return {"status": "success"}

    # ------------------------------------------------------------------
    # Refunds
    # ------------------------------------------------------------------
    if event_type.startswith("refund."):
        refund_entity = _entity(payload, "refund")
        rzp_payment_id = refund_entity.get("payment_id")
        if rzp_payment_id:
            payment_res = await db.execute(
                select(Payment).where(Payment.razorpay_payment_id == rzp_payment_id)
            )
            payment = payment_res.scalar_one_or_none()
            if payment:
                payment.status = PaymentStatus.REFUNDED
            await db.commit()

        return {"status": "success"}

    # Unhandled event type — acknowledge it so Razorpay stops retrying.
    return {"status": "success"}