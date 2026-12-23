"""Add confirmed career snapshots and ordered child collections."""
from alembic import op
import sqlalchemy as sa

revision = 'c91e4a730b20'
down_revision = 'd26af024e425'
branch_labels = None
depends_on = None


def upgrade():
    identifier = sa.BigInteger().with_variant(sa.Integer(), 'sqlite')
    columns = [sa.Column('id', identifier, primary_key=True), sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False), sa.Column('revision', sa.Integer(), nullable=False), sa.Column('form_version', sa.SmallInteger(), nullable=False), sa.Column('age', sa.SmallInteger(), nullable=False)]
    for name, length in [('gender', 10), ('location', 255), ('highest_qualification', 30), ('stream', 255), ('current_academic_level', 255), ('preferred_work_style', 20), ('work_type_interest', 20), ('willing_to_relocate', 10), ('target_career_path', 500)]:
        columns.append(sa.Column(name, sa.String(length), nullable=False))
    columns.extend([sa.Column('average_value', sa.Numeric(5, 2), nullable=False), sa.Column('average_scale', sa.Numeric(5, 2), nullable=False), sa.Column('past_jobs_internships', sa.Text()), sa.Column('achievements', sa.Text()), sa.Column('confirmed_at', sa.DateTime(), nullable=False), sa.UniqueConstraint('user_id', 'revision'), sa.CheckConstraint('revision > 0'), sa.CheckConstraint('age BETWEEN 15 AND 90'), sa.CheckConstraint('average_scale IN (4,20,100) AND average_value >= 0 AND average_value <= average_scale')])
    for expression in ["gender IN ('Male','Female','Other')", "highest_qualification IN ('High School','Associate','Bachelor''s','Master''s','PhD')", "preferred_work_style IN ('Remote','Hybrid','On-site')", "work_type_interest IN ('Full-time','Part-time','Freelance','Internship')", "willing_to_relocate IN ('Yes','No','Maybe')"]:
        columns.append(sa.CheckConstraint(expression))
    op.create_table('career_submissions', *columns)
    op.create_index('ix_career_submissions_user_id', 'career_submissions', ['user_id'])
    for suffix, length in [('skills', 255), ('languages', 100), ('interests', 255), ('certifications', 500)]:
        name = 'career_submission_' + suffix
        cols = [sa.Column('id', identifier, primary_key=True), sa.Column('submission_id', identifier, sa.ForeignKey('career_submissions.id', ondelete='CASCADE'), nullable=False), sa.Column('position', sa.SmallInteger(), nullable=False), sa.CheckConstraint('position >= 0')]
        if suffix == 'certifications':
            cols.extend([sa.Column('title', sa.String(length), nullable=False), sa.UniqueConstraint('submission_id', 'position')])
        else:
            cols.extend([sa.Column('name', sa.String(length), nullable=False), sa.Column('normalized_name', sa.String(length), nullable=False)])
            category = ['category'] if suffix == 'skills' else []
            if category:
                cols.extend([sa.Column('category', sa.String(10), nullable=False), sa.CheckConstraint("category IN ('technical','soft','gained')")])
            cols.extend([sa.UniqueConstraint('submission_id', *category, 'position'), sa.UniqueConstraint('submission_id', *category, 'normalized_name')])
        op.create_table(name, *cols)
        if suffix != 'certifications':
            index = 'ix_career_skill_name' if suffix == 'skills' else f'ix_{name}_normalized_name'
            op.create_index(index, name, (['category'] if suffix == 'skills' else []) + ['normalized_name'])


def downgrade():
    for suffix in ['certifications', 'interests', 'languages', 'skills']:
        op.drop_table('career_submission_' + suffix)
    op.drop_table('career_submissions')
