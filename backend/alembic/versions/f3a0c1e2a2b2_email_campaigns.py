"""email campaigns and messages

Revision ID: f3a0c1e2a2b2
Revises: f3a0c1e2a1b1
Create Date: 2026-08-04 10:15:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f3a0c1e2a2b2'
down_revision: Union[str, None] = 'f3a0c1e2a1b1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'email_campaigns',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('org_id', sa.UUID(), nullable=True),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('type', sa.Enum('PAYMENT_REMINDER', 'FOLLOW_UP', 'COLD_OUTREACH', 'MANUAL', name='campaign_type', native_enum=False), nullable=False),
        sa.Column('status', sa.Enum('DRAFT', 'ACTIVE', 'PAUSED', 'COMPLETED', name='campaign_status', native_enum=False), nullable=False),
        sa.Column('follow_up_days', sa.Integer(), nullable=False),
        sa.Column('max_follow_ups', sa.Integer(), nullable=False),
        sa.Column('auto_start', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['org_id'], ['organizations.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_email_campaigns_org_id'), 'email_campaigns', ['org_id'], unique=False)
    op.create_index('ix_email_campaigns_org_status', 'email_campaigns', ['org_id', 'status'], unique=False)
    op.create_index(op.f('ix_email_campaigns_user_id'), 'email_campaigns', ['user_id'], unique=False)

    op.create_table(
        'email_messages',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('campaign_id', sa.UUID(), nullable=True),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('org_id', sa.UUID(), nullable=True),
        sa.Column('invoice_id', sa.UUID(), nullable=True),
        sa.Column('to_email', sa.String(length=255), nullable=False),
        sa.Column('subject', sa.String(length=500), nullable=False),
        sa.Column('body', sa.Text(), nullable=False),
        sa.Column('email_type', sa.String(length=50), nullable=False),
        sa.Column('status', sa.Enum('PENDING', 'SENT', 'FAILED', 'SKIPPED', name='email_send_status', native_enum=False), nullable=False),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('provider_message_id', sa.String(length=255), nullable=True),
        sa.Column('sent_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['campaign_id'], ['email_campaigns.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['invoice_id'], ['invoices.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['org_id'], ['organizations.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_email_messages_campaign_id'), 'email_messages', ['campaign_id'], unique=False)
    op.create_index(op.f('ix_email_messages_invoice_id'), 'email_messages', ['invoice_id'], unique=False)
    op.create_index(op.f('ix_email_messages_org_id'), 'email_messages', ['org_id'], unique=False)
    op.create_index('ix_email_messages_org_status', 'email_messages', ['org_id', 'status'], unique=False)
    op.create_index(op.f('ix_email_messages_user_id'), 'email_messages', ['user_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_email_messages_user_id'), table_name='email_messages')
    op.drop_index('ix_email_messages_org_status', table_name='email_messages')
    op.drop_index(op.f('ix_email_messages_org_id'), table_name='email_messages')
    op.drop_index(op.f('ix_email_messages_invoice_id'), table_name='email_messages')
    op.drop_index(op.f('ix_email_messages_campaign_id'), table_name='email_messages')
    op.drop_table('email_messages')

    op.drop_index(op.f('ix_email_campaigns_user_id'), table_name='email_campaigns')
    op.drop_index('ix_email_campaigns_org_status', table_name='email_campaigns')
    op.drop_index(op.f('ix_email_campaigns_org_id'), table_name='email_campaigns')
    op.drop_table('email_campaigns')
