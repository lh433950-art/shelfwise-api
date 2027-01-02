from sqlalchemy.orm import Session

from app.schemas.copy import CopyCreate, CopyResponse, CopyUpdate
from app.services import copy_service


def list_copies_controller(db: Session, book_id: int) -> list[CopyResponse]:
    return copy_service.list_copies_for_book(db, book_id)


def create_copy_controller(
    db: Session, book_id: int, payload: CopyCreate
) -> CopyResponse:
    return copy_service.add_copy_to_book(db, book_id, payload)


def update_copy_controller(
    db: Session, copy_id: int, payload: CopyUpdate
) -> CopyResponse:
    return copy_service.update_copy(db, copy_id, payload)


def delete_copy_controller(db: Session, copy_id: int) -> dict[str, int]:
    return copy_service.delete_copy(db, copy_id)
