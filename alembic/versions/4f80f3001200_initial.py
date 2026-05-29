"""initial

Revision ID: 4f80f3001200
Revises: 
Create Date: 2026-05-28 13:04:15.615075

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '4f80f3001200'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA IF NOT EXISTS grants_svc")

    op.create_table(
        'users',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        schema='grants_svc'
    )

    op.create_table(
        'documents',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        schema='grants_svc'
    )

    permission_enum = sa.Enum('view', 'edit', 'admin', name='permission_enum', schema='grants_svc')


    op.create_table(
        'grants',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('document_id', sa.UUID(), nullable=False),
        sa.Column('grantee_id', sa.UUID(), nullable=False),
        sa.Column('creator_id', sa.UUID(), nullable=False),
        sa.Column('permission', permission_enum, nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('revoked_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['creator_id'], ['grants_svc.users.id'], ),
        sa.ForeignKeyConstraint(['document_id'], ['grants_svc.documents.id'], ),
        sa.ForeignKeyConstraint(['grantee_id'], ['grants_svc.users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        schema='grants_svc'
    )
    op.create_index(op.f('ix_grants_svc_grants_document_id'), 'grants', ['document_id'], unique=False, schema='grants_svc')
    op.create_index(op.f('ix_grants_svc_grants_grantee_id'), 'grants', ['grantee_id'], unique=False, schema='grants_svc')

    op.execute("INSERT INTO grants_svc.users (id, name) VALUES ('00000000-0000-0000-0000-000000000001', 'Alice')")
    op.execute("INSERT INTO grants_svc.users (id, name) VALUES ('00000000-0000-0000-0000-000000000002', 'Bob')")
    op.execute("INSERT INTO grants_svc.users (id, name) VALUES ('00000000-0000-0000-0000-000000000003', 'Carol')")

    op.execute("INSERT INTO grants_svc.documents (id, name) VALUES ('11111111-1111-1111-1111-111111111111', 'Q1 Report')")
    op.execute("INSERT INTO grants_svc.documents (id, name) VALUES ('11111111-1111-1111-1111-111111111112', 'Product Roadmap')")
    op.execute("INSERT INTO grants_svc.documents (id, name) VALUES ('11111111-1111-1111-1111-111111111113', 'Budget 2026')")

def downgrade() -> None:
    op.drop_index(op.f('ix_grants_svc_grants_grantee_id'), table_name='grants', schema='grants_svc')
    op.drop_index(op.f('ix_grants_svc_grants_document_id'), table_name='grants', schema='grants_svc')
    op.drop_table('grants', schema='grants_svc')
    op.execute("DROP TYPE IF EXISTS grants_svc.permission_enum")
    op.drop_table('documents', schema='grants_svc')
    op.drop_table('users', schema='grants_svc')
    op.execute("DROP SCHEMA IF EXISTS grants_svc")
