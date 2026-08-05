"""
PitchPilot AI — AI Generation Service

Handles communication with OpenAI for generating high-end, venture-grade 
business proposals and communications.
"""

import json
from typing import Dict, Optional, Tuple

from openai import AsyncOpenAI
from app.core.config import get_settings

settings = get_settings()


def _extract_usage(response) -> Optional[Dict[str, int]]:
    """Pull token counters out of an OpenAI response, if present."""
    if response is not None and getattr(response, "usage", None) is not None:
        return {
            "prompt_tokens": response.usage.prompt_tokens or 0,
            "completion_tokens": response.usage.completion_tokens or 0,
            "total_tokens": response.usage.total_tokens or 0,
        }
    return None

class AIService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL

    async def generate_proposal(
        self, 
        client_name: str, 
        industry: str, 
        budget: str, 
        timeline: str, 
        tone: str,
        additional_details: Optional[str] = None
    ) -> Tuple[Dict, Optional[Dict[str, int]]]:
        """
        Generates a venture-grade business proposal using OpenAI GPT-4o.

        Returns (proposal_dict, usage_dict) where usage_dict carries
        prompt/completion/total token counts (None on mock fallback).
        """
        system_prompt = (
            "You are a world-class business architect and strategist. "
            "Your goal is to generate a 'Tier-1' freelance proposal that feels like it was written by a top-tier consulting firm (McKinsey/BCG). "
            "Focus on ROI, strategic alignment, and operational excellence. "
            "Return a structured JSON object with the following schema: "
            "{ "
            "  'title': 'Cinematic project title', "
            "  'executive_summary': 'High-level value proposition (2 paragraphs)', "
            "  'strategic_vision': 'The long-term impact of this project', "
            "  'scope_of_work': ['Detailed phase 1', 'Detailed phase 2', ...], "
            "  'deliverables': ['High-impact tangible result 1', ...], "
            "  'pricing_strategy': 'Strategic justification of the budget provided', "
            "  'timeline_breakdown': 'How the schedule ensures quality', "
            "  'conclusion': 'Powerful closing statement' "
            "}"
        )

        user_prompt = (
            f"### INPUT PARAMETERS\n"
            f"Client: {client_name}\n"
            f"Vertical: {industry}\n"
            f"Capital Commitment: {budget}\n"
            f"Operational Window: {timeline}\n"
            f"Brand Voice: {tone}\n"
            f"Contextual Depth: {additional_details or 'Standard project'}\n\n"
            "Generate a proposal that emphasizes disproportionate value creation and technical precision."
        )

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.75,
                max_tokens=2500
            )
            content = response.choices[0].message.content
            return json.loads(content), _extract_usage(response)
        except Exception as e:
            if "insufficient_quota" in str(e).lower() or "429" in str(e):
                print("⚠️ OpenAI Quota Exceeded. Returning high-quality mock proposal.")
                return {
                    "title": f"Strategic Growth Initiative for {client_name}",
                    "executive_summary": "This initiative focuses on scaling operational efficiency and driving disproportionate market share through technical excellence and strategic alignment.",
                    "strategic_vision": "To establish a dominant market position by leveraging cutting-edge methodologies and ROI-focused execution.",
                    "scope_of_work": ["Phase 1: Deep Infrastructure Audit", "Phase 2: Scalable Architecture Deployment", "Phase 3: Performance Optimization & Handover"],
                    "deliverables": ["Comprehensive Technical Blueprint", "Automated Performance Dashboard", "Operational Playbook"],
                    "pricing_strategy": "Value-based pricing model designed to maximize ROI while maintaining elite delivery standards.",
                    "timeline_breakdown": "A lean 6-week sprint methodology focused on rapid deployment and iterative refinement.",
                    "conclusion": "We are poised to deliver a transformational result that aligns with your long-term capital goals."
                }, None
            raise e

    async def generate_email(
        self, 
        email_type: str,
        recipient_name: str,
        context: str,
        tone: str
    ) -> Tuple[str, Optional[Dict[str, int]]]:
        """
        Generates a high-precision business email.

        Returns (email_text, usage_dict); usage_dict is None on mock fallback.
        """
        system_prompt = (
            f"You are an elite business communications expert. Generate a {email_type} email. "
            f"The persona is a high-performing founder/consultant. Tone: {tone}. "
            "Avoid generic corporate jargon. Use 'Stripe/Linear' style communication: clean, direct, and authoritative."
        )

        user_prompt = (
            f"Recipient: {recipient_name}\n"
            f"Context: {context}\n"
            "Generate the Subject and Body. Format it beautifully with clear spacing."
        )

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7
            )
            content = response.choices[0].message.content
            return content, _extract_usage(response)
        except Exception as e:
            if "insufficient_quota" in str(e).lower() or "429" in str(e):
                print("⚠️ OpenAI Quota Exceeded. Returning mock email.")
                return f"Subject: Proposal Follow-up: High-Impact Partnership\n\nDear {recipient_name},\n\nI hope this message finds you well. Following up on our recent strategic discussion regarding {context}, I wanted to emphasize our commitment to driving transformational results for your team.\n\nOur approach is engineered to ensure rapid deployment and operational excellence. Let's schedule a brief sync to finalize the execution roadmap.\n\nBest regards,\n\nConsole Lead @ PitchPilot AI", None
            raise e

ai_service = AIService()
