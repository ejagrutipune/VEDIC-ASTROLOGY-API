from pathlib import Path

from fastapi.testclient import TestClient

from app.api.v1.routes import kundalis as kundali_routes
from app.main import app
from app.services.kundali_service import KundaliService

MANISH_KUNDALI = {
    "email_id": "manish.joshi@gmail.com",
    "name": "manish subhash joshi",
    "gender": "Male",
    "birth_date": "1979-06-12",
    "birth_time": "14:50:14",
    "birth_place": "Nagpur",
    "timezone": "Asia/Kolkata",
    "latitude": 21.14631,
    "longitude": 79.08491,
}


def test_save_kundali_creates_expected_file_and_get_all_returns_prefix_matches(
    tmp_path: Path,
) -> None:
    kundalis_dir = tmp_path / "kundalis"
    kundali_routes.kundali_service = KundaliService(kundalis_dir)
    client = TestClient(app)

    response = client.post(
        "/v1/kundalis/saveKundali",
        json=MANISH_KUNDALI,
    )
    all_kundalis = client.post(
        "/v1/kundalis/getAllKundalis",
        json={"email_id": "manish.joshi@gmail.com"},
    )

    assert response.status_code == 200
    assert response.json()["kundali"]["file_name"] == "manish-joshi_manish-subhash-joshi.json"
    assert (kundalis_dir / "manish-joshi_manish-subhash-joshi.json").exists()
    assert all_kundalis.status_code == 200
    assert len(all_kundalis.json()["kundalis"]) == 1
    assert all_kundalis.json()["kundalis"][0]["name"] == "manish subhash joshi"


def test_get_all_kundalis_returns_empty_list_when_no_files_match(tmp_path: Path) -> None:
    kundali_routes.kundali_service = KundaliService(tmp_path / "kundalis")
    client = TestClient(app)

    response = client.post(
        "/v1/kundalis/getAllKundalis",
        json={"email_id": "nobody@example.com"},
    )

    assert response.status_code == 200
    assert response.json()["kundalis"] == []


def test_search_kundalis_matches_native_name_not_logged_in_user_prefix(
    tmp_path: Path,
) -> None:
    kundalis_dir = tmp_path / "kundalis"
    kundali_routes.kundali_service = KundaliService(kundalis_dir)
    client = TestClient(app)

    for name in ["manish subhash joshi", "rahul joshi"]:
        client.post(
            "/v1/kundalis/saveKundali",
            json={**MANISH_KUNDALI, "name": name},
        )

    name_match = client.post(
        "/v1/kundalis/search",
        json={"email_id": "manish.joshi@gmail.com", "query": "sub"},
    )
    prefix_match = client.post(
        "/v1/kundalis/search",
        json={"email_id": "manish.joshi@gmail.com", "query": "manish-joshi"},
    )
    short_query = client.post(
        "/v1/kundalis/search",
        json={"email_id": "manish.joshi@gmail.com", "query": "ma"},
    )

    assert name_match.status_code == 200
    assert [kundali["name"] for kundali in name_match.json()["kundalis"]] == [
        "manish subhash joshi"
    ]
    assert prefix_match.status_code == 200
    assert prefix_match.json()["kundalis"] == []
    assert short_query.status_code == 422


def test_update_and_delete_kundali_renames_and_removes_file(tmp_path: Path) -> None:
    kundalis_dir = tmp_path / "kundalis"
    kundali_routes.kundali_service = KundaliService(kundalis_dir)
    client = TestClient(app)

    client.post(
        "/v1/kundalis/saveKundali",
        json=MANISH_KUNDALI,
    )
    updated = client.post(
        "/v1/kundalis/updateKundali",
        json={
            **MANISH_KUNDALI,
            "existing_name": "manish subhash joshi",
            "name": "rahul joshi",
        },
    )
    assert updated.status_code == 200
    assert updated.json()["kundali"]["file_name"] == "manish-joshi_rahul-joshi.json"
    assert not (kundalis_dir / "manish-joshi_manish-subhash-joshi.json").exists()
    assert (kundalis_dir / "manish-joshi_rahul-joshi.json").exists()

    deleted = client.post(
        "/v1/kundalis/deleteKundali",
        json={"email_id": "manish.joshi@gmail.com", "name": "rahul joshi"},
    )

    assert deleted.status_code == 200
    assert deleted.json() == {"deleted": True, "file_name": "manish-joshi_rahul-joshi.json"}
    assert not (kundalis_dir / "manish-joshi_rahul-joshi.json").exists()


def test_delete_kundali_returns_404_when_missing(tmp_path: Path) -> None:
    kundali_routes.kundali_service = KundaliService(tmp_path / "kundalis")
    client = TestClient(app)

    response = client.post(
        "/v1/kundalis/deleteKundali",
        json={"email_id": "missing@example.com", "name": "Missing"},
    )

    assert response.status_code == 404
