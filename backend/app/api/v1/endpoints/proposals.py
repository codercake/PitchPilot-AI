"""
PitchPilot AI — Proposal Endpoints

Handles creation, retrieval, and AI generation of proposals.
"""

from typing import Any, List
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.models.generated_document import GeneratedDocument
from app.models.ai_usage import AIUsage
from app.services.ai_service import ai_service
from pydantic import BaseModel

router = APIRouter()

class ProposalCreate(BaseModel):
    client_name: str
    industry: str
    budget: str
    timeline: str
    tone: str = "professional"
    additional_details: str = None

@router.post("/generate", status_code=status.HTTP_201_CREATED)
async def generate_proposal(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    proposal_in: ProposalCreate
) -> Any:
    """
    Generate a new proposal using AI and store it in the database.
    """
    # 1. Call AI Service
    try:
        generated_content = await ai_service.generate_proposal(
            client_name=proposal_in.client_name,
            industry=proposal_in.industry,
            budget=proposal_in.budget,
            timeline=proposal_in.timeline,
            tone=proposal_in.tone,
            additional_details=proposal_in.additional_details
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI Generation failed: {str(e)}"
        )

    # 2. Store in GeneratedDocuments
    doc = GeneratedDocument(
        user_id=current_user.id,
        doc_type="proposal",
        title=f"Proposal for {proposal_in.client_name}",
        content=str(generated_content), # Storing as string/JSON
        input_params=proposal_in.model_dump_json()
    )
    db.add(doc)
    
    # 3. Track AI Usage
    usage = AIUsage(
        user_id=current_user.id,
        feature="proposal_generator",
        model_used="gpt-4o",
        input_summary=f"Proposal for {proposal_in.client_name} in {proposal_in.industry}"
    )
    db.add(usage)
    
    await db.commit()
    await db.refresh(doc)
    
    return {
        "id": doc.id,
        "title": doc.title,
        "content": generated_content,
        "created_at": doc.created_at
    }
