from sqlalchemy import (
    Column,
    Integer,
    Enum,
    TIMESTAMP,
    ForeignKey,
    UniqueConstraint,
    text,
)

from app.db.session import Base


class HabitSchedule(Base):
    __tablename__ = "habit_schedules"

    schedule_id = Column(Integer, primary_key=True, autoincrement=True)

    habit_id = Column(
        Integer,
        ForeignKey("habits.habit_id", name="fk_schedule_habit", ondelete="CASCADE"),
        nullable=False,
    )

    day_of_week = Column(
        Enum(
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday",
        ),
        nullable=False,
    )

    created_at = Column(
        TIMESTAMP,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    __table_args__ = (
        UniqueConstraint("habit_id", "day_of_week", name="unique_habit_day"),
    )