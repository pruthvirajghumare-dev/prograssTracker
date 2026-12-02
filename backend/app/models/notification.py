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
)

from sqlalchemy.dialects.mysql import TINYINT

from app.db.session import Base


class Notification(Base):
    __tablename__ = "notifications"

    notification_id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(
        Integer,
        ForeignKey("users.user_id", name="fk_notification_user", ondelete="CASCADE"),
        nullable=False,
    )

    notification_title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)

    notification_type = Column(
        Enum("task", "habit", "goal", "calendar", "focus", "system"),
        nullable=False,
    )

    related_id = Column(Integer, nullable=True)

    delivery_channel = Column(
        Enum("in_app", "email", "sms", "push"),
        nullable=True,
        server_default=text("'in_app'"),
    )

    scheduled_at = Column(DateTime, nullable=True)
    sent_at = Column(DateTime, nullable=True)

    is_read = Column(
        TINYINT(1),
        nullable=True,
        server_default=text("0"),
    )

    notification_status = Column(
        Enum("pending", "sent", "failed"),
        nullable=True,
        server_default=text("'pending'"),
    )

    created_at = Column(
        TIMESTAMP,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    __table_args__ = (
        Index("idx_notification_user_status", "user_id", "notification_status"),
        Index("idx_notification_scheduled", "scheduled_at"),
    )