"""
PitchPilot AI — Subscription (billing) Endpoints

Razorpay subscription lifecycle: create, get current plan, change plan, and
cancel. Plan definitions come from Settings.RAZORPAY_PLANS.
"""

from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.config import get_settings
from app.core.database import get_db
from app.core.deps import get_current_org, get_current_user
from app.core.scoping import organizational_scope
from app.core.serializers import subscription_dict
from app.models.user import User
from app.models.subscription import (
    Subscription,
    SubscriptionPlan,
    SubscriptionStatus,
)
from app.models.organization import Organization
from app.services.payment_service import payment_service

router = APIRouter()
settings = get_settings()

VALID_PLANS = {plan for plan in settings.RAZORPAY_PLANS}


class PlanRequest(BaseModel):
    plan: str


@router.get("/plans")
async def list_plans() -> Dict[str, Any]:
    """Public pricing-tier contract (replaces hardcoded plan ids in the client)."""
    return {
        key: {
            "name": plan.name,
            "plan_id": plan.plan_id,
            "amount": plan.amount,
            "currency": plan.currency,
            "billing_cycle": plan.billing_cycle,
        }
        for key, plan in settings.RAZORPAY_PLANS.items()
    }


async def _get_current_subscription(db: AsyncSession, current_user: User, org: Organization | None) -> Subscription | None:
    result = await db.execute(
        select(Subscription)
        .where(organizational_scope(Subscription, current_user, org))
        .order_by(Subscription.created_at.desc())
        .limit(1)
    )
    return result.scalar_one_or_none()


@router.get("/current")
async def get_current(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org: Organization | None = Depends(get_current_org),
) -> Any:
    sub = await _get_current_subscription(db, current_user, org)
    if not sub:
        raise HTTPException(status_code=404, detail="No subscription found")
    return subscription_dict(sub)


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_subscription(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org: Organization | None = Depends(get_current_org),
    body: PlanRequest,
) -> Any:
    """
    Create a subscription for a paid plan (or ensure a FREE plan exists).
    Returns a Razorpay hosted-checkout URL to redirect the user to.
    """
    if body.plan not in VALID_PLANS:
        raise HTTPException(status_code=422, detail=f"Invalid plan. Choose from {sorted(VALID_PLANS)}")

    plan_def = settings.RAZORPAY_PLANS[body.plan]
    scope = org.id if org else None

    existing = await _get_current_subscription(db, current_user, org)
    if existing and existing.plan == body.plan and existing.status != SubscriptionStatus.CANCELLED:
        return subscription_dict(existing)

    if body.plan == "free":
        # FREE needs no Razorpay subscription.
        sub = Subscription(
            user_id=current_user.id,
            org_id=scope,
            plan=SubscriptionPlan.FREE,
            status=SubscriptionStatus.ACTIVE,
            amount=0.0,
            currency=plan_def.currency,
        )
        db.add(sub)
        await db.commit()
        await db.refresh(sub)
        return subscription_dict(sub)

    if not plan_def.plan_id:
        raise HTTPException(
            status_code=500,
            detail=f"Razorpay plan id not configured for '{body.plan}'",
        )

    try:
        rzp = payment_service.create_subscription(
            plan_id=plan_def.plan_id,
            customer_email=current_user.email,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Razorpay subscription failed: {str(e)}")

    sub = Subscription(
        user_id=current_user.id,
        org_id=scope,
        plan=body.plan,
        status=SubscriptionStatus.ACTIVE,
        razorpay_subscription_id=rzp.get("id"),
        razorpay_plan_id=plan_def.plan_id,
        amount=plan_def.amount,
        currency=plan_def.currency,
    )
    db.add(sub)
    await db.commit()
    await db.refresh(sub)

    return {
        "subscription_id": sub.id,
        "razorpay_subscription_id": sub.razorpay_subscription_id,
        "plan": sub.plan,
        "payment_url": rzp.get("short_url"),
    }


@router.post("/change")
async def change_plan(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org: Organization | None = Depends(get_current_org),
    body: PlanRequest,
) -> Any:
    """
    Upgrade/downgrade to a new plan: cancel any active Razorpay subscription
    (at cycle end) and create a new one.
    """
    if body.plan not in VALID_PLANS:
        raise HTTPException(status_code=422, detail=f"Invalid plan. Choose from {sorted(VALID_PLANS)}")

    current = await _get_current_subscription(db, current_user, org)

    # If they're already on this plan and it's active, nothing to do.
    if current and current.plan == body.plan and current.status == SubscriptionStatus.ACTIVE:
        return subscription_dict(current)

    # Cancel any active Razorpay-backed subscription first.
    if current and current.status == SubscriptionStatus.ACTIVE and current.razorpay_subscription_id:
        try:
            payment_service.cancel_subscription(current.razorpay_subscription_id)
        except Exception:  # noqa: BLE001 - best-effort cancel
            print(f"[subs] cancel of {current.razorpay_subscription_id} failed")
        current.status = SubscriptionStatus.CANCELLED

    new_sub = await _create_paid_or_run(db, current_user, org, body.plan)
    db.add(new_sub)
    await db.commit()
    await db.refresh(new_sub)
    return subscription_dict(new_sub)


async def _create_paid_or_run(
    db: AsyncSession,
    current_user: User,
    org: Organization | None,
    plan_key: str,
) -> Subscription:
    plan_def = settings.RAZORPAY_PLANS[plan_key]
    scope = org.id if org else None

    if plan_key == "free" or not plan_def.plan_id:
        return Subscription(
            user_id=current_user.id,
            org_id=scope,
            plan=plan_key,
            status=SubscriptionStatus.ACTIVE,
            amount=plan_def.amount,
            currency=plan_def.currency,
        )

    rzp = payment_service.create_subscription(
        plan_id=plan_def.plan_id,
        customer_email=current_user.email,
    )
    return Subscription(
        user_id=current_user.id,
        org_id=scope,
        plan=plan_key,
        status=SubscriptionStatus.ACTIVE,
        razorpay_subscription_id=rzp.get("id"),
        razorpay_plan_id=plan_def.plan_id,
        amount=plan_def.amount,
        currency=plan_def.currency,
    )


@router.post("/cancel")
async def cancel_subscription(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org: Organization | None = Depends(get_current_org),
) -> Any:
    current = await _get_current_subscription(db, current_user, org)
    if not current:
        raise HTTPException(status_code=404, detail="No active subscription")

    if current.razorpay_subscription_id:
        try:
            payment_service.cancel_subscription(current.razorpay_subscription_id)
        except Exception:  # noqa: BLE001
            print(f"[subs] cancel of {current.razorpay_subscription_id} failed")

    current.status = SubscriptionStatus.CANCELLED
    current.cancelled_at = current.updated_at
    await db.commit()
    await db.refresh(current)
    return subscription_dict(current)