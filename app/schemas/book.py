from pydantic import BaseModel, ConfigDict


class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    isbn: str
    genre: str
    publication_year: int
    description: str | None = None
    model_config = ConfigDict(from_attributes=True)
