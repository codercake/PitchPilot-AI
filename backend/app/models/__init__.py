from typing import Optional
"""
PitchPilot AI — Database Models Package

Import all models here so Alembic can discover them via Base.metadata.
"""

from app.models.user import User
from app.models.subscription import Subscription
from app.models.invoice import Invoice
from app.models.payment import Payment
from app.models.ai_usage import AIUsage
from app.models.generated_document import GeneratedDocument
from app.models.organization import Organization, OrganizationMember, OrganizationRole
from app.models.campaign import EmailCampaign, EmailMessage, CampaignType, CampaignStatus, EmailSendStatus

__all__ = [
    "User",
    "Subscription",
    "Invoice",
    "Payment",
    "AIUsage",
    "GeneratedDocument",
    "Organization",
    "OrganizationMember",
    "OrganizationRole",
    "EmailCampaign",
    "EmailMessage",
    "CampaignType",
    "CampaignStatus",
    "EmailSendStatus",
]
