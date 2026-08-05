"""
PitchPilot AI — Email Generation Endpoints

Handles AI email draft generation and history.
"""

from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.config import get_settings
from app.core.database import get_db
from app.core.deps import get_current_org, get_current_user
from app.core.limiter import limiter
from app.core.scoping import organizational_scope
from app.core.serializers import generated_document_dict
from app.models.user import User
from app.models.generated_document import GeneratedDocument
from app.models.ai_usage import AIUsage
from app.models.organization import Organization
from app.services.ai_service import ai_service

router = APIRouter()
settings = get_settings()


class EmailCreate(BaseModel):
    email_type: str  # follow_up, payment_reminder, cold_outreach, upsell
    recipient_name: str
    context: str
    tone: str = "professional"


@router.post("/generate", status_code=status.HTTP_201_CREATED)
@limiter.limit(lambda: settings.API_RATE_LIMIT_AI)
async def generate_email(
    *,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org: Organization | None = Depends(get_current_org),
    email_in: EmailCreate,
) -> Any:
    """
    Generate a professional email using AI.
    """
    try:
        content, usage = await ai_service.generate_email(
            email_type=email_in.email_type,
            recipient_name=email_in.recipient_name,
            context=email_in.context,
            tone=email_in.tone,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Email generation failed: {str(e)}",
        )

    # Store in history
    doc = GeneratedDocument(
        user_id=current_user.id,
        org_id=org.id if org else None,
        doc_type="email",
        title=f"{email_in.email_type.replace('_', ' ').title()} to {email_in.recipient_name}",
        content=content,
        input_params=email_in.model_dump_json(),
    )
    db.add(doc)

    # Track usage
    usage_row = AIUsage(
        user_id=current_user.id,
        org_id=org.id if org else None,
        feature="email_generator",
        model_used=settings.OPENAI_MODEL,
        input_summary=f"{email_in.email_type} for {email_in.recipient_name}",
    )
    if usage:
        usage_row.prompt_tokens = usage.get("prompt_tokens", 0)
        usage_row.completion_tokens = usage.get("completion_tokens", 0)
        usage_row.total_tokens = usage.get("total_tokens", 0)
    db.add(usage_row)

    await db.commit()
    await db.refresh(doc)

    return {
        "id": doc.id,
        "content": content,
        "title": doc.title,
        "usage": usage,
    }


@router.get("/", response_model=List[Any])
async def list_emails(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org: Organization | None = Depends(get_current_org),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    List the current user's generated email drafts (personal or org-scoped).
    """
    result = await db.execute(
        select(GeneratedDocument)
        .where(
            organizational_scope(GeneratedDocument, current_user, org),
            GeneratedDocument.doc_type == "email",
        )
        .order_by(GeneratedDocument.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return [generated_document_dict(d) for d in result.scalars().all()]
