from sqlalchemy import (
    Column,
    Integer,
    Enum,
    DateTime,
    Text,
    TIMESTAMP,
    ForeignKey,
    Index,
    text,
)

from app.db.session import Base


class FocusSession(Base):
    __tablename__ = "focus_sessions"

    session_id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(
        Integer,
        ForeignKey("users.user_id", name="fk_focus_user", ondelete="CASCADE"),
        nullable=False,
    )

    session_type = Column(
        Enum("focus", "short_break", "long_break"),
        nullable=True,
        server_default=text("'focus'"),
    )

    planned_duration = Column(Integer, nullable=False)
    actual_duration = Column(Integer, nullable=True, server_default=text("0"))

    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=True)

    session_status = Column(
        Enum("completed", "interrupted", "cancelled"),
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
        Index("idx_focus_user_date", "user_id", "start_time"),
    )