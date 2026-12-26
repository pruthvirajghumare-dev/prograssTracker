"""Add recurrence linkage to generated task occurrences."""

from alembic import op
import sqlalchemy as sa


revision = "d4e8a91c2f60"
down_revision = "c7d2e91a4f60"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "tasks",
        sa.Column("recurrence_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "tasks",
        sa.Column("occurrence_date", sa.Date(), nullable=True),
    )
    op.create_foreign_key(
        "fk_task_occurrence_recurrence",
        "tasks",
        "task_recurrence",
        ["recurrence_id"],
        ["recurrence_id"],
        ondelete="CASCADE",
    )
    op.create_unique_constraint(
        "uq_task_recurrence_occurrence_date",
        "tasks",
        ["recurrence_id", "occurrence_date"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_task_recurrence_occurrence_date",
        "tasks",
        type_="unique",
    )
    op.drop_constraint(
        "fk_task_occurrence_recurrence",
        "tasks",
        type_="foreignkey",
    )
    op.drop_column("tasks", "occurrence_date")
    op.drop_column("tasks", "recurrence_id")
