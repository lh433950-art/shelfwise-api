import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from app import models  # noqa: F401
from app.database import Base, engine


def init_db():
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully.")


if __name__ == "__main__":
    init_db()
