from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.controllers import book_controller
from app.database import get_db
from app.schemas.book import BookResponse

router = APIRouter(prefix="/api/books", tags=["Books"])


@router.get("", response_model=list[BookResponse])
def get_books(db: Session = Depends(get_db)):
    return book_controller.list_books(db)
