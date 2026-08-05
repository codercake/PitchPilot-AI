"""
PitchPilot AI — Proposal Endpoints

Handles creation, retrieval, and AI generation of proposals.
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


class ProposalCreate(BaseModel):
    client_name: str
    industry: str
    budget: str
    timeline: str
    tone: str = "professional"
    additional_details: str | None = None


@router.post("/generate", status_code=status.HTTP_201_CREATED)
@limiter.limit(lambda: settings.API_RATE_LIMIT_AI)
async def generate_proposal(
    *,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org: Organization | None = Depends(get_current_org),
    proposal_in: ProposalCreate,
) -> Any:
    """
    Generate a new proposal using AI and store it in the database.
    """
    # 1. Call AI Service
    try:
        generated_content, usage = await ai_service.generate_proposal(
            client_name=proposal_in.client_name,
            industry=proposal_in.industry,
            budget=proposal_in.budget,
            timeline=proposal_in.timeline,
            tone=proposal_in.tone,
            additional_details=proposal_in.additional_details,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI Generation failed: {str(e)}",
        )

    # 2. Store in GeneratedDocuments
    doc = GeneratedDocument(
        user_id=current_user.id,
        org_id=org.id if org else None,
        doc_type="proposal",
        title=f"Proposal for {proposal_in.client_name}",
        content=str(generated_content),  # Storing as string/JSON
        input_params=proposal_in.model_dump_json(),
    )
    db.add(doc)

    # 3. Track AI Usage (with token counts when available)
    usage_row = AIUsage(
        user_id=current_user.id,
        org_id=org.id if org else None,
        feature="proposal_generator",
        model_used=settings.OPENAI_MODEL,
        input_summary=f"Proposal for {proposal_in.client_name} in {proposal_in.industry}",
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
        "title": doc.title,
        "content": generated_content,
        "created_at": doc.created_at,
        "usage": usage,
    }


@router.get("/", response_model=List[Any])
async def list_proposals(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org: Organization | None = Depends(get_current_org),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    List the current user's generated proposals (personal or org-scoped).
    """
    result = await db.execute(
        select(GeneratedDocument)
        .where(
            organizational_scope(GeneratedDocument, current_user, org),
            GeneratedDocument.doc_type == "proposal",
        )
        .order_by(GeneratedDocument.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return [generated_document_dict(d) for d in result.scalars().all()]
