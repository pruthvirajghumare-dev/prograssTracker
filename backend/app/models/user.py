from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    Enum,
    TIMESTAMP,
    text,
    func,
    FetchedValue,
)

from app.db.session import Base


class User(Base):
    __tablename__ = "users"

    user_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    token_version = Column(
        Integer,
        nullable=False,
        server_default=text("0"),
    )

    full_name = Column(
        String(100),
        nullable=False,
    )

    email = Column(
        String(150),
        nullable=False,
        unique=True,
    )

    mobile_number = Column(
        String(15),
        nullable=False,
        unique=True,
    )

    password_hash = Column(
        String(255),
        nullable=False,
    )

    email_verified = Column(
        Boolean,
        nullable=True,
        server_default=text("0"),
    )

    mobile_verified = Column(
        Boolean,
        nullable=True,
        server_default=text("0"),
    )

    account_status = Column(
        Enum("pending", "active", "blocked", name="account_status_enum"),
        nullable=True,
        server_default=text("'pending'"),
    )

    profile_photo = Column(
        String(255),
        nullable=True,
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
        onupdate=func.current_timestamp(),
    )