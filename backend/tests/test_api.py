import os
import tempfile
from fastapi.testclient import TestClient

temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
os.environ["DATABASE_PATH"] = temp_db.name

from app.database import init_db
from app.main import app

init_db()
client = TestClient(app)

def test_health_check():
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

def test_list_seeded_books():
    res = client.get("/api/v1/books")
    assert res.status_code == 200
    assert len(res.json()) == 20

def test_borrow_and_return_workflow():
    borrow_res = client.post(
        "/api/v1/loans",
        json={"book_id": 2, "member_id": 1, "loan_date": "2026-12-10"},
    )
    assert borrow_res.status_code == 201
    loan_id = borrow_res.json()["id"]

    duplicate_res = client.post(
        "/api/v1/loans",
        json={"book_id": 2, "member_id": 2, "loan_date": "2026-12-10"},
    )
    assert duplicate_res.status_code == 409

    return_res = client.put(f"/api/v1/loans/{loan_id}/return")
    assert return_res.status_code == 200
    assert return_res.json()["return_date"] is not None
