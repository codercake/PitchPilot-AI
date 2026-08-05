"""
PitchPilot AI — Subscription Reconciliation Celery Task

Daily safety net that syncs local Subscription rows with Razorpay's
authoritative status, catching any webhook events that were missed.
"""

from datetime import datetime, timezone

from app.core.database import SessionLocal
from app.models.subscription import Subscription, SubscriptionStatus
from app.services.payment_service import payment_service
from app.tasks.celery_app import celery_app

# Razorpay subscription status -> local SubscriptionStatus
_RAZORPAY_STATUS_MAP = {
    "active": SubscriptionStatus.ACTIVE,
    "cancelled": SubscriptionStatus.CANCELLED,
    "completed": SubscriptionStatus.EXPIRED,
    "past_due": SubscriptionStatus.PAST_DUE,
    "paused": SubscriptionStatus.PAUSED,
    "halted": SubscriptionStatus.EXPIRED,
    "pending": SubscriptionStatus.TRIALING,
}


@celery_app.task(name="app.tasks.subscription_tasks.reconcile_subscriptions")
def reconcile_subscriptions():
    """Daily: sync Subscription rows with Razorpay's authoritative status."""
    db = SessionLocal()
    try:
        subs = (
            db.query(Subscription)
            .filter(Subscription.razorpay_subscription_id.isnot(None))
            .all()
        )
        synced = 0
        for sub in subs:
            try:
                remote = payment_service.client.subscription.fetch(sub.razorpay_subscription_id)
            except Exception as e:  # noqa: BLE001 - key may be a placeholder
                print(f"[subs] fetch failed for {sub.razorpay_subscription_id}: {e}")
                continue

            new_status = _RAZORPAY_STATUS_MAP.get(remote.get("status"))
            if new_status and sub.status != new_status:
                sub.status = new_status
                if new_status == SubscriptionStatus.CANCELLED:
                    sub.cancelled_at = datetime.now(timezone.utc)
                synced += 1

        db.commit()
        print(f"[subs] reconcile: {synced} subscriptions synced.")
    except Exception as e:  # noqa: BLE001
        db.rollback()
        print(f"[subs] reconcile error: {e}")
    finally:
        db.close()
