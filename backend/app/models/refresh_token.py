from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    TIMESTAMP,
    ForeignKey,
    Index,
    text,
)

from app.db.session import Base


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    token_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    user_id = Column(
        Integer,
        ForeignKey(
            "users.user_id",
            name="fk_refresh_token_user",
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    token_hash = Column(
        String(255),
        nullable=False,
        unique=True,
    )

    expires_at = Column(
        DateTime,
        nullable=False,
    )

    revoked_at = Column(
        DateTime,
        nullable=True,
    )

    replaced_by_token_id = Column(
        Integer,
        ForeignKey(
            "refresh_tokens.token_id",
            name="fk_refresh_token_replaced_by",
            ondelete="SET NULL",
        ),
        nullable=True,
    )

    created_at = Column(
        TIMESTAMP,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    __table_args__ = (
        Index("idx_refresh_token_user", "user_id"),
        Index("idx_refresh_token_expires_at", "expires_at"),
    )
