from sqlalchemy import (
    Column,
    Integer,
    Date,
    UniqueConstraint,
    String,
    Text,
    Enum,
    DateTime,
    TIMESTAMP,
    ForeignKey,
    Index,
    text,
    FetchedValue,
)
from sqlalchemy.dialects.mysql import TINYINT

from app.db.session import Base


class Task(Base):
    __tablename__ = "tasks"

    task_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    user_id = Column(
        Integer,
        ForeignKey("users.user_id", name="fk_task_user", ondelete="CASCADE"),
        nullable=False,
    )

    category_id = Column(
        Integer,
        ForeignKey(
            "task_categories.category_id",
            name="fk_task_category",
            ondelete="SET NULL",
        ),
        nullable=True,
    )

    title = Column(String(200), nullable=False)

    description = Column(Text, nullable=True)

    priority = Column(
        Enum("low", "medium", "high", "urgent"),
        nullable=True,
        server_default=text("'medium'"),
    )

    status = Column(
        Enum("pending", "in_progress", "completed", "cancelled"),
        nullable=True,
        server_default=text("'pending'"),
    )

    start_date = Column(DateTime, nullable=True)

    due_date = Column(DateTime, nullable=True)

    is_recurring = Column(
        TINYINT(1),
        nullable=True,
        server_default=text("0"),
    )

    recurrence_id = Column(
        Integer,
        ForeignKey(
            "task_recurrence.recurrence_id",
            name="fk_task_occurrence_recurrence",
            ondelete="CASCADE",
        ),
        nullable=True,
    )

    occurrence_date = Column(Date, nullable=True)

    completed_at = Column(DateTime, nullable=True)

    created_at = Column(
        TIMESTAMP,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    updated_at = Column(
        TIMESTAMP,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP"),
        server_onupdate=FetchedValue(),
    )

    __table_args__ = (
        Index("fk_task_category", "category_id"),
        Index("idx_task_user_status", "user_id", "status"),
        Index("idx_task_due_date", "due_date"),
        UniqueConstraint(
            "recurrence_id",
            "occurrence_date",
            name="uq_task_recurrence_occurrence_date",
        ),
    )