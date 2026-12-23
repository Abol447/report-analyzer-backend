"""Persist completed assessments and link immutable career snapshots."""
from alembic import op
import sqlalchemy as sa

revision = 'f2b603d941a0'
down_revision = 'c91e4a730b20'
branch_labels = None
depends_on = None


def upgrade():
    identifier = sa.BigInteger().with_variant(sa.Integer(), 'sqlite')
    op.create_table('interest_assessment_results',
        sa.Column('id', identifier, primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('attempt_id', sa.String(36), nullable=False),
        sa.Column('bank_version', sa.String(30), nullable=False),
        sa.Column('result', sa.JSON(), nullable=False),
        sa.Column('completed_at', sa.DateTime(), nullable=False),
        sa.UniqueConstraint('user_id', 'attempt_id'))
    op.create_index('ix_interest_assessment_results_user_id', 'interest_assessment_results', ['user_id'])
    op.add_column('career_submissions', sa.Column('assessment_id', identifier, nullable=True))
    with op.batch_alter_table('career_submissions') as batch:
        batch.create_foreign_key('fk_career_assessment_result', 'interest_assessment_results', ['assessment_id'], ['id'], ondelete='RESTRICT')


def downgrade():
    with op.batch_alter_table('career_submissions') as batch:
        batch.drop_constraint('fk_career_assessment_result', type_='foreignkey')
        batch.drop_column('assessment_id')
    op.drop_table('interest_assessment_results')
