"""organizations and org_id

Revision ID: f3a0c1e2a1b1
Revises: 57d8aa3738d4
Create Date: 2026-08-04 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f3a0c1e2a1b1'
down_revision: Union[str, None] = '57d8aa3738d4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ---- organizations ----
    op.create_table(
        'organizations',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('slug', sa.String(length=100), nullable=False),
        sa.Column('is_personal', sa.Boolean(), nullable=False),
        sa.Column('owner_user_id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['owner_user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('slug'),
    )
    op.create_index(op.f('ix_organizations_owner_user_id'), 'organizations', ['owner_user_id'], unique=False)
    op.create_index('ix_organizations_slug', 'organizations', ['slug'], unique=True)

    # ---- organization_members ----
    op.create_table(
        'organization_members',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('role', sa.Enum('OWNER', 'ADMIN', 'MEMBER', name='organization_role', native_enum=False), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('organization_id', 'user_id', name='uq_org_member'),
    )
    op.create_index(op.f('ix_organization_members_organization_id'), 'organization_members', ['organization_id'], unique=False)
    op.create_index(op.f('ix_organization_members_user_id'), 'organization_members', ['user_id'], unique=False)

    # ---- org_id on business tables (nullable = personal workspace) ----
    op.add_column('invoices', sa.Column('org_id', sa.UUID(), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=True))
    op.create_index('ix_invoices_org_id', 'invoices', ['org_id'], unique=False)

    op.add_column('generated_documents', sa.Column('org_id', sa.UUID(), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=True))
    op.create_index('ix_generated_docs_org_id', 'generated_documents', ['org_id'], unique=False)

    op.add_column('ai_usages', sa.Column('org_id', sa.UUID(), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=True))
    op.create_index('ix_ai_usages_org_id', 'ai_usages', ['org_id'], unique=False)

    op.add_column('subscriptions', sa.Column('org_id', sa.UUID(), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=True))
    op.create_index('ix_subscriptions_org_id', 'subscriptions', ['org_id'], unique=False)

    op.add_column('payments', sa.Column('org_id', sa.UUID(), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=True))
    op.create_index('ix_payments_org_id', 'payments', ['org_id'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_payments_org_id', table_name='payments')
    op.drop_column('payments', 'org_id')

    op.drop_index('ix_subscriptions_org_id', table_name='subscriptions')
    op.drop_column('subscriptions', 'org_id')

    op.drop_index('ix_ai_usages_org_id', table_name='ai_usages')
    op.drop_column('ai_usages', 'org_id')

    op.drop_index('ix_generated_docs_org_id', table_name='generated_documents')
    op.drop_column('generated_documents', 'org_id')

    op.drop_index('ix_invoices_org_id', table_name='invoices')
    op.drop_column('invoices', 'org_id')

    op.drop_index(op.f('ix_organization_members_user_id'), table_name='organization_members')
    op.drop_index(op.f('ix_organization_members_organization_id'), table_name='organization_members')
    op.drop_table('organization_members')

    op.drop_index('ix_organizations_slug', table_name='organizations')
    op.drop_index(op.f('ix_organizations_owner_user_id'), table_name='organizations')
    op.drop_table('organizations')
