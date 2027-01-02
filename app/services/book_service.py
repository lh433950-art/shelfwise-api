from uuid import uuid4

from sqlalchemy import case, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import AppError
from app.models.book import Book
from app.models.copy import Copy, CopyStatus
from app.models.loan import Loan
from app.schemas.book import BookCreate, BookResponse, BookUpdate


def _build_isbn_placeholder() -> str:
    return f"GEN{uuid4().hex[:14].upper()}"


def _get_book_or_404(db: Session, book_id: int) -> Book:
    book = db.query(Book).filter(Book.id == book_id).first()
    if book is None:
        raise AppError(
            status_code=404,
            code="BOOK_NOT_FOUND",
            message=f"Book with id {book_id} was not found.",
        )
    return book


def _counts_by_book_ids(db: Session, book_ids: list[int]) -> dict[int, tuple[int, int]]:
    if not book_ids:
        return {}
    rows = (
        db.query(
            Copy.book_id,
            func.count(Copy.id).label("total_copies"),
            func.sum(case((Copy.status == CopyStatus.AVAILABLE, 1), else_=0)).label(
                "available_copies"
            ),
        )
        .filter(Copy.book_id.in_(book_ids))
        .group_by(Copy.book_id)
        .all()
    )
    counts: dict[int, tuple[int, int]] = {}
    for book_id, total_copies, available_copies in rows:
        counts[int(book_id)] = (int(total_copies or 0), int(available_copies or 0))
    return counts


def list_books(db: Session) -> list[BookResponse]:
    books = db.query(Book).order_by(Book.id.asc()).all()
    book_ids = [b.id for b in books]
    counts = _counts_by_book_ids(db, book_ids)
    return [
        BookResponse.from_book_with_counts(book, *counts.get(book.id, (0, 0)))
        for book in books
    ]


def get_book(db: Session, book_id: int) -> BookResponse:
    book = _get_book_or_404(db, book_id)
    counts = _counts_by_book_ids(db, [book.id])
    total_copies, available_copies = counts.get(book.id, (0, 0))
    return BookResponse.from_book_with_counts(book, total_copies, available_copies)


def create_book(db: Session, payload: BookCreate) -> BookResponse:
    isbn_value = payload.isbn or _build_isbn_placeholder()
    existing = db.query(Book).filter(Book.isbn == isbn_value).first()
    if existing is not None:
        raise AppError(
            status_code=409,
            code="DUPLICATE_ISBN",
            message=f"A book with ISBN '{isbn_value}' already exists.",
            fields={"isbn": ["Duplicate ISBN is not allowed."]},
        )

    book = Book(
        title=payload.title,
        author=payload.author,
        genre=payload.genre,
        publication_year=payload.publication_year,
        isbn=isbn_value,
        description=payload.description,
    )
    db.add(book)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise AppError(
            status_code=409,
            code="DUPLICATE_ISBN",
            message="A book with this ISBN already exists.",
            fields={"isbn": ["Duplicate ISBN is not allowed."]},
        ) from exc
    db.refresh(book)
    return BookResponse.from_book_with_counts(book, 0, 0)


def update_book(db: Session, book_id: int, payload: BookUpdate) -> BookResponse:
    book = _get_book_or_404(db, book_id)
    updates = payload.model_dump(exclude_unset=True)

    if "isbn" in updates and updates["isbn"] is not None:
        conflict = (
            db.query(Book)
            .filter(Book.isbn == updates["isbn"], Book.id != book.id)
            .first()
        )
        if conflict is not None:
            raise AppError(
                status_code=409,
                code="DUPLICATE_ISBN",
                message=f"A book with ISBN '{updates['isbn']}' already exists.",
                fields={"isbn": ["Duplicate ISBN is not allowed."]},
            )

    for field, value in updates.items():
        if field == "isbn" and value is None:
            continue
        setattr(book, field, value)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise AppError(
            status_code=409,
            code="DUPLICATE_ISBN",
            message="A book with this ISBN already exists.",
            fields={"isbn": ["Duplicate ISBN is not allowed."]},
        ) from exc
    db.refresh(book)
    counts = _counts_by_book_ids(db, [book.id])
    total_copies, available_copies = counts.get(book.id, (0, 0))
    return BookResponse.from_book_with_counts(book, total_copies, available_copies)


def delete_book(db: Session, book_id: int) -> dict[str, int]:
    book = _get_book_or_404(db, book_id)

    copy_count = (
        db.query(func.count(Copy.id)).filter(Copy.book_id == book.id).scalar() or 0
    )
    if copy_count > 0:
        raise AppError(
            status_code=409,
            code="BOOK_HAS_COPIES",
            message="Cannot delete a book that still has physical copies.",
            fields={"book_id": [f"{copy_count} copy record(s) still exist."]},
        )

    active_loans = (
        db.query(func.count(Loan.id))
        .join(Copy, Loan.copy_id == Copy.id)
        .filter(Copy.book_id == book.id, Loan.returned_date.is_(None))
        .scalar()
        or 0
    )
    if active_loans > 0:
        raise AppError(
            status_code=409,
            code="BOOK_HAS_ACTIVE_LOANS",
            message="Cannot delete a book with active loans.",
            fields={"book_id": [f"{active_loans} active loan(s) still open."]},
        )

    db.delete(book)
    db.commit()
    return {"deleted_id": book_id}
