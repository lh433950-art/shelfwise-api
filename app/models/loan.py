from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer
from sqlalchemy.orm import relationship

from app.database import Base


class Loan(Base):
    __tablename__ = "loans"
    id = Column(Integer, primary_key=True, index=True)
    copy_id = Column(
        Integer, ForeignKey("copies.id", ondelete="RESTRICT"), nullable=False
    )
    member_id = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    borrowed_date = Column(
        DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    due_date = Column(DateTime, nullable=False)
    returned_date = Column(DateTime, nullable=True)
    copy = relationship("Copy", back_populates="loans")
    member = relationship("User", back_populates="loans")
    __table_args__ = (
        Index("ix_loans_member_returned", "member_id", "returned_date"),
        Index("ix_loans_due_date", "due_date"),
    )
