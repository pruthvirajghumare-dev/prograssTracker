from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Enum,
    Date,
    DateTime,
    TIMESTAMP,
    Numeric,
    ForeignKey,
    Index,
    text,
    FetchedValue,
)

from app.db.session import Base


class Goal(Base):
    __tablename__ = "goals"

    goal_id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(
        Integer,
        ForeignKey("users.user_id", name="fk_goal_user", ondelete="CASCADE"),
        nullable=False,
    )

    goal_title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)

    goal_type = Column(
        Enum("short_term", "long_term"),
        nullable=True,
        server_default=text("'short_term'"),
    )

    category = Column(String(100), nullable=True)
    start_date = Column(Date, nullable=True)
    target_date = Column(Date, nullable=False)

    progress_percentage = Column(
        Numeric(5, 2),
        nullable=True,
        server_default=text("0.00"),
    )

    status = Column(
        Enum("not_started", "in_progress", "completed", "on_hold", "cancelled"),
        nullable=True,
        server_default=text("'not_started'"),
    )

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
        Index("idx_goal_user_status", "user_id", "status"),
        Index("idx_goal_target_date", "target_date"),
    )