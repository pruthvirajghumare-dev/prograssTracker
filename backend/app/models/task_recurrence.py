from sqlalchemy import (
    Column,
    Integer,
    Enum,
    Date,
    DateTime,
    TIMESTAMP,
    ForeignKey,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.mysql import JSON, TINYINT

from app.db.session import Base


class TaskRecurrence(Base):
    __tablename__ = "task_recurrence"

    recurrence_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    task_id = Column(
        Integer,
        ForeignKey(
            "tasks.task_id",
            name="fk_recurrence_task",
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    recurrence_type = Column(
        Enum("daily", "weekly", "monthly", "custom"),
        nullable=False,
    )

    interval_value = Column(
        Integer,
        nullable=True,
        server_default=text("1"),
    )

    selected_days = Column(
        JSON,
        nullable=True,
    )

    start_date = Column(
        Date,
        nullable=False,
    )

    end_date = Column(
        Date,
        nullable=True,
    )

    next_occurrence = Column(
        DateTime,
        nullable=True,
    )

    is_active = Column(
        TINYINT(1),
        nullable=True,
        server_default=text("1"),
    )

    created_at = Column(
        TIMESTAMP,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    __table_args__ = (
        UniqueConstraint(
            "task_id",
            name="unique_task_recurrence",
        ),
    )