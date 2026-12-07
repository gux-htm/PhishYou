"""Anchor campaign retention to terminal time, not the planned due date."""
from alembic import op
import sqlalchemy as sa

revision = 'c4ef061ba002'
down_revision = '06f6aac96eb1'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('campaigns', sa.Column('ended_at', sa.DateTime(timezone=True), nullable=True))
    # Older terminal campaigns have no reliable closure timestamp; start retention now.
    op.execute("UPDATE campaigns SET ended_at = CURRENT_TIMESTAMP WHERE status IN ('completed', 'cancelled')")


def downgrade():
    op.drop_column('campaigns', 'ended_at')
