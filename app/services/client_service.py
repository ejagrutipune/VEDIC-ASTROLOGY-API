import hashlib
import json
import secrets
from pathlib import Path
from typing import Any

from fastapi import HTTPException

from app.models.client import ClientDetailsRequest, ClientDetailsResponse, ClientLoginRequest

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
CLIENT_LIST_FILE = DATA_DIR / "client-list.json"


class ClientService:
    def __init__(self, client_list_file: Path = CLIENT_LIST_FILE) -> None:
        self.client_list_file = client_list_file

    def set_client_details(self, request: ClientDetailsRequest) -> ClientDetailsResponse:
        clients = self._clients()
        email_key = request.email_id.casefold()
        clients = [
            client
            for client in clients
            if client["email_id"].casefold() != email_key
        ]
        clients.append(
            {
                "name": request.name,
                "surname": request.surname,
                "email_id": request.email_id,
                **_password_hash(request.password),
            }
        )
        self._write_clients(clients)
        return ClientDetailsResponse(
            name=request.name,
            surname=request.surname,
            email_id=request.email_id,
        )

    def get_client_details(self, email_id: str) -> ClientDetailsResponse:
        email_key = email_id.casefold()
        for client in self._clients():
            if client["email_id"].casefold() == email_key:
                return ClientDetailsResponse(
                    name=client["name"],
                    surname=client["surname"],
                    email_id=client["email_id"],
                )
        raise HTTPException(status_code=404, detail=f"Client not found: {email_id}")

    def verify_client_login(self, request: ClientLoginRequest) -> ClientDetailsResponse:
        email_key = request.email_id.casefold()
        for client in self._clients():
            if client["email_id"].casefold() == email_key:
                if _verify_password(request.password, client):
                    return ClientDetailsResponse(
                        name=client["name"],
                        surname=client["surname"],
                        email_id=client["email_id"],
                    )
                break
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    def _clients(self) -> list[dict[str, Any]]:
        if not self.client_list_file.exists():
            return []
        with self.client_list_file.open(encoding="utf-8") as file:
            return json.load(file)

    def _write_clients(self, clients: list[dict[str, Any]]) -> None:
        self.client_list_file.parent.mkdir(parents=True, exist_ok=True)
        with self.client_list_file.open("w", encoding="utf-8") as file:
            json.dump(clients, file, indent=2)


def _password_hash(password: str) -> dict[str, str]:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        120_000,
    ).hex()
    return {
        "password_hash": digest,
        "password_salt": salt,
        "password_algorithm": "pbkdf2_sha256",
    }


def _verify_password(password: str, client: dict[str, Any]) -> bool:
    if client.get("password_algorithm") != "pbkdf2_sha256":
        return False
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        client["password_salt"].encode("utf-8"),
        120_000,
    ).hex()
    return secrets.compare_digest(digest, client["password_hash"])
