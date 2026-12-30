# ShelfWise API - Architecture Overview
ShelfWise is a backend API for a fictional library management system where members browse books, borrow copies, and reserve titles, while librarians manage the catalogue, copies, loans, and reservations.

## Tech Stack & Rationale
- **FastAPI:** Fast Python API framework with automatic OpenAPI docs and Pydantic validation.
- **SQLAlchemy 2.0:** Relational ORM with foreign keys, constraints, indexes, and portability between SQLite and MySQL.
- **SQLite:** Zero-setup local DB for evaluation; switchable via `DATABASE_URL`.
- **Ruff:** Linter and formatter for clean, consistent Python code.

## Request Flow
Route -> Controller -> Service -> Model/Database.

## Folder Growth
Add new domain modules under `routes/`, `controllers/`, `services/`, and `schemas/`, plus auth/RBAC in `middleware/`.
