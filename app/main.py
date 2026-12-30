from fastapi import FastAPI

from app.config import settings
from app.routes import books, health

app = FastAPI(title=settings.app_name)
app.include_router(health.router)
app.include_router(books.router)
