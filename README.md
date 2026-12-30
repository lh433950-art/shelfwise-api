# ShelfWise API
Setup: `python -m venv venv`, activate it, `pip install -r requirements.txt`, `cp .env.example .env`.
DB & Seed: `python scripts/init_db.py` && `python scripts/seed.py`.
Run: `uvicorn app.main:app --reload`.
Endpoints: `GET /health`, `GET /api/books`.
