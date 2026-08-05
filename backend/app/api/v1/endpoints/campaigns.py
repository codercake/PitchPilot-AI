"""
PitchPilot AI — Email Campaign Endpoints

Manage automation campaigns (payment reminders, follow-ups, cold outreach)
and their per-message delivery history.
"""

from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.database import get_db
from app.core.deps import get_current_org, get_current_user
from app.core.scoping import organizational_scope
from app.core.serializers import campaign_dict, email_message_dict
from app.models.user import User
from app.models.campaign import (
    CampaignStatus,
    CampaignType,
    EmailCampaign,
    EmailMessage,
    EmailSendStatus,
)
from app.models.organization import Organization
from app.tasks.email_tasks import send_email

router = APIRouter()


class CampaignCreate(BaseModel):
    name: str
    type: str = "manual"  # payment_reminder | follow_up | cold_outreach | manual
    follow_up_days: int = 3
    max_follow_ups: int = 3
    auto_start: bool = True


class CampaignUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[str] = None  # draft | active | paused | completed
    follow_up_days: Optional[int] = None
    max_follow_ups: Optional[int] = None


class CampaignSendRequest(BaseModel):
    to_email: str
    subject: str
    body: str


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_campaign(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org: Organization | None = Depends(get_current_org),
    campaign_in: CampaignCreate,
) -> Any:
    """Create a new automation campaign (starts in draft)."""
    campaign = EmailCampaign(
        user_id=current_user.id,
        org_id=org.id if org else None,
        name=campaign_in.name,
        type=campaign_in.type,
        status=CampaignStatus.ACTIVE if campaign_in.auto_start else CampaignStatus.DRAFT,
        follow_up_days=campaign_in.follow_up_days,
        max_follow_ups=campaign_in.max_follow_ups,
        auto_start=campaign_in.auto_start,
    )
    db.add(campaign)
    await db.commit()
    await db.refresh(campaign)
    return campaign_dict(campaign)


@router.get("/", response_model=List[Any])
async def list_campaigns(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org: Organization | None = Depends(get_current_org),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """List the user's campaigns (newest first)."""
    result = await db.execute(
        select(EmailCampaign)
        .where(organizational_scope(EmailCampaign, current_user, org))
        .order_by(EmailCampaign.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return [campaign_dict(c) for c in result.scalars().all()]


@router.get("/{campaign_id}")
async def get_campaign(
    campaign_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org: Organization | None = Depends(get_current_org),
) -> Any:
    result = await db.execute(
        select(EmailCampaign).where(
            EmailCampaign.id == campaign_id,
            organizational_scope(EmailCampaign, current_user, org),
        )
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign_dict(campaign)


@router.patch("/{campaign_id}")
async def update_campaign(
    campaign_id: str,
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org: Organization | None = Depends(get_current_org),
    campaign_in: CampaignUpdate,
) -> Any:
    result = await db.execute(
        select(EmailCampaign).where(
            EmailCampaign.id == campaign_id,
            organizational_scope(EmailCampaign, current_user, org),
        )
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    if campaign_in.name is not None:
        campaign.name = campaign_in.name
    if campaign_in.status is not None:
        try:
            campaign.status = CampaignStatus(campaign_in.status)
        except ValueError:
            raise HTTPException(status_code=422, detail="Invalid campaign status")
    if campaign_in.follow_up_days is not None:
        campaign.follow_up_days = campaign_in.follow_up_days
    if campaign_in.max_follow_ups is not None:
        campaign.max_follow_ups = campaign_in.max_follow_ups

    await db.commit()
    await db.refresh(campaign)
    return campaign_dict(campaign)


@router.get("/{campaign_id}/emails", response_model=List[Any])
async def list_campaign_emails(
    campaign_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org: Organization | None = Depends(get_current_org),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """Delivery history for a campaign."""
    campaign_res = await db.execute(
        select(EmailCampaign).where(
            EmailCampaign.id == campaign_id,
            organizational_scope(EmailCampaign, current_user, org),
        )
    )
    if not campaign_res.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Campaign not found")

    result = await db.execute(
        select(EmailMessage)
        .where(
            EmailMessage.campaign_id == campaign_id,
            organizational_scope(EmailMessage, current_user, org),
        )
        .order_by(EmailMessage.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return [email_message_dict(m) for m in result.scalars().all()]


@router.post("/{campaign_id}/send", status_code=status.HTTP_202_ACCEPTED)
async def send_campaign_email(
    campaign_id: str,
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org: Organization | None = Depends(get_current_org),
    body_in: CampaignSendRequest,
) -> Any:
    """
    Send a one-off email as part of a campaign. Creates a delivery record and
    enqueues the SMTP send to the Celery worker.
    """
    result = await db.execute(
        select(EmailCampaign).where(
            EmailCampaign.id == campaign_id,
            organizational_scope(EmailCampaign, current_user, org),
        )
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    message = EmailMessage(
        campaign_id=campaign.id,
        user_id=current_user.id,
        org_id=campaign.org_id,
        to_email=body_in.to_email,
        subject=body_in.subject,
        body=body_in.body,
        email_type="manual",
        status=EmailSendStatus.PENDING,
    )
    db.add(message)
    await db.commit()
    await db.refresh(message)

    send_email.delay(str(message.id))

    return {"message_id": message.id, "status": "queued"}
