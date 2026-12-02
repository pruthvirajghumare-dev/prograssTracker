from sqlalchemy import (
    Column,
    Integer,
    DateTime,
    Enum,
    Text,
    TIMESTAMP,
    ForeignKey,
    Index,
    text,
)

from app.db.session import Base


class TaskCompletionHistory(Base):
    __tablename__ = "task_completion_history"

    history_id = Column(Integer, primary_key=True, autoincrement=True)

    task_id = Column(
        Integer,
        ForeignKey("tasks.task_id", name="fk_history_task", ondelete="CASCADE"),
        nullable=False,
    )

    user_id = Column(
        Integer,
        ForeignKey("users.user_id", name="fk_history_user", ondelete="CASCADE"),
        nullable=False,
    )

    completion_date = Column(DateTime, nullable=False)

    completion_status = Column(
        Enum("completed", "skipped"),
        nullable=True,
        server_default=text("'completed'"),
    )

    notes = Column(Text, nullable=True)

    created_at = Column(
        TIMESTAMP,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    __table_args__ = (
        Index("idx_history_user_date", "user_id", "completion_date"),
        Index("idx_history_task", "task_id"),
    )