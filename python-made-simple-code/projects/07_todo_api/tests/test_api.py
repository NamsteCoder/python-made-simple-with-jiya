from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def create(title="Buy milk", **extra):
    return client.post("/tasks", json={"title": title, **extra})


def test_create_returns_201_and_the_new_task():
    response = create("  Buy   milk ", priority=1, due_date="2026-12-10")
    assert response.status_code == 201
    task = response.json()
    assert task["id"] == 1
    assert task["title"] == "Buy milk"
    assert task["priority"] == 1
    assert task["due_date"] == "2026-12-10"
    assert task["done"] is False


def test_read_one_and_missing():
    create()
    assert client.get("/tasks/1").json()["title"] == "Buy milk"
    response = client.get("/tasks/99")
    assert response.status_code == 404
    assert response.json() == {"detail": "Task 99 not found"}


def test_list_is_paged_and_reports_the_total():
    for number in range(5):
        create(f"Task {number}")
    page = client.get("/tasks", params={"limit": 2, "offset": 2}).json()
    assert [task["title"] for task in page["items"]] == ["Task 2", "Task 3"]
    assert (page["total"], page["limit"], page["offset"]) == (5, 2, 2)


def test_filter_by_done():
    create("One")
    create("Two")
    client.patch("/tasks/2", json={"done": True})
    page = client.get("/tasks", params={"done": "false"}).json()
    assert [task["title"] for task in page["items"]] == ["One"]


def test_patch_changes_only_what_was_sent():
    create("Buy milk", notes="2 litres")
    response = client.patch("/tasks/1", json={"done": True})
    assert response.status_code == 200
    task = response.json()
    assert (task["done"], task["notes"], task["title"]) == (True, "2 litres", "Buy milk")


def test_delete_then_delete_again():
    create()
    assert client.delete("/tasks/1").status_code == 204
    assert client.delete("/tasks/1").status_code == 404


def test_stats_route_is_not_mistaken_for_a_task_id():
    create()
    response = client.get("/tasks/stats")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_bad_requests_get_422():
    assert create("   ").status_code == 422
    assert create("x", priority=9).status_code == 422
    assert create("x", is_admin=True).status_code == 422
    assert client.post("/tasks", json={}).status_code == 422
    assert client.get("/tasks/abc").status_code == 422
    assert client.get("/tasks", params={"limit": 1000}).status_code == 422
    assert client.get("/tasks", params={"sort": "random"}).status_code == 422
