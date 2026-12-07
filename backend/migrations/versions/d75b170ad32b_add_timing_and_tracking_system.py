"""add_timing_and_tracking_system"""
from alembic import op
import sqlalchemy as sa

revision = 'd75b170ad32b'
down_revision = '0f6735d6dd58'
branch_labels = None
depends_on = None


def upgrade():
    # Timing Events Table
    op.create_table('timing_events',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('organization_id', sa.String(length=36), nullable=False),
        sa.Column('message_id', sa.String(length=255), nullable=False),
        sa.Column('session_id', sa.String(length=255), nullable=False),
        sa.Column('assignment_id', sa.String(length=36), nullable=True),
        sa.Column('campaign_id', sa.String(length=36), nullable=True),
        
        # Email timing
        sa.Column('email_sent_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('email_opened_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('time_to_open_seconds', sa.Numeric(), nullable=True),
        
        # Click timing
        sa.Column('link_clicked_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('time_to_click_seconds', sa.Numeric(), nullable=True),
        
        # Page timing
        sa.Column('page_loaded_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('page_exit_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('page_dwell_seconds', sa.Numeric(), nullable=True),
        sa.Column('page_visible_seconds', sa.Numeric(), nullable=True),
        
        # Interaction timing
        sa.Column('first_interaction_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('time_to_first_interaction_seconds', sa.Numeric(), nullable=True),
        sa.Column('form_submitted_at', sa.DateTime(timezone=True), nullable=True),
        
        # Mouse metrics
        sa.Column('mouse_movement_count', sa.Integer(), nullable=True),
        sa.Column('mouse_total_distance', sa.Numeric(), nullable=True),
        sa.Column('mouse_avg_velocity', sa.Numeric(), nullable=True),
        sa.Column('mouse_velocity_variance', sa.Numeric(), nullable=True),
        
        # Form metrics
        sa.Column('form_field_count', sa.Integer(), nullable=True),
        sa.Column('form_edit_count', sa.Integer(), nullable=True),
        sa.Column('form_paste_count', sa.Integer(), nullable=True),
        sa.Column('form_completion_seconds', sa.Numeric(), nullable=True),
        
        # Anomaly flags
        sa.Column('is_automated_tool', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('is_user_aware', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('has_stress_indicators', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('anomaly_score', sa.Numeric(), nullable=True),
        
        # Raw event data
        sa.Column('events_json', sa.JSON(), nullable=True),
        sa.Column('form_interactions_json', sa.JSON(), nullable=True),
        
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['organization_id', 'campaign_id'], ['campaigns.organization_id', 'campaigns.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['organization_id', 'assignment_id'], ['assignments.organization_id', 'assignments.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_timing_events_organization_id'), 'timing_events', ['organization_id'], unique=False)
    op.create_index(op.f('ix_timing_events_message_id'), 'timing_events', ['message_id'], unique=False)
    op.create_index(op.f('ix_timing_events_campaign_id'), 'timing_events', ['campaign_id'], unique=False)
    op.create_index(op.f('ix_timing_events_anomaly_score'), 'timing_events', ['anomaly_score'], unique=False)

    # Timing Baselines Table
    op.create_table('timing_baselines',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('organization_id', sa.String(length=36), nullable=False),
        sa.Column('user_id', sa.String(length=36), nullable=True),
        
        # Baseline metrics
        sa.Column('avg_time_to_open', sa.Numeric(), nullable=True),
        sa.Column('std_time_to_open', sa.Numeric(), nullable=True),
        sa.Column('avg_time_to_click', sa.Numeric(), nullable=True),
        sa.Column('std_time_to_click', sa.Numeric(), nullable=True),
        sa.Column('avg_page_dwell', sa.Numeric(), nullable=True),
        sa.Column('std_page_dwell', sa.Numeric(), nullable=True),
        
        # Percentiles
        sa.Column('time_to_open_p50', sa.Numeric(), nullable=True),
        sa.Column('time_to_open_p75', sa.Numeric(), nullable=True),
        sa.Column('time_to_open_p90', sa.Numeric(), nullable=True),
        sa.Column('time_to_click_p50', sa.Numeric(), nullable=True),
        sa.Column('time_to_click_p75', sa.Numeric(), nullable=True),
        sa.Column('time_to_click_p90', sa.Numeric(), nullable=True),
        
        # Sample size
        sa.Column('sample_count', sa.Integer(), nullable=False, server_default='0'),
        
        # Time range
        sa.Column('baseline_start_date', sa.Date(), nullable=True),
        sa.Column('baseline_end_date', sa.Date(), nullable=True),
        
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['organization_id', 'user_id'], ['users.organization_id', 'users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('organization_id', 'user_id', name='uq_timing_baselines_org_user')
    )
    op.create_index(op.f('ix_timing_baselines_organization_id'), 'timing_baselines', ['organization_id'], unique=False)
    op.create_index(op.f('ix_timing_baselines_user_id'), 'timing_baselines', ['user_id'], unique=False)

    # Resistance Signals Table
    op.create_table('resistance_signals',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('organization_id', sa.String(length=36), nullable=False),
        sa.Column('user_id', sa.String(length=36), nullable=False),
        sa.Column('assignment_id', sa.String(length=36), nullable=False),
        sa.Column('campaign_id', sa.String(length=36), nullable=False),
        
        # Resistance scoring
        sa.Column('resistance_score', sa.Numeric(), nullable=False),
        sa.Column('resistance_level', sa.String(length=20), nullable=False),  # low, medium, high
        sa.Column('shows_resistance', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('confidence', sa.Numeric(), nullable=False),
        
        # Signal breakdown
        sa.Column('temporal_score', sa.Numeric(), nullable=True),
        sa.Column('interaction_score', sa.Numeric(), nullable=True),
        sa.Column('data_quality_score', sa.Numeric(), nullable=True),
        sa.Column('historical_score', sa.Numeric(), nullable=True),
        sa.Column('sentiment_score', sa.Numeric(), nullable=True),
        
        # Detailed indicators
        sa.Column('indicators', sa.JSON(), nullable=True),
        sa.Column('contributing_factors', sa.JSON(), nullable=True),
        
        # Classification
        sa.Column('behavior_type', sa.String(length=50), nullable=True),  # active_resistance, passive_resistance, gaming, learned_helplessness
        
        # Recommendations
        sa.Column('recommendation', sa.Text(), nullable=True),
        
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['organization_id', 'user_id'], ['users.organization_id', 'users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['organization_id', 'assignment_id'], ['assignments.organization_id', 'assignments.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['organization_id', 'campaign_id'], ['campaigns.organization_id', 'campaigns.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_resistance_signals_organization_id'), 'resistance_signals', ['organization_id'], unique=False)
    op.create_index(op.f('ix_resistance_signals_user_id'), 'resistance_signals', ['user_id'], unique=False)
    op.create_index(op.f('ix_resistance_signals_campaign_id'), 'resistance_signals', ['campaign_id'], unique=False)
    op.create_index(op.f('ix_resistance_signals_resistance_level'), 'resistance_signals', ['resistance_level'], unique=False)


def downgrade():
    # Drop resistance_signals table
    op.drop_index(op.f('ix_resistance_signals_resistance_level'), table_name='resistance_signals')
    op.drop_index(op.f('ix_resistance_signals_campaign_id'), table_name='resistance_signals')
    op.drop_index(op.f('ix_resistance_signals_user_id'), table_name='resistance_signals')
    op.drop_index(op.f('ix_resistance_signals_organization_id'), table_name='resistance_signals')
    op.drop_table('resistance_signals')

    # Drop timing_baselines table
    op.drop_index(op.f('ix_timing_baselines_user_id'), table_name='timing_baselines')
    op.drop_index(op.f('ix_timing_baselines_organization_id'), table_name='timing_baselines')
    op.drop_table('timing_baselines')

    # Drop timing_events table
    op.drop_index(op.f('ix_timing_events_anomaly_score'), table_name='timing_events')
    op.drop_index(op.f('ix_timing_events_campaign_id'), table_name='timing_events')
    op.drop_index(op.f('ix_timing_events_message_id'), table_name='timing_events')
    op.drop_index(op.f('ix_timing_events_organization_id'), table_name='timing_events')
    op.drop_table('timing_events')
