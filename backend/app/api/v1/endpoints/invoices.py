"""
PitchPilot AI — Invoice Endpoints
"""

from typing import Any, List, Optional
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.models.invoice import Invoice, InvoiceStatus
from app.tasks.celery_app import celery_app

router = APIRouter()

class InvoiceItem(BaseModel):
    description: str
    quantity: float
    unit_price: float

class InvoiceCreate(BaseModel):
    client_name: str
    client_email: Optional[str] = None
    description: Optional[str] = None
    items: List[InvoiceItem]
    tax_rate: float = 0.0
    currency: str = "INR"
    due_date: Optional[datetime] = None

@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_invoice(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    invoice_in: InvoiceCreate
) -> Any:
    """
    Create a new invoice and trigger PDF generation.
    """
    # 1. Calculate totals
    subtotal = sum(item.quantity * item.unit_price for item in invoice_in.items)
    tax_amount = subtotal * (invoice_in.tax_rate / 100)
    total_amount = subtotal + tax_amount

    # 2. Generate invoice number (simple logic for now)
    invoice_count_result = await db.execute(select(Invoice).where(Invoice.user_id == current_user.id))
    invoice_count = len(invoice_count_result.all())
    invoice_number = f"INV-{current_user.id.hex[:4].upper()}-{invoice_count + 1:04d}"

    # 3. Create record
    import json
    db_obj = Invoice(
        user_id=current_user.id,
        invoice_number=invoice_number,
        client_name=invoice_in.client_name,
        client_email=invoice_in.client_email,
        description=invoice_in.description,
        items=json.dumps([item.model_dump() for item in invoice_in.items]),
        subtotal=subtotal,
        tax_rate=invoice_in.tax_rate,
        tax_amount=tax_amount,
        total_amount=total_amount,
        currency=invoice_in.currency,
        due_date=invoice_in.due_date,
        status=InvoiceStatus.DRAFT
    )
    db.add(db_obj)
    await db.commit()
    await db.refresh(db_obj)

    # 4. Trigger Background PDF Task
    celery_app.send_task("app.tasks.invoice_tasks.generate_invoice_pdf", args=[str(db_obj.id)])

    return db_obj

@router.get("/", response_model=List[Any])
async def list_invoices(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    List user's invoices.
    """
    result = await db.execute(
        select(Invoice)
        .where(Invoice.user_id == current_user.id)
        .order_by(Invoice.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()
