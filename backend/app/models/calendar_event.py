from sqlalchemy import (
    Column,
    Integer,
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


class CalendarEvent(Base):
    __tablename__ = "calendar_events"

    event_id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(
        Integer,
        ForeignKey("users.user_id", name="fk_event_user", ondelete="CASCADE"),
        nullable=False,
    )

    event_title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)

    event_type = Column(
        Enum("personal", "meeting", "deadline", "other"),
        nullable=True,
        server_default=text("'personal'"),
    )

    start_datetime = Column(DateTime, nullable=False)
    end_datetime = Column(DateTime, nullable=True)
    location = Column(String(255), nullable=True)
    reminder_minutes = Column(Integer, nullable=True)

    is_all_day = Column(
        TINYINT(1),
        nullable=True,
        server_default=text("0"),
    )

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
        Index("idx_event_user_date", "user_id", "start_datetime"),
    )