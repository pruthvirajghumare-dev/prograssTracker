from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Enum,
    Date,
    TIMESTAMP,
    ForeignKey,
    Index,
    text,
    FetchedValue,
)

from sqlalchemy.dialects.mysql import TINYINT

from app.db.session import Base


class Habit(Base):
    __tablename__ = "habits"

    habit_id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(
        Integer,
        ForeignKey("users.user_id", name="fk_habit_user", ondelete="CASCADE"),
        nullable=False,
    )

    habit_name = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=True)

    frequency = Column(
        Enum("daily", "weekly", "custom"),
        nullable=True,
        server_default=text("'daily'"),
    )

    target_count = Column(Integer, nullable=True, server_default=text("1"))
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)

    color_code = Column(
        String(20),
        nullable=True,
        server_default=text("'#00BCD4'"),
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

    updated_at = Column(
        TIMESTAMP,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP"),
        server_onupdate=FetchedValue(),
    )

    __table_args__ = (
        Index("idx_habit_user", "user_id"),
    )