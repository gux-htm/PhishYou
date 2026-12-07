"""Forward-only tenant-scoped offline detector provenance and comparisons."""
from alembic import op
import sqlalchemy as sa

revision = 'd7e15f470003'
down_revision = 'c4ef061ba002'
branch_labels = None
depends_on = None


def base_columns():
    return [sa.Column('id', sa.String(36), primary_key=True),
            sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id'), nullable=False),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=False)]


def link(field, table):
    return sa.ForeignKeyConstraint(['organization_id', field], [f'{table}.organization_id', f'{table}.id'])


def upgrade():
    op.create_table('scenario_label_reviews', *base_columns(),
                    sa.Column('scenario_id', sa.String(36), nullable=False),
                    sa.Column('reviewer_id', sa.String(36), nullable=False),
                    sa.Column('family_id', sa.String(36), nullable=False),
                    sa.Column('scenario_version', sa.Integer(), nullable=False),
                    sa.Column('language', sa.String(12), nullable=False),
                    sa.Column('label', sa.String(20), nullable=False),
                    sa.Column('input_digest', sa.String(64), nullable=False),
                    sa.Column('version_digest', sa.String(64), nullable=False),
                    sa.Column('notice_version', sa.String(40), nullable=False),
                    sa.UniqueConstraint('organization_id', 'id', name='uq_scenario_label_reviews_tenant_id'),
                    sa.UniqueConstraint('organization_id', 'scenario_id', 'language'),
                    link('scenario_id', 'scenarios'), link('reviewer_id', 'users'))
    op.create_table('detector_predictions', *base_columns(),
                    sa.Column('exercise_id', sa.String(36), nullable=False),
                    sa.Column('assignment_id', sa.String(36), nullable=False),
                    sa.Column('scenario_id', sa.String(36), nullable=False),
                    sa.Column('language', sa.String(12), nullable=False),
                    sa.Column('phase', sa.String(20), nullable=False),
                    sa.Column('model_version', sa.String(80), nullable=False),
                    sa.Column('model_digest', sa.String(64), nullable=False),
                    sa.Column('threshold', sa.Float(), nullable=False),
                    sa.Column('input_digest', sa.String(64), nullable=False),
                    sa.Column('predicted_label', sa.String(20), nullable=False),
                    sa.Column('model_score', sa.Float(), nullable=False),
                    sa.Column('rules_version', sa.String(40), nullable=False),
                    sa.Column('rules_label', sa.String(20), nullable=False),
                    sa.Column('rules_signals', sa.JSON(), nullable=False),
                    sa.Column('ground_truth', sa.JSON(), nullable=False),
                    sa.UniqueConstraint('organization_id', 'id', name='uq_detector_predictions_tenant_id'),
                    sa.UniqueConstraint('organization_id', 'exercise_id', 'scenario_id', 'model_version'),
                    link('exercise_id', 'exercises'), link('assignment_id', 'assignments'), link('scenario_id', 'scenarios'))
    op.create_table('detector_evaluations', *base_columns(),
                    sa.Column('kind', sa.String(20), nullable=False),
                    sa.Column('model_version', sa.String(80), nullable=False),
                    sa.Column('model_digest', sa.String(64), nullable=False),
                    sa.Column('threshold', sa.Float(), nullable=False),
                    sa.Column('dataset_version', sa.String(80), nullable=False),
                    sa.Column('dataset_digest', sa.String(64), nullable=False),
                    sa.Column('provenance', sa.JSON(), nullable=False),
                    sa.Column('counts', sa.JSON(), nullable=False),
                    sa.Column('metrics', sa.JSON(), nullable=False),
                    sa.Column('limitations', sa.JSON(), nullable=False),
                    sa.UniqueConstraint('organization_id', 'id', name='uq_detector_evaluations_tenant_id'),
                    sa.UniqueConstraint('organization_id', 'kind', 'model_digest', 'dataset_digest'))
    for table in ('scenario_label_reviews', 'detector_predictions', 'detector_evaluations'):
        op.create_index(f'ix_{table}_organization_id', table, ['organization_id'])


def downgrade():
    raise RuntimeError('Offline detector migration is forward-only. Restore an operator backup if required.')
