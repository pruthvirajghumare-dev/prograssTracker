from sqlalchemy import (
    Column,
    Integer,
    String,
    Enum,
    Date,
    TIMESTAMP,
    ForeignKey,
    Index,
    text,
    FetchedValue,
)

from sqlalchemy.dialects.mysql import LONGTEXT, JSON, TINYINT

from app.db.session import Base


class JournalEntry(Base):
    __tablename__ = "journal_entries"

    entry_id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(
        Integer,
        ForeignKey("users.user_id", name="fk_journal_user", ondelete="CASCADE"),
        nullable=False,
    )

    title = Column(String(200), nullable=False)
    content = Column(LONGTEXT, nullable=False)

    entry_type = Column(
        Enum("daily_journal", "learning_note", "personal_note", "achievement"),
        nullable=True,
        server_default=text("'daily_journal'"),
    )

    entry_date = Column(Date, nullable=False)
    mood = Column(String(50), nullable=True)
    tags = Column(JSON, nullable=True)

    is_favorite = Column(
        TINYINT(1),
        nullable=True,
        server_default=text("0"),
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
        Index("idx_journal_user_date", "user_id", "entry_date"),
    )