import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.api.v1.routes import clients as client_routes
from app.main import app
from app.services.client_service import ClientService


def test_client_details_are_saved_and_returned_by_email(tmp_path: Path) -> None:
    client_list_file = tmp_path / "client-list.json"
    client_routes.client_service = ClientService(client_list_file)
    client = TestClient(app)

    response = client.post(
        "/v1/clients/setClientDetails",
        json={
            "name": "manish",
            "surname": "joshi",
            "email_id": "manish.joshi@gmail.com",
            "password": "StrongPass123",
        },
    )
    lookup = client.post(
        "/v1/clients/getClientDetails",
        json={"email_id": "manish.joshi@gmail.com"},
    )

    assert response.status_code == 200
    assert response.json()["client"] == {
        "name": "manish",
        "surname": "joshi",
        "email_id": "manish.joshi@gmail.com",
    }
    assert lookup.status_code == 200
    assert lookup.json() == response.json()
    assert client_list_file.exists()

    stored = json.loads(client_list_file.read_text(encoding="utf-8"))
    assert stored[0]["password_hash"] != "StrongPass123"
    assert "password" not in stored[0]


def test_get_client_details_returns_404_for_unknown_email() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/clients/getClientDetails",
        json={"email_id": "missing@example.com"},
    )

    assert response.status_code == 404


def test_verify_client_login_accepts_correct_password(tmp_path: Path) -> None:
    client_routes.client_service = ClientService(tmp_path / "client-list.json")
    client = TestClient(app)

    client.post(
        "/v1/clients/setClientDetails",
        json={
            "name": "manish",
            "surname": "joshi",
            "email_id": "manish.joshi@gmail.com",
            "password": "StrongPass123",
        },
    )
    response = client.post(
        "/v1/clients/verifyClientLogin",
        json={"email_id": "manish.joshi@gmail.com", "password": "StrongPass123"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "authenticated": True,
        "client": {
            "name": "manish",
            "surname": "joshi",
            "email_id": "manish.joshi@gmail.com",
        },
    }


def test_verify_client_login_rejects_wrong_password(tmp_path: Path) -> None:
    client_routes.client_service = ClientService(tmp_path / "client-list.json")
    client = TestClient(app)

    client.post(
        "/v1/clients/setClientDetails",
        json={
            "name": "manish",
            "surname": "joshi",
            "email_id": "manish.joshi@gmail.com",
            "password": "StrongPass123",
        },
    )
    response = client.post(
        "/v1/clients/verifyClientLogin",
        json={"email_id": "manish.joshi@gmail.com", "password": "wrong-password"},
    )

    assert response.status_code == 401
