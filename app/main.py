import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.config import settings
from app.exceptions import AppError
from app.routes import books, copies, health
from app.schemas.common import fail

logger = logging.getLogger(__name__)

app = FastAPI(title=settings.app_name)
app.include_router(health.router)
app.include_router(books.router)
app.include_router(copies.router)


@app.exception_handler(AppError)
async def handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content=exc.to_payload())


@app.exception_handler(RequestValidationError)
async def handle_validation_error(
    _request: Request, exc: RequestValidationError
) -> JSONResponse:
    fields: dict[str, list[str]] = {}
    for err in exc.errors():
        loc = err.get("loc", ())
        parts = [str(p) for p in loc if p not in ("body", "query", "path")]
        key = ".".join(parts) if parts else "body"
        fields.setdefault(key, []).append(err.get("msg", "Invalid value"))
    return JSONResponse(
        status_code=400,
        content=fail(
            code="VALIDATION_ERROR",
            message="One or more request fields failed validation.",
            fields=fields,
        ),
    )


@app.exception_handler(IntegrityError)
async def handle_integrity_error(
    _request: Request, _exc: IntegrityError
) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content=fail(
            code="CONFLICT",
            message="Request conflicts with existing library data.",
        ),
    )


@app.exception_handler(Exception)
async def handle_unexpected_error(_request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled error", exc_info=exc)
    return JSONResponse(
        status_code=500,
        content=fail(
            code="INTERNAL_ERROR",
            message="An unexpected server error occurred.",
        ),
    )
