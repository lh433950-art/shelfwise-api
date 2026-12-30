import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import bcrypt

from app.database import SessionLocal
from app.models import Book, Copy, CopyStatus, Loan, User, UserRole


def hash_password(plain_password: str) -> str:
    password_bytes = plain_password.encode("utf-8")[:72]
    return bcrypt.hashpw(password_bytes, bcrypt.gensalt()).decode("utf-8")


def seed_database():
    db = SessionLocal()
    try:
        if db.query(User).first() or db.query(Book).first():
            print("Database already seeded. Skipping.")
            return

        demo_hash = hash_password("ShelfWiseDemo123!")
        users = [
            User(
                name="Nadia Qureshi",
                email="nadia.admin@shelfwise.example",
                password_hash=demo_hash,
                role=UserRole.ADMIN,
            ),
            User(
                name="Tariq Mahmood",
                email="tariq.lib@shelfwise.example",
                password_hash=demo_hash,
                role=UserRole.LIBRARIAN,
            ),
            User(
                name="Hina Siddiqui",
                email="hina.lib@shelfwise.example",
                password_hash=demo_hash,
                role=UserRole.LIBRARIAN,
            ),
            User(
                name="Bilal Ahmed",
                email="bilal.m@shelfwise.example",
                password_hash=demo_hash,
                role=UserRole.MEMBER,
            ),
            User(
                name="Ayesha Raza",
                email="ayesha.m@shelfwise.example",
                password_hash=demo_hash,
                role=UserRole.MEMBER,
            ),
            User(
                name="Omar Farooq",
                email="omar.m@shelfwise.example",
                password_hash=demo_hash,
                role=UserRole.MEMBER,
            ),
            User(
                name="Sana Malik",
                email="sana.m@shelfwise.example",
                password_hash=demo_hash,
                role=UserRole.MEMBER,
            ),
            User(
                name="Zainab Noor",
                email="zainab.m@shelfwise.example",
                password_hash=demo_hash,
                role=UserRole.MEMBER,
            ),
            User(
                name="Hamza Sheikh",
                email="hamza.m@shelfwise.example",
                password_hash=demo_hash,
                role=UserRole.MEMBER,
            ),
            User(
                name="Mariam Javed",
                email="mariam.m@shelfwise.example",
                password_hash=demo_hash,
                role=UserRole.MEMBER,
            ),
            User(
                name="Daniyal Khan",
                email="daniyal.m@shelfwise.example",
                password_hash=demo_hash,
                role=UserRole.MEMBER,
            ),
        ]
        db.add_all(users)
        db.flush()

        books_data = [
            (
                "The Clockmaker of Lahore",
                "Kamran Mirza",
                "978-0-000001-01-1",
                "Fiction",
                2019,
                "A generational tale centered around a forgotten watch shop.",
            ),
            (
                "Letters from Murree",
                "Sadia Bukhari",
                "978-0-000001-02-8",
                "Fiction",
                2021,
                "Unsent letters reveal a decades-old family secret.",
            ),
            (
                "Paper Boats in Monsoon",
                "Raza Kazmi",
                "978-0-000001-03-5",
                "Fiction",
                2018,
                "Childhood friendships tested across two rapidly changing cities.",
            ),
            (
                "Clean Algorithms in Practice",
                "Dr. Farah Abbasi",
                "978-0-000002-01-8",
                "Science & Tech",
                2023,
                "Practical approaches to algorithmic thinking for backend engineers.",
            ),
            (
                "Systems That Scale",
                "Imran Haider",
                "978-0-000002-02-5",
                "Science & Tech",
                2022,
                "Patterns for designing resilient relational databases and APIs.",
            ),
            (
                "Signals of Tomorrow",
                "Dr. Leila Hassan",
                "978-0-000002-03-2",
                "Science & Tech",
                2024,
                "An accessible look at modern sensor networks and applied AI.",
            ),
            (
                "Caravans of the North",
                "Arsalan Gillani",
                "978-0-000003-01-5",
                "History",
                2017,
                "Trade routes and cultural exchange through mountain passes.",
            ),
            (
                "Echoes of the Courtyard",
                "Mahreen Sultan",
                "978-0-000003-02-2",
                "History",
                2020,
                "Architectural history of classic South Asian civic libraries.",
            ),
            (
                "Ink and Empires",
                "Faisal Durrani",
                "978-0-000003-03-9",
                "History",
                2016,
                "How manuscripts shaped law, literature, and education.",
            ),
            (
                "The Missing Index Card",
                "Amna Tariq",
                "978-0-000004-01-2",
                "Mystery",
                2022,
                "A night librarian discovers a catalogued book that never existed.",
            ),
            (
                "Fog Over Margalla",
                "Saad Qaiser",
                "978-0-000004-02-9",
                "Mystery",
                2023,
                "Two researchers race to trace a vanished archive before winter.",
            ),
            (
                "Room Fourteen",
                "Zoya Kamran",
                "978-0-000004-03-6",
                "Mystery",
                2024,
                "A locked reading room mystery with an unexpected twist.",
            ),
        ]
        books = [
            Book(
                title=t,
                author=a,
                isbn=i,
                genre=g,
                publication_year=y,
                description=d,
            )
            for t, a, i, g, y, d in books_data
        ]
        db.add_all(books)
        db.flush()

        copies = []
        for idx, book in enumerate(books, start=1):
            num_copies = 3 if idx <= 4 else 2
            for c_num in range(1, num_copies + 1):
                copies.append(
                    Copy(
                        book_id=book.id,
                        barcode=f"SW-{idx:03d}-{c_num:02d}",
                        condition="good" if c_num == 1 else "fair",
                        status=CopyStatus.AVAILABLE,
                    )
                )
        db.add_all(copies)
        db.flush()

        now = datetime.now(timezone.utc)
        members = [u for u in users if u.role == UserRole.MEMBER]
        loan_pairs = [
            (copies[0], members[0]),
            (copies[3], members[1]),
            (copies[6], members[2]),
            (copies[9], members[3]),
        ]
        for copy, member in loan_pairs:
            copy.status = CopyStatus.ON_LOAN
            db.add(
                Loan(
                    copy_id=copy.id,
                    member_id=member.id,
                    borrowed_date=now - timedelta(days=5),
                    due_date=now + timedelta(days=9),
                    returned_date=None,
                )
            )

        db.commit()
        print("Seeded 11 users, 12 books, 28 copies, and 4 loans.")
    except Exception as exc:
        db.rollback()
        print(f"Error seeding database: {exc}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
