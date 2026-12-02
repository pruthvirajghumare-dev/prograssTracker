from sqlalchemy import (
    Column,
    Integer,
    String,
    Enum,
    Time,
    TIMESTAMP,
    ForeignKey,
    UniqueConstraint,
    text,
    FetchedValue,
)

from sqlalchemy.dialects.mysql import TINYINT

from app.db.session import Base


class UserSetting(Base):
    __tablename__ = "user_settings"

    settings_id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(
        Integer,
        ForeignKey("users.user_id", name="fk_settings_user", ondelete="CASCADE"),
        nullable=False,
    )

    theme = Column(
        Enum("dark", "light"),
        nullable=True,
        server_default=text("'dark'"),
    )

    email_notifications = Column(
        TINYINT(1),
        nullable=True,
        server_default=text("1"),
    )

    sms_notifications = Column(
        TINYINT(1),
        nullable=True,
        server_default=text("1"),
    )

    push_notifications = Column(
        TINYINT(1),
        nullable=True,
        server_default=text("1"),
    )

    daily_reminder = Column(
        TINYINT(1),
        nullable=True,
        server_default=text("0"),
    )

    reminder_time = Column(Time, nullable=True)

    timezone = Column(
        String(50),
        nullable=True,
        server_default=text("'Asia/Kolkata'"),
    )

    language = Column(
        String(20),
        nullable=True,
        server_default=text("'en'"),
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
        UniqueConstraint("user_id", name="unique_user_settings"),
    )