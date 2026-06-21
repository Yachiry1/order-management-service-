from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session = sessionmaker(bind=engine)
    Base.metadata.create_all(engine)

    def override_get_db() -> Generator[Session, None, None]:
        db = testing_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)


def test_create_order_uses_current_product_price_and_deletes_with_client(client: TestClient) -> None:
    created_client = client.post(
        "/clients", json={"name": "Olena", "email": "olena@example.com"}
    )
    created_product = client.post(
        "/products", json={"name": "Keyboard", "price": "1200.50"}
    )

    response = client.post(
        "/orders",
        json={
            "client_id": created_client.json()["id"],
            "items": [{"product_id": created_product.json()["id"], "quantity": 2}],
        },
    )

    assert response.status_code == 201
    order = response.json()
    assert order["total_amount"] == "2401.00"
    assert order["status"] == "new"
    assert order["items"] == [
        {
            "id": 1,
            "product_id": created_product.json()["id"],
            "quantity": 2,
            "price_at_order": "1200.50",
        }
    ]

    assert client.delete(f"/clients/{created_client.json()['id']}").status_code == 204
    assert client.get(f"/orders/{order['id']}").status_code == 404
    assert client.get(f"/products/{created_product.json()['id']}").status_code == 200


def test_order_status_can_change_only_from_new(client: TestClient) -> None:
    client_id = client.post("/clients", json={"name": "Oleh", "email": "oleh@example.com"}).json()["id"]
    product_id = client.post("/products", json={"name": "Mouse", "price": "500.00"}).json()["id"]
    order_id = client.post(
        "/orders", json={"client_id": client_id, "items": [{"product_id": product_id, "quantity": 1}]}
    ).json()["id"]

    assert client.patch(f"/orders/{order_id}/status", json={"status": "paid"}).json()["status"] == "paid"
    assert client.patch(f"/orders/{order_id}/status", json={"status": "cancelled"}).status_code == 409
    assert client.patch(f"/orders/{order_id}/status", json={"status": "unknown"}).status_code == 422


def test_api_validates_references_and_duplicate_client_email(client: TestClient) -> None:
    assert client.post("/clients", json={"name": "Ihor", "email": "ihor@example.com"}).status_code == 201
    assert client.post("/clients", json={"name": "Other", "email": "ihor@example.com"}).status_code == 409
    assert client.post("/orders", json={"client_id": 999, "items": [{"product_id": 1, "quantity": 1}]}).status_code == 404
    assert client.post("/products", json={"name": "Bad price", "price": "0"}).status_code == 422
