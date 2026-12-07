"""add_email_system"""
from alembic import op
import sqlalchemy as sa

revision = '0f6735d6dd58'
down_revision = 'd7e15f470003'
branch_labels = None
depends_on = None


def upgrade():
    # Email Queue Table
    op.create_table('email_queue',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('organization_id', sa.String(length=36), nullable=False),
        sa.Column('to_email', sa.String(length=255), nullable=False),
        sa.Column('from_email', sa.String(length=255), nullable=True),
        sa.Column('subject', sa.String(length=500), nullable=False),
        sa.Column('body', sa.Text(), nullable=False),
        sa.Column('campaign_id', sa.String(length=36), nullable=True),
        sa.Column('assignment_id', sa.String(length=36), nullable=True),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('message_id', sa.String(length=255), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('retry_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('sent_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['organization_id', 'campaign_id'], ['campaigns.organization_id', 'campaigns.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['organization_id', 'assignment_id'], ['assignments.organization_id', 'assignments.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_email_queue_organization_id'), 'email_queue', ['organization_id'], unique=False)
    op.create_index(op.f('ix_email_queue_status'), 'email_queue', ['status'], unique=False)
    op.create_index(op.f('ix_email_queue_campaign_id'), 'email_queue', ['campaign_id'], unique=False)
    op.create_index(op.f('ix_email_queue_message_id'), 'email_queue', ['message_id'], unique=False)
    op.create_index(op.f('ix_email_queue_created_at'), 'email_queue', ['created_at'], unique=False)

    # Email Tracking Table
    op.create_table('email_tracking',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('organization_id', sa.String(length=36), nullable=False),
        sa.Column('message_id', sa.String(length=255), nullable=False),
        sa.Column('campaign_id', sa.String(length=36), nullable=True),
        sa.Column('assignment_id', sa.String(length=36), nullable=True),
        sa.Column('event_type', sa.String(length=50), nullable=False),
        sa.Column('event_data', sa.JSON(), nullable=True),
        sa.Column('url', sa.String(length=1000), nullable=True),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.Column('user_agent', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['organization_id', 'campaign_id'], ['campaigns.organization_id', 'campaigns.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['organization_id', 'assignment_id'], ['assignments.organization_id', 'assignments.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_email_tracking_organization_id'), 'email_tracking', ['organization_id'], unique=False)
    op.create_index(op.f('ix_email_tracking_message_id'), 'email_tracking', ['message_id'], unique=False)
    op.create_index(op.f('ix_email_tracking_campaign_id'), 'email_tracking', ['campaign_id'], unique=False)
    op.create_index(op.f('ix_email_tracking_event_type'), 'email_tracking', ['event_type'], unique=False)
    op.create_index(op.f('ix_email_tracking_created_at'), 'email_tracking', ['created_at'], unique=False)
    op.create_index(op.f('ix_email_tracking_assignment_id'), 'email_tracking', ['assignment_id'], unique=False)


def downgrade():
    # Drop email_tracking table
    op.drop_index(op.f('ix_email_tracking_assignment_id'), table_name='email_tracking')
    op.drop_index(op.f('ix_email_tracking_created_at'), table_name='email_tracking')
    op.drop_index(op.f('ix_email_tracking_event_type'), table_name='email_tracking')
    op.drop_index(op.f('ix_email_tracking_campaign_id'), table_name='email_tracking')
    op.drop_index(op.f('ix_email_tracking_message_id'), table_name='email_tracking')
    op.drop_index(op.f('ix_email_tracking_organization_id'), table_name='email_tracking')
    op.drop_table('email_tracking')

    # Drop email_queue table
    op.drop_index(op.f('ix_email_queue_created_at'), table_name='email_queue')
    op.drop_index(op.f('ix_email_queue_message_id'), table_name='email_queue')
    op.drop_index(op.f('ix_email_queue_campaign_id'), table_name='email_queue')
    op.drop_index(op.f('ix_email_queue_status'), table_name='email_queue')
    op.drop_index(op.f('ix_email_queue_organization_id'), table_name='email_queue')
    op.drop_table('email_queue')
