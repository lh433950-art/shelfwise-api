from uuid import uuid4

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import AppError
from app.models.book import Book
from app.models.copy import Copy, CopyStatus
from app.models.loan import Loan
from app.schemas.copy import CopyCreate, CopyResponse, CopyUpdate


def _build_barcode() -> str:
    return f"BAR-{uuid4().hex[:10].upper()}"


def _get_book_or_404(db: Session, book_id: int) -> Book:
    book = db.query(Book).filter(Book.id == book_id).first()
    if book is None:
        raise AppError(
            status_code=404,
            code="BOOK_NOT_FOUND",
            message=f"Book with id {book_id} was not found.",
        )
    return book


def _get_copy_or_404(db: Session, copy_id: int) -> Copy:
    copy = db.query(Copy).filter(Copy.id == copy_id).first()
    if copy is None:
        raise AppError(
            status_code=404,
            code="COPY_NOT_FOUND",
            message=f"Copy with id {copy_id} was not found.",
        )
    return copy


def list_copies_for_book(db: Session, book_id: int) -> list[CopyResponse]:
    _get_book_or_404(db, book_id)
    copies = (
        db.query(Copy).filter(Copy.book_id == book_id).order_by(Copy.id.asc()).all()
    )
    return [CopyResponse.model_validate(c) for c in copies]


def add_copy_to_book(db: Session, book_id: int, payload: CopyCreate) -> CopyResponse:
    _get_book_or_404(db, book_id)
    barcode_value = payload.barcode or _build_barcode()

    existing = db.query(Copy).filter(Copy.barcode == barcode_value).first()
    if existing is not None:
        raise AppError(
            status_code=409,
            code="DUPLICATE_BARCODE",
            message=f"A copy with barcode '{barcode_value}' already exists.",
            fields={"barcode": ["Duplicate barcode is not allowed."]},
        )

    copy = Copy(
        book_id=book_id,
        barcode=barcode_value,
        condition=payload.condition,
        status=payload.status,
    )
    db.add(copy)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise AppError(
            status_code=409,
            code="DUPLICATE_BARCODE",
            message="A copy with this barcode already exists.",
            fields={"barcode": ["Duplicate barcode is not allowed."]},
        ) from exc
    db.refresh(copy)
    return CopyResponse.model_validate(copy)


def update_copy(db: Session, copy_id: int, payload: CopyUpdate) -> CopyResponse:
    copy = _get_copy_or_404(db, copy_id)
    updates = payload.model_dump(exclude_unset=True)

    for field, value in updates.items():
        if value is not None:
            setattr(copy, field, value)

    db.commit()
    db.refresh(copy)
    return CopyResponse.model_validate(copy)


def delete_copy(db: Session, copy_id: int) -> dict[str, int]:
    copy = _get_copy_or_404(db, copy_id)

    active_loans = (
        db.query(func.count(Loan.id))
        .filter(Loan.copy_id == copy.id, Loan.returned_date.is_(None))
        .scalar()
        or 0
    )
    if active_loans > 0 or copy.status == CopyStatus.ON_LOAN:
        raise AppError(
            status_code=409,
            code="COPY_ON_LOAN",
            message="Cannot remove a copy that is currently on loan.",
            fields={"copy_id": ["Active loan exists or copy status is on-loan."]},
        )

    db.delete(copy)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise AppError(
            status_code=409,
            code="COPY_HAS_LOAN_HISTORY",
            message="Cannot remove a copy referenced by existing loan records.",
        ) from exc
    return {"deleted_id": copy_id}
