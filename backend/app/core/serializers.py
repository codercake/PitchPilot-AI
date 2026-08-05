"""
PitchPilot AI — ORM → dict serializers

FastAPI treats an explicit return annotation (`-> Any`) as the response model,
which routes response serialization through pydantic's TypeAdapter. That
cannot serialize SQLAlchemy ORM objects. These helpers convert ORM instances
to plain dicts so endpoints can return JSON without a dedicated schema.
"""

from typing import Any, Optional


def invoice_dict(i: Any) -> dict:
    return {
        "id": i.id,
        "org_id": i.org_id,
        "user_id": i.user_id,
        "invoice_number": i.invoice_number,
        "client_name": i.client_name,
        "client_email": i.client_email,
        "description": i.description,
        "items": i.items,
        "subtotal": float(i.subtotal),
        "tax_rate": float(i.tax_rate),
        "tax_amount": float(i.tax_amount),
        "total_amount": float(i.total_amount),
        "currency": i.currency,
        "status": i.status.value if hasattr(i.status, "value") else i.status,
        "razorpay_payment_link_id": i.razorpay_payment_link_id,
        "razorpay_payment_link_url": i.razorpay_payment_link_url,
        "due_date": i.due_date,
        "paid_at": i.paid_at,
        "pdf_url": i.pdf_url,
        "created_at": i.created_at,
        "updated_at": i.updated_at,
    }


def subscription_dict(s: Any) -> dict:
    return {
        "id": s.id,
        "org_id": s.org_id,
        "user_id": s.user_id,
        "plan": s.plan.value if hasattr(s.plan, "value") else s.plan,
        "status": s.status.value if hasattr(s.status, "value") else s.status,
        "razorpay_subscription_id": s.razorpay_subscription_id,
        "razorpay_plan_id": s.razorpay_plan_id,
        "amount": float(s.amount),
        "currency": s.currency,
        "billing_cycle": s.billing_cycle,
        "current_period_start": s.current_period_start,
        "current_period_end": s.current_period_end,
        "cancelled_at": s.cancelled_at,
        "created_at": s.created_at,
        "updated_at": s.updated_at,
    }


def organization_dict(o: Any) -> dict:
    return {
        "id": o.id,
        "name": o.name,
        "slug": o.slug,
        "is_personal": o.is_personal,
        "owner_user_id": o.owner_user_id,
        "created_at": o.created_at,
        "updated_at": o.updated_at,
    }


def org_member_dict(m: Any) -> dict:
    return {
        "id": m.id,
        "organization_id": m.organization_id,
        "user_id": m.user_id,
        "role": m.role.value if hasattr(m.role, "value") else m.role,
        "created_at": m.created_at,
    }


def campaign_dict(c: Any) -> dict:
    return {
        "id": c.id,
        "org_id": c.org_id,
        "user_id": c.user_id,
        "name": c.name,
        "type": c.type.value if hasattr(c.type, "value") else c.type,
        "status": c.status.value if hasattr(c.status, "value") else c.status,
        "follow_up_days": c.follow_up_days,
        "max_follow_ups": c.max_follow_ups,
        "auto_start": c.auto_start,
        "created_at": c.created_at,
        "updated_at": c.updated_at,
    }


def email_message_dict(m: Any) -> dict:
    return {
        "id": m.id,
        "campaign_id": m.campaign_id,
        "org_id": m.org_id,
        "user_id": m.user_id,
        "invoice_id": m.invoice_id,
        "to_email": m.to_email,
        "subject": m.subject,
        "body": m.body,
        "email_type": m.email_type,
        "status": m.status.value if hasattr(m.status, "value") else m.status,
        "error_message": m.error_message,
        "provider_message_id": m.provider_message_id,
        "sent_at": m.sent_at,
        "created_at": m.created_at,
        "updated_at": m.updated_at,
    }


def generated_document_dict(d: Any) -> dict:
    return {
        "id": d.id,
        "org_id": d.org_id,
        "user_id": d.user_id,
        "doc_type": d.doc_type,
        "title": d.title,
        "content": d.content,
        "input_params": d.input_params,
        "metadata_json": d.metadata_json,
        "created_at": d.created_at,
    }
