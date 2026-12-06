from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    TIMESTAMP,
    UniqueConstraint,
    Index,
    text,
)

from app.db.session import Base


class LoginAttempt(Base):
    __tablename__ = "login_attempts"

    attempt_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    scope = Column(
        String(20),
        nullable=False,
    )

    key_hash = Column(
        String(64),
        nullable=False,
    )

    failed_attempts = Column(
        Integer,
        nullable=False,
        server_default=text("0"),
    )

    window_started_at = Column(
        DateTime,
        nullable=False,
    )

    blocked_until = Column(
        DateTime,
        nullable=True,
    )

    updated_at = Column(
        TIMESTAMP,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        server_onupdate=text("CURRENT_TIMESTAMP"),
    )

    __table_args__ = (
        UniqueConstraint(
            "scope",
            "key_hash",
            name="uq_login_attempt_scope_key",
        ),
        Index(
            "idx_login_attempt_blocked_until",
            "blocked_until",
        ),
        Index(
            "idx_login_attempt_updated_at",
            "updated_at",
        ),
    )
