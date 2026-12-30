from sqlalchemy.orm import Session

from app.schemas.book import BookResponse
from app.services import book_service


def list_books(db: Session) -> list[BookResponse]:
    books = book_service.get_all_books(db)
    return [BookResponse.model_validate(book) for book in books]
