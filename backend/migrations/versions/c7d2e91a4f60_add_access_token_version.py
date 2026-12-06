"""Add access token version to users."""

from alembic import op
import sqlalchemy as sa

revision = "c7d2e91a4f60"
down_revision = "b64f8ca83f56"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "token_version",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("0"),
        ),
    )


def downgrade() -> None:
    op.drop_column("users", "token_version")
