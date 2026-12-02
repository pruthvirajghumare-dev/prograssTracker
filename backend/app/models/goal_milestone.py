from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Date,
    DateTime,
    Enum,
    TIMESTAMP,
    ForeignKey,
    Index,
    text,
)

from app.db.session import Base


class GoalMilestone(Base):
    __tablename__ = "goal_milestones"

    milestone_id = Column(Integer, primary_key=True, autoincrement=True)

    goal_id = Column(
        Integer,
        ForeignKey("goals.goal_id", name="fk_milestone_goal", ondelete="CASCADE"),
        nullable=False,
    )

    milestone_title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    target_date = Column(Date, nullable=True)

    status = Column(
        Enum("pending", "in_progress", "completed"),
        nullable=True,
        server_default=text("'pending'"),
    )

    completed_at = Column(DateTime, nullable=True)

    created_at = Column(
        TIMESTAMP,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    __table_args__ = (
        Index("idx_milestone_goal", "goal_id"),
    )