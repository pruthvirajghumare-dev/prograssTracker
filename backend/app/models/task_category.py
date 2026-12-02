from sqlalchemy import (
    Column,
    Integer,
    String,
    TIMESTAMP,
    ForeignKey,
    UniqueConstraint,
    text,
)

from app.db.session import Base


class TaskCategory(Base):
    __tablename__ = "task_categories"

    category_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    user_id = Column(
        Integer,
        ForeignKey(
            "users.user_id",
            name="fk_category_user",
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    category_name = Column(
        String(100),
        nullable=False,
    )

    color_code = Column(
        String(20),
        nullable=True,
        server_default=text("'#00BCD4'"),
    )

    created_at = Column(
        TIMESTAMP,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "category_name",
            name="unique_user_category",
        ),
    )