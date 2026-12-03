"""End-to-end tests through FastAPI's TestClient (needs fastapi and httpx)."""

import pytest
from fastapi.testclient import TestClient

from app import catalog, database, security
from app.main import app

client = TestClient(app)
PASSWORD = "test-password-1"


def login(email, role="customer"):
    database.create_user(email, security.hash_password(PASSWORD), role)
    reply = client.post("/auth/login", json={"email": email, "password": PASSWORD})
    return {"Authorization": f"Bearer {reply.json()['access_token']}"}


@pytest.fixture
def asha():
    return login("asha@example.com")


@pytest.fixture
def ravi():
    return login("ravi@example.com")


@pytest.fixture
def admin():
    return login("meera@example.com", "admin")


@pytest.fixture
def stand():
    return catalog.create_product("Laptop stand", "Folds flat.", 129900, 3)


def test_catalogue_is_open_but_the_cart_is_not(stand):
    assert client.get("/products").json()["total"] == 1
    assert client.get("/cart").status_code in (401, 403)


def test_register_then_login():
    body = {"email": "New@Example.com", "password": PASSWORD}
    reply = client.post("/auth/register", json=body)
    assert reply.status_code == 201
    assert reply.json() == {"id": 1, "email": "new@example.com", "role": "customer"}
    assert client.post("/auth/register", json=body).status_code == 409
    assert client.post("/auth/login", json=body).status_code == 200


def test_nobody_can_register_as_an_administrator():
    body = {"email": "x@example.com", "password": PASSWORD, "role": "admin"}
    assert client.post("/auth/register", json=body).status_code == 422


def test_customer_cannot_create_products(asha):
    body = {"name": "Free money", "price_paise": 1, "stock": 1}
    assert client.post("/products", json=body, headers=asha).status_code == 403


def test_buying_from_cart_to_order(asha, stand):
    reply = client.put(f"/cart/items/{stand}", json={"quantity": 2}, headers=asha)
    assert reply.json()["total_paise"] == 259800
    reply = client.post("/orders", headers=asha)
    assert reply.status_code == 201
    assert reply.json()["status"] == "placed"
    assert client.get(f"/products/{stand}").json()["stock"] == 1
    assert client.get("/cart", headers=asha).json()["items"] == []


def test_out_of_stock_is_409_and_empty_cart_is_400(asha, stand):
    assert client.post("/orders", headers=asha).status_code == 400
    client.put(f"/cart/items/{stand}", json={"quantity": 5}, headers=asha)
    assert client.post("/orders", headers=asha).status_code == 409


def test_another_customers_order_looks_like_it_does_not_exist(asha, ravi, stand):
    client.put(f"/cart/items/{stand}", json={"quantity": 1}, headers=asha)
    order_id = client.post("/orders", headers=asha).json()["id"]
    assert client.get(f"/orders/{order_id}", headers=ravi).status_code == 404
    assert client.post(f"/orders/{order_id}/cancel", headers=ravi).status_code == 404
    assert client.get(f"/orders/{order_id}", headers=asha).status_code == 200


def test_admin_ships_and_then_the_customer_cannot_cancel(asha, admin, stand):
    client.put(f"/cart/items/{stand}", json={"quantity": 1}, headers=asha)
    order_id = client.post("/orders", headers=asha).json()["id"]
    reply = client.put(f"/admin/orders/{order_id}/status", json={"status": "shipped"}, headers=admin)
    assert reply.json()["status"] == "shipped"
    assert client.post(f"/orders/{order_id}/cancel", headers=asha).status_code == 409
