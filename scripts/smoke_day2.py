from fastapi.testclient import TestClient

from app.main import app


def main() -> None:
    client = TestClient(app)

    res = client.post(
        "/api/books",
        json={
            "title": "Sample Systems Guide",
            "author": "Ada Sample",
            "genre": "Computer Science",
            "publication_year": 2024,
            "isbn": "9781111111111",
        },
    )
    assert res.status_code == 201, res.text
    book_id = res.json()["data"]["id"]

    bad = client.post(
        "/api/books",
        json={"title": "A", "author": "X", "genre": "Y", "publication_year": 2099},
    )
    assert bad.status_code == 400
    assert bad.json()["error"]["code"] == "VALIDATION_ERROR"

    dup = client.post(
        "/api/books",
        json={
            "title": "Dup Book",
            "author": "Ada Sample",
            "genre": "CS",
            "publication_year": 2023,
            "isbn": "9781111111111",
        },
    )
    assert dup.status_code == 409
    assert dup.json()["error"]["code"] == "DUPLICATE_ISBN"

    copy_res = client.post(
        f"/api/books/{book_id}/copies",
        json={"barcode": "SW-SMOKE-001", "condition": "good", "status": "available"},
    )
    assert copy_res.status_code == 201, copy_res.text
    copy_id = copy_res.json()["data"]["id"]

    detail = client.get(f"/api/books/{book_id}")
    assert detail.json()["data"]["total_copies"] == 1
    assert detail.json()["data"]["available_copies"] == 1

    assert client.delete(f"/api/books/{book_id}").status_code == 409

    client.patch(f"/api/copies/{copy_id}", json={"status": "on-loan"})
    assert client.delete(f"/api/copies/{copy_id}").status_code == 409

    assert client.get("/api/books/999999").status_code == 404

    client.patch(f"/api/copies/{copy_id}", json={"status": "available"})
    assert client.delete(f"/api/copies/{copy_id}").status_code == 200
    assert client.delete(f"/api/books/{book_id}").status_code == 200

    print("ALL DAY 2 SMOKE CHECKS PASSED")


if __name__ == "__main__":
    main()
