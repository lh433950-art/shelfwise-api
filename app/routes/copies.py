from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.controllers.copy_controller import (
    create_copy_controller,
    delete_copy_controller,
    list_copies_controller,
    update_copy_controller,
)
from app.database import get_db
from app.schemas.common import ApiResponse, ErrorResponse, ok
from app.schemas.copy import CopyCreate, CopyResponse, CopyUpdate

router = APIRouter(prefix="/api", tags=["Copies"])


@router.get(
    "/books/{book_id}/copies",
    response_model=ApiResponse[list[CopyResponse]],
    responses={404: {"model": ErrorResponse}},
)
def list_book_copies(book_id: int, db: Session = Depends(get_db)) -> dict:
    copies = list_copies_controller(db, book_id)
    return ok([c.model_dump() for c in copies], meta={"count": len(copies)})


@router.post(
    "/books/{book_id}/copies",
    status_code=status.HTTP_201_CREATED,
    response_model=ApiResponse[CopyResponse],
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
    },
)
def add_book_copy(
    book_id: int, payload: CopyCreate, db: Session = Depends(get_db)
) -> dict:
    copy = create_copy_controller(db, book_id, payload)
    return ok(copy.model_dump())


@router.patch(
    "/copies/{copy_id}",
    response_model=ApiResponse[CopyResponse],
    responses={400: {"model": ErrorResponse}, 404: {"model": ErrorResponse}},
)
def update_copy(
    copy_id: int, payload: CopyUpdate, db: Session = Depends(get_db)
) -> dict:
    copy = update_copy_controller(db, copy_id, payload)
    return ok(copy.model_dump())


@router.delete(
    "/copies/{copy_id}",
    response_model=ApiResponse[dict[str, int]],
    responses={404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
)
def delete_copy(copy_id: int, db: Session = Depends(get_db)) -> dict:
    result = delete_copy_controller(db, copy_id)
    return ok(result)
