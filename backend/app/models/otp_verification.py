from sqlalchemy import (
    Column,
    Integer,
    String,
    Enum,
    DateTime,
    TIMESTAMP,
    ForeignKey,
    Index,
    text,
)
from sqlalchemy.dialects.mysql import TINYINT

from app.db.session import Base


class OTPVerification(Base):
    __tablename__ = "otp_verifications"

    otp_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    user_id = Column(
        Integer,
        ForeignKey(
            "users.user_id",
            name="fk_otp_user",
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    verification_type = Column(
        Enum("email", "sms"),
        nullable=False,
    )

    purpose = Column(
        Enum("registration", "password_reset"),
        nullable=False,
    )

    otp_hash = Column(
        String(255),
        nullable=False,
    )

    expires_at = Column(
        DateTime,
        nullable=False,
    )

    verified_at = Column(
        DateTime,
        nullable=True,
    )

    attempts = Column(
        TINYINT(unsigned=True),
        nullable=True,
        server_default=text("0"),
    )

    is_used = Column(
        TINYINT(1),
        nullable=True,
        server_default=text("0"),
    )

    created_at = Column(
        TIMESTAMP,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    __table_args__ = (
        Index("fk_otp_user", "user_id"),
    )