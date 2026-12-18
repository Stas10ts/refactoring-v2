import pytest

import app
import vercel_app
from delivery.accounts import Accounts


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "FILE", str(tmp_path / "orders.json"))
    monkeypatch.setattr(vercel_app, "accounts", Accounts(str(tmp_path / "users.db")))
    return vercel_app.app.test_client()


def register(client, email="alex@example.com", password="password123"):
    return client.post(
        "/api/auth/register", json={"email": email, "password": password}
    )


ORDER = dict(
    address="Абая 10",
    vehicle="Bike",
    day="2027-01-01",
    start=8,
    hours=1,
    weight=1,
    km=5,
)


def test_register_and_me(client):
    assert register(client).status_code == 200
    assert client.get("/api/me").get_json() == {"email": "alex@example.com"}


@pytest.mark.parametrize(
    "email,password", [("no-at", "password123"), ("a@b.c", "short")]
)
def test_register_rejects_bad_credentials(client, email, password):
    assert register(client, email, password).status_code == 400


def test_duplicate_email_is_rejected(client):
    register(client)
    assert register(client).status_code == 400


def test_login_and_logout(client):
    register(client)
    client.post("/api/logout")
    assert client.get("/api/me").get_json() == {"email": None}
    wrong = client.post(
        "/api/auth/login", json={"email": "alex@example.com", "password": "bad"}
    )
    assert wrong.status_code == 400
    ok = client.post(
        "/api/auth/login",
        json={"email": "ALEX@example.com ", "password": "password123"},
    )
    assert ok.status_code == 200


def test_orders_require_login(client):
    assert client.post("/api/orders", json=ORDER).status_code == 401
    assert client.get("/api/orders").get_json() == []


def test_order_belongs_to_account(client):
    register(client)
    created = client.post("/api/orders", json=ORDER)
    assert created.status_code == 201
    assert created.get_json()["name"] == "alex@example.com"
    assert len(client.get("/api/orders").get_json()) == 1


def test_invalid_order_returns_400(client):
    register(client)
    assert client.post("/api/orders", json=ORDER | {"km": 0}).status_code == 400


def test_cannot_cancel_foreign_order(client, tmp_path, monkeypatch):
    register(client)
    order_id = client.post("/api/orders", json=ORDER).get_json()["id"]
    other = vercel_app.app.test_client()
    register(other, "bob@example.com")
    assert other.post("/api/cancel", json={"id": order_id}).status_code == 404
    assert client.post("/api/cancel", json={"id": order_id}).status_code == 200
