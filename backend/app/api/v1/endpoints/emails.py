"""
PitchPilot AI — Email Generation Endpoints
"""

from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.models.generated_document import GeneratedDocument
from app.models.ai_usage import AIUsage
from app.services.ai_service import ai_service

router = APIRouter()

class EmailCreate(BaseModel):
    email_type: str # follow_up, payment_reminder, cold_outreach, upsell
    recipient_name: str
    context: str
    tone: str = "professional"

@router.post("/generate", status_code=status.HTTP_201_CREATED)
async def generate_email(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    email_in: EmailCreate
) -> Any:
    """
    Generate a professional email using AI.
    """
    try:
        content = await ai_service.generate_email(
            email_type=email_in.email_type,
            recipient_name=email_in.recipient_name,
            context=email_in.context,
            tone=email_in.tone
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Email generation failed: {str(e)}"
        )

    # Store in history
    doc = GeneratedDocument(
        user_id=current_user.id,
        doc_type="email",
        title=f"{email_in.email_type.replace('_', ' ').title()} to {email_in.recipient_name}",
        content=content,
        input_params=email_in.model_dump_json()
    )
    db.add(doc)
    
    # Track usage
    usage = AIUsage(
        user_id=current_user.id,
        feature="email_generator",
        model_used="gpt-4o",
        input_summary=f"{email_in.email_type} for {email_in.recipient_name}"
    )
    db.add(usage)
    
    await db.commit()
    await db.refresh(doc)
    
    return {
        "id": doc.id,
        "content": content,
        "title": doc.title
    }
