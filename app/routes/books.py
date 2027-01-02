from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.controllers.book_controller import (
    create_book_controller,
    delete_book_controller,
    get_book_controller,
    list_books_controller,
    update_book_controller,
)
from app.database import get_db
from app.schemas.book import BookCreate, BookResponse, BookUpdate
from app.schemas.common import ApiResponse, ErrorResponse, ok

router = APIRouter(prefix="/api/books", tags=["Books"])


@router.get(
    "",
    response_model=ApiResponse[list[BookResponse]],
    responses={400: {"model": ErrorResponse}},
)
def list_books(db: Session = Depends(get_db)) -> dict:
    books = list_books_controller(db)
    return ok(
        [b.model_dump() for b in books],
        meta={"count": len(books)},
    )


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=ApiResponse[BookResponse],
    responses={400: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
)
def create_book(payload: BookCreate, db: Session = Depends(get_db)) -> dict:
    book = create_book_controller(db, payload)
    return ok(book.model_dump())


@router.get(
    "/{book_id}",
    response_model=ApiResponse[BookResponse],
    responses={404: {"model": ErrorResponse}},
)
def get_book(book_id: int, db: Session = Depends(get_db)) -> dict:
    book = get_book_controller(db, book_id)
    return ok(book.model_dump())


@router.patch(
    "/{book_id}",
    response_model=ApiResponse[BookResponse],
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
    },
)
def update_book(
    book_id: int, payload: BookUpdate, db: Session = Depends(get_db)
) -> dict:
    book = update_book_controller(db, book_id, payload)
    return ok(book.model_dump())


@router.delete(
    "/{book_id}",
    response_model=ApiResponse[dict[str, int]],
    responses={404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
)
def delete_book(book_id: int, db: Session = Depends(get_db)) -> dict:
    result = delete_book_controller(db, book_id)
    return ok(result)
