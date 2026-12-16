import pytest
from fastapi.testclient import TestClient

from app.main import app
from app import database


@pytest.fixture
def client(tmp_path, monkeypatch):

    test_db = tmp_path / "test.db"

    monkeypatch.setattr(
        database,
        "DB_PATH",
        str(test_db)
    )

    with TestClient(app) as test_client:
        yield test_client


def test_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Inventory Dashboard" in response.text


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "UP"


def test_create_item(client):

    response = client.post(
        "/items",
        json={
            "name": "Jenkins",
            "description": "CI/CD demo"
        }
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Jenkins"


def test_get_items(client):

    client.post(
        "/items",
        json={"name": "Docker"}
    )

    response = client.get("/items")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_item(client):

    created = client.post(
        "/items",
        json={"name": "Kubernetes"}
    ).json()

    response = client.get(
        f"/items/{created['id']}"
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Kubernetes"


def test_delete_item(client):

    created = client.post(
        "/items",
        json={"name": "Python"}
    ).json()

    response = client.delete(
        f"/items/{created['id']}"
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Item deleted"

    assert len(client.get("/items").json()) == 0


def test_item_not_found(client):

    response = client.get("/items/999")

    assert response.status_code == 404


def test_update_item(client):
    created = client.post(
        "/items",
        json={"name": "Ubuntu", "description": "Linux"}
    ).json()

    response = client.put(
        f"/items/{created['id']}",
        json={"name": "Ubuntu 24.04", "description": "LTS"}
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Ubuntu 24.04"

    fetched = client.get(f"/items/{created['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["description"] == "LTS"


def test_update_item_not_found(client):
    response = client.put(
        "/items/999",
        json={"name": "Missing", "description": "Not present"}
    )

    assert response.status_code == 404


def test_delete_item_not_found(client):
    response = client.delete("/items/999")
    assert response.status_code == 404
