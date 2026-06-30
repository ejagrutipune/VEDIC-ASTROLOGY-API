from pathlib import Path

from fastapi.testclient import TestClient

from app.api.v1.routes import locations as location_routes
from app.main import app
from app.services.location_service import LocationService


def test_location_lookup_flow_returns_country_state_city_and_coordinates() -> None:
    client = TestClient(app)

    countries = client.get("/v1/locations/getCountry")
    states = client.get("/v1/locations/getState", params={"country": "India"})
    cities = client.get(
        "/v1/locations/getCity",
        params={"country": "India", "state": "Maharashtra"},
    )
    coordinates = client.get(
        "/v1/locations/getLattitudeLongitude",
        params={"country": "India", "state": "Maharashtra", "city": "Mumbai"},
    )

    assert countries.status_code == 200
    assert "India" in countries.json()["countries"]
    assert len(countries.json()["countries"]) > 200
    assert states.status_code == 200
    assert "Maharashtra" in states.json()["states"]
    assert cities.status_code == 200
    assert "Mumbai" in cities.json()["cities"]
    assert coordinates.status_code == 200
    assert round(coordinates.json()["latitude"], 2) == 19.07
    assert round(coordinates.json()["longitude"], 2) == 72.88


def test_nagpur_lookup_returns_nagpur_coordinates_not_nagapur() -> None:
    client = TestClient(app)

    response = client.get(
        "/v1/locations/getLattitudeLongitude",
        params={"country": "India", "state": "Maharashtra", "city": "Nagpur"},
    )

    assert response.status_code == 200
    assert response.json()["city"] == "Nagpur"
    assert round(response.json()["latitude"], 2) == 21.15
    assert round(response.json()["longitude"], 2) == 79.08


def test_location_lookup_returns_404_for_unknown_city() -> None:
    client = TestClient(app)

    response = client.get(
        "/v1/locations/getLattitudeLongitude",
        params={"country": "India", "state": "Maharashtra", "city": "Atlantis"},
    )

    assert response.status_code == 404


def test_city_preferences_are_saved_and_returned_from_data_file(tmp_path: Path) -> None:
    preferences_file = tmp_path / "city_preferences.json"
    location_routes.location_service = LocationService(preferences_file=preferences_file)
    client = TestClient(app)

    response = client.post(
        "/v1/locations/setCityPreference",
        json={
            "country": "India",
            "state": "Maharashtra",
            "city": "Nagpur",
            "latitude": 21.14631,
            "longitude": 79.08491,
        },
    )
    saved = client.get("/v1/locations/getCityPreference")

    assert response.status_code == 200
    assert preferences_file.exists()
    assert saved.status_code == 200
    assert saved.json()["preferences"] == [
        {
            "country": "India",
            "state": "Maharashtra",
            "city": "Nagpur",
            "latitude": 21.14631,
            "longitude": 79.08491,
        }
    ]
