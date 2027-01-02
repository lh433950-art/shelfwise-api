from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _current_year() -> int:
    return datetime.now().year


class BookCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=150)
    author: str = Field(..., min_length=2, max_length=255)
    genre: str = Field(..., min_length=2, max_length=100)
    publication_year: int = Field(..., ge=1000)
    isbn: str | None = Field(default=None, max_length=20)
    description: str | None = Field(default=None, max_length=2000)

    @field_validator("title", "author", "genre")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Must be at least 2 characters after trimming whitespace.")
        return cleaned

    @field_validator("publication_year")
    @classmethod
    def validate_publication_year(cls, value: int) -> int:
        max_year = _current_year()
        if value > max_year:
            raise ValueError(
                f"Publication year cannot be in the future (max {max_year})."
            )
        return value

    @field_validator("isbn")
    @classmethod
    def normalize_isbn(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip().replace("-", "").replace(" ", "").upper()
        if not cleaned:
            return None
        if len(cleaned) > 20 or not cleaned.isalnum():
            raise ValueError("ISBN must be alphanumeric and at most 20 characters.")
        return cleaned


class BookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=150)
    author: str | None = Field(default=None, min_length=2, max_length=255)
    genre: str | None = Field(default=None, min_length=2, max_length=100)
    publication_year: int | None = Field(default=None, ge=1000)
    isbn: str | None = Field(default=None, max_length=20)
    description: str | None = Field(default=None, max_length=2000)

    @field_validator("title", "author", "genre")
    @classmethod
    def strip_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Must be at least 2 characters after trimming whitespace.")
        return cleaned

    @field_validator("publication_year")
    @classmethod
    def validate_publication_year(cls, value: int | None) -> int | None:
        if value is None:
            return None
        max_year = _current_year()
        if value > max_year:
            raise ValueError(
                f"Publication year cannot be in the future (max {max_year})."
            )
        return value

    @field_validator("isbn")
    @classmethod
    def normalize_isbn(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip().replace("-", "").replace(" ", "").upper()
        if not cleaned:
            return None
        if len(cleaned) > 20 or not cleaned.isalnum():
            raise ValueError("ISBN must be alphanumeric and at most 20 characters.")
        return cleaned


class BookResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    isbn: str
    genre: str
    publication_year: int
    description: str | None = None
    total_copies: int = 0
    available_copies: int = 0

    @classmethod
    def from_book_with_counts(
        cls, book: Any, total_copies: int, available_copies: int
    ) -> "BookResponse":
        return cls(
            id=book.id,
            title=book.title,
            author=book.author,
            isbn=book.isbn,
            genre=book.genre,
            publication_year=book.publication_year,
            description=book.description,
            total_copies=total_copies,
            available_copies=available_copies,
        )
