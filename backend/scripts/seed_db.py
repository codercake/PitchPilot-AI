"""
PitchPilot AI — Database Seeding Script

Populates the database with sample data for development and testing.
"""

import asyncio
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session_factory, engine
from app.core.security import hash_password
from app.models.user import User
from app.models.invoice import Invoice, InvoiceStatus
from app.models.ai_usage import AIUsage
from app.models.generated_document import GeneratedDocument
from app.models.subscription import Subscription, SubscriptionPlan, SubscriptionStatus

async def seed_db():
    print("🚀 Starting database seeding...")
    
    async with async_session_factory() as db:
        # 1. Create a test user
        test_email = "demo@pitchpilot.ai"
        result = await db.execute(select(User).where(User.email == test_email))
        user = result.scalar_one_or_none()
        
        if not user:
            user = User(
                email=test_email,
                hashed_password=hash_password("password123"),
                full_name="Demo User",
                company_name="Freelance Pro Ltd.",
                is_active=True,
                is_verified=True
            )
            db.add(user)
            await db.flush()
            print(f"✅ User created: {test_email}")
        
        # 2. Add a Pro Subscription
        sub_result = await db.execute(select(Subscription).where(Subscription.user_id == user.id))
        if not sub_result.scalar_one_or_none():
            sub = Subscription(
                user_id=user.id,
                plan=SubscriptionPlan.PRO,
                status=SubscriptionStatus.ACTIVE,
                amount=999.00,
                current_period_end=datetime.now(timezone.utc) + timedelta(days=30)
            )
            db.add(sub)
            print("✅ Pro subscription added")

        # 3. Add Sample Proposals
        prop_count = await db.execute(select(func.count(GeneratedDocument.id)).where(GeneratedDocument.user_id == user.id))
        if prop_count.scalar() == 0:
            for i in range(5):
                doc = GeneratedDocument(
                    user_id=user.id,
                    doc_type="proposal",
                    title=f"Website Redesign - Project {i+1}",
                    content=json.dumps({"title": "Sample Proposal", "executive_summary": "This is a seeded proposal for testing."}),
                    created_at=datetime.now(timezone.utc) - timedelta(days=i*2)
                )
                db.add(doc)
            print("✅ 5 Sample proposals added")

        # 4. Add Sample Invoices
        inv_count = await db.execute(select(func.count(Invoice.id)).where(Invoice.user_id == user.id))
        if inv_count.scalar() == 0:
            for i in range(8):
                status = InvoiceStatus.PAID if i < 5 else InvoiceStatus.SENT
                invoice = Invoice(
                    user_id=user.id,
                    invoice_number=f"INV-SEED-{i+1:03d}",
                    client_name=f"Client {i+1}",
                    total_amount=15000.00 + (i * 1000),
                    status=status,
                    created_at=datetime.now(timezone.utc) - timedelta(days=i*5)
                )
                db.add(invoice)
            print("✅ 8 Sample invoices added")

        # 5. Add AI Usage History
        usage_count = await db.execute(select(func.count(AIUsage.id)).where(AIUsage.user_id == user.id))
        if usage_count.scalar() == 0:
            for i in range(20):
                usage = AIUsage(
                    user_id=user.id,
                    feature="proposal_generator",
                    created_at=datetime.now(timezone.utc) - timedelta(days=i % 7)
                )
                db.add(usage)
            print("✅ 20 AI usage records added")

        await db.commit()
    
    print("✨ Seeding complete!")

if __name__ == "__main__":
    import json
    from sqlalchemy import func
    asyncio.run(seed_db())
    engine.dispose()
