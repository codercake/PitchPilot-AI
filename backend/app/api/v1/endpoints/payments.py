"""
PitchPilot AI — Payment Endpoints
"""

from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.deps import get_current_org, get_current_user
from app.core.scoping import organizational_scope
from app.models.user import User
from app.models.invoice import Invoice
from app.models.organization import Organization
from app.services.payment_service import payment_service

router = APIRouter()

@router.post("/invoice/{invoice_id}/pay", status_code=status.HTTP_200_OK)
async def get_payment_link(
    invoice_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org: Organization | None = Depends(get_current_org)
) -> Any:
    """
    Generate a Razorpay payment link for an invoice.
    """
    result = await db.execute(
        select(Invoice).where(
            Invoice.id == invoice_id,
            organizational_scope(Invoice, current_user, org),
        )
    )
    invoice = result.scalar_one_or_none()
    
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    if invoice.razorpay_payment_link_url:
        return {"payment_url": invoice.razorpay_payment_link_url}

    try:
        link_data = payment_service.create_payment_link(
            invoice_id=str(invoice.id),
            amount=float(invoice.total_amount),
            currency=invoice.currency,
            customer_name=invoice.client_name,
            customer_email=invoice.client_email or ""
        )
        
        # Update invoice with link info
        invoice.razorpay_payment_link_id = link_data["id"]
        invoice.razorpay_payment_link_url = link_data["short_url"]
        await db.commit()
        
        return {"payment_url": link_data["short_url"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
