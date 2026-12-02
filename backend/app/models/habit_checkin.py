from sqlalchemy import (
    Column,
    Integer,
    Date,
    Enum,
    Text,
    TIMESTAMP,
    ForeignKey,
    UniqueConstraint,
    Index,
    text,
)

from app.db.session import Base


class HabitCheckin(Base):
    __tablename__ = "habit_checkins"

    checkin_id = Column(Integer, primary_key=True, autoincrement=True)

    habit_id = Column(
        Integer,
        ForeignKey("habits.habit_id", name="fk_checkin_habit", ondelete="CASCADE"),
        nullable=False,
    )

    user_id = Column(
        Integer,
        ForeignKey("users.user_id", name="fk_checkin_user", ondelete="CASCADE"),
        nullable=False,
    )

    checkin_date = Column(Date, nullable=False)

    status = Column(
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
        UniqueConstraint("habit_id", "checkin_date", name="unique_habit_checkin"),
        Index("idx_checkin_user_date", "user_id", "checkin_date"),
    )
