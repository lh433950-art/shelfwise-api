from sqlalchemy.orm import Session

from app.schemas.book import BookCreate, BookResponse, BookUpdate
from app.services import book_service


def list_books_controller(db: Session) -> list[BookResponse]:
    return book_service.list_books(db)


def get_book_controller(db: Session, book_id: int) -> BookResponse:
    return book_service.get_book(db, book_id)


def create_book_controller(db: Session, payload: BookCreate) -> BookResponse:
    return book_service.create_book(db, payload)


def update_book_controller(
    db: Session, book_id: int, payload: BookUpdate
) -> BookResponse:
    return book_service.update_book(db, book_id, payload)


def delete_book_controller(db: Session, book_id: int) -> dict[str, int]:
    return book_service.delete_book(db, book_id)
