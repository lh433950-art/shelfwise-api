# ShelfWise API - Day 2 Reference

Base URL: http://127.0.0.1:8000

## Response Envelopes
- Success (200 / 201): `{"data": {}, "meta": {"count": 1}}`
- Error (400 / 404 / 409 / 500): `{"error": {"code": "...", "message": "...", "fields": {}}}`

## Books
- `POST /api/books`: Create book (`title`, `author`, `genre`, `publication_year` required; `isbn`, `description` optional). Returns `201`, `400` on invalid input, `409` on duplicate ISBN.
- `GET /api/books`: List books with computed `total_copies` and `available_copies`.
- `GET /api/books/{book_id}`: Get book or `404` (`BOOK_NOT_FOUND`).
- `PATCH /api/books/{book_id}`: Update book fields (`400`, `404`, `409`).
- `DELETE /api/books/{book_id}`: Delete book; blocked (`409`) if copies (`BOOK_HAS_COPIES`) or active loans (`BOOK_HAS_ACTIVE_LOANS`) exist.

## Copies
- `GET /api/books/{book_id}/copies`: List copies for a book (`404` if book missing).
- `POST /api/books/{book_id}/copies`: Add copy (`barcode` optional/auto-generated, `condition` default `good`, `status` default `available`). Returns `201` or `409` (`DUPLICATE_BARCODE`).
- `PATCH /api/copies/{copy_id}`: Update `condition` and/or `status` (`available`, `on-loan`, `reserved`, `lost`).
- `DELETE /api/copies/{copy_id}`: Delete copy; blocked (`409`, `COPY_ON_LOAN`) if active loan or `on-loan` status.
