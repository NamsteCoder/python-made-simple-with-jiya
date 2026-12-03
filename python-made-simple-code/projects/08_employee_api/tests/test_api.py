"""End-to-end tests through FastAPI's TestClient (needs fastapi and httpx)."""

import pytest
from fastapi.testclient import TestClient

from app import database, security
from app.main import app

client = TestClient(app)


def add_user(username, role):
    database.create_user(username, security.hash_password("test-password-1"), role)
    reply = client.post("/auth/login", json={"username": username, "password": "test-password-1"})
    return {"Authorization": f"Bearer {reply.json()['access_token']}"}


@pytest.fixture
def admin():
    return add_user("meera", "admin")


@pytest.fixture
def hr():
    return add_user("asha", "hr")


@pytest.fixture
def viewer():
    return add_user("ravi", "viewer")


@pytest.fixture
def john(admin, hr):
    client.post("/departments", json={"name": "Technology"}, headers=admin)
    reply = client.post("/employees", headers=hr, json={
        "name": "John Mathew", "email": "john@example.com", "job_title": "Developer",
        "salary": 90000, "department_id": 1, "joined_on": "2024-06-01",
    })
    return reply.json()


def test_no_token_is_refused():
    assert client.get("/employees").status_code in (401, 403)


def test_wrong_password_is_401(admin):
    reply = client.post("/auth/login", json={"username": "meera", "password": "wrong-password"})
    assert reply.status_code == 401


def test_employee_reply_never_contains_salary(john, viewer):
    assert "salary" not in john
    page = client.get("/employees", headers=viewer).json()
    assert page["total"] == 1
    assert "salary" not in page["items"][0]


def test_viewer_cannot_read_or_change_salary(john, viewer):
    assert client.get("/employees/1/salary", headers=viewer).status_code == 403
    reply = client.put("/employees/1/salary", json={"new_salary": 1}, headers=viewer)
    assert reply.status_code == 403


def test_hr_changes_salary_and_history_is_kept(john, hr):
    reply = client.put("/employees/1/salary", json={"new_salary": 99000}, headers=hr)
    assert reply.status_code == 200
    body = reply.json()
    assert body["salary"] == 99000
    assert body["history"][0]["changed_by"] == "asha"


def test_hr_cannot_delete_but_admin_can(john, hr, admin):
    assert client.delete("/employees/1", headers=hr).status_code == 403
    assert client.delete("/employees/1", headers=admin).status_code == 204
    assert client.get("/employees", headers=hr).json()["total"] == 0


def test_duplicate_email_is_409(john, hr):
    reply = client.post("/employees", headers=hr, json={
        "name": "Other John", "email": "JOHN@example.com", "job_title": "Tester",
        "salary": 50000, "department_id": 1, "joined_on": "2025-01-01",
    })
    assert reply.status_code == 409


def test_salary_cannot_be_patched(john, hr):
    reply = client.patch("/employees/1", json={"salary": 1}, headers=hr)
    assert reply.status_code == 422
