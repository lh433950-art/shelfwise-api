import enum

from sqlalchemy import Column, Enum, ForeignKey, Index, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class CopyStatus(str, enum.Enum):
    AVAILABLE = "available"
    ON_LOAN = "on-loan"
    RESERVED = "reserved"
    LOST = "lost"


class Copy(Base):
    __tablename__ = "copies"
    id = Column(Integer, primary_key=True, index=True)
    book_id = Column(
        Integer, ForeignKey("books.id", ondelete="CASCADE"), nullable=False
    )
    barcode = Column(String(64), unique=True, nullable=False, index=True)
    condition = Column(String(50), nullable=False, default="good")
    status = Column(Enum(CopyStatus), nullable=False, default=CopyStatus.AVAILABLE)
    book = relationship("Book", back_populates="copies")
    loans = relationship("Loan", back_populates="copy")
    __table_args__ = (Index("ix_copies_book_status", "book_id", "status"),)
