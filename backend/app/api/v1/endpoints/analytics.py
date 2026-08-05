"""
PitchPilot AI — Analytics Endpoints
"""

from typing import Any, Dict, List
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.deps import get_current_org, get_current_user
from app.core.scoping import organizational_scope
from app.core.cache import cache_response
from app.models.user import User
from app.models.invoice import Invoice, InvoiceStatus
from app.models.ai_usage import AIUsage
from app.models.organization import Organization

router = APIRouter()

@router.get("/summary")
@cache_response(key_prefix="analytics_summary", expire=600) # Cache for 10 mins
async def get_analytics_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org: Organization | None = Depends(get_current_org)
) -> Any:
    """
    Get a summary of business metrics for the dashboard.
    """
    # 1. Total Revenue (Paid Invoices)
    revenue_result = await db.execute(
        select(func.sum(Invoice.total_amount))
        .where(organizational_scope(Invoice, current_user, org), Invoice.status == InvoiceStatus.PAID)
    )
    total_revenue = revenue_result.scalar() or 0.0

    # 2. AI Usage Count (Last 30 days)
    thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
    usage_result = await db.execute(
        select(func.count(AIUsage.id))
        .where(organizational_scope(AIUsage, current_user, org), AIUsage.created_at >= thirty_days_ago)
    )
    ai_usage_count = usage_result.scalar() or 0

    # 3. Invoice Status Breakdown
    status_result = await db.execute(
        select(Invoice.status, func.count(Invoice.id))
        .where(organizational_scope(Invoice, current_user, org))
        .group_by(Invoice.status)
    )
    status_breakdown = {status: count for status, count in status_result.all()}

    # 4. Revenue Trend (Last 6 months)
    # This would typically be a more complex time-series query
    
    return {
        "total_revenue": total_revenue,
        "ai_usage_30d": ai_usage_count,
        "invoice_statuses": status_breakdown,
        "currency": "INR"
    }

@router.get("/usage-stats")
async def get_usage_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org: Organization | None = Depends(get_current_org)
) -> List[Dict]:
    """
    Get daily AI usage stats for charts.
    """
    seven_days_ago = datetime.now(timezone.utc) - timedelta(days=7)

    result = await db.execute(
        select(
            func.date(AIUsage.created_at).label("day"),
            func.count(AIUsage.id).label("count")
        )
        .where(organizational_scope(AIUsage, current_user, org), AIUsage.created_at >= seven_days_ago)
        .group_by(func.date(AIUsage.created_at))
        .order_by(func.date(AIUsage.created_at))
    )
    
    return [{"day": str(row.day), "count": row.count} for row in result.all()]
