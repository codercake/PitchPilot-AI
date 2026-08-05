"""subscription payment columns

Revision ID: f3a0c1e2a3b3
Revises: f3a0c1e2a2b2
Create Date: 2026-08-04 10:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f3a0c1e2a3b3'
down_revision: Union[str, None] = 'f3a0c1e2a2b2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Payments can now be attached to a subscription (not only an invoice).
    op.alter_column('payments', 'invoice_id', existing_type=sa.UUID(), nullable=True)
    op.add_column('payments', sa.Column('subscription_id', sa.UUID(), sa.ForeignKey('subscriptions.id', ondelete='CASCADE'), nullable=True))
    op.create_index(op.f('ix_payments_subscription_id'), 'payments', ['subscription_id'], unique=False)
    op.add_column('payments', sa.Column('purpose', sa.String(length=30), nullable=True))

    # Extend subscription_status with PAUSED (native_enum=False stores a CHECK
    # constraint named after the enum type; drop + recreate to include PAUSED).
    op.execute("ALTER TABLE subscriptions DROP CONSTRAINT IF EXISTS subscription_status")
    op.create_check_constraint(
        "subscription_status",
        "subscriptions",
        "status IN ('ACTIVE', 'CANCELLED', 'EXPIRED', 'PAST_DUE', 'TRIALING', 'PAUSED')",
    )


def downgrade() -> None:
    op.execute("ALTER TABLE subscriptions DROP CONSTRAINT IF EXISTS subscription_status")
    op.create_check_constraint(
        "subscription_status",
        "subscriptions",
        "status IN ('ACTIVE', 'CANCELLED', 'EXPIRED', 'PAST_DUE', 'TRIALING')",
    )

    op.drop_column('payments', 'purpose')
    op.drop_index(op.f('ix_payments_subscription_id'), table_name='payments')
    op.drop_column('payments', 'subscription_id')
    op.alter_column('payments', 'invoice_id', existing_type=sa.UUID(), nullable=False)
