from sqlalchemy import Column, Index, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Book(Base):
    __tablename__ = "books"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    author = Column(String(255), nullable=False, index=True)
    isbn = Column(String(20), unique=True, nullable=False, index=True)
    genre = Column(String(100), nullable=False, index=True)
    publication_year = Column(Integer, nullable=False)
    description = Column(Text, nullable=True)
    copies = relationship("Copy", back_populates="book", cascade="all, delete-orphan")
    reservations = relationship(
        "Reservation", back_populates="book", cascade="all, delete-orphan"
    )
    __table_args__ = (Index("ix_books_genre_author", "genre", "author"),)
