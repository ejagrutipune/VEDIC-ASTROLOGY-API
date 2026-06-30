import json
from pathlib import Path
from typing import Any

from country_state_city import City, Country, State
from fastapi import HTTPException

from app.models.location import CityPreferenceRequest, LatitudeLongitudeResponse

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
LOCATIONS_FILE = DATA_DIR / "locations.json"
PREFERENCES_FILE = DATA_DIR / "city_preferences.json"


class LocationService:
    def __init__(
        self,
        locations_file: Path = LOCATIONS_FILE,
        preferences_file: Path = PREFERENCES_FILE,
    ) -> None:
        self.locations_file = locations_file
        self.preferences_file = preferences_file

    def countries(self) -> list[str]:
        return [country.name for country in Country.get_countries()]

    def states(self, country: str) -> list[str]:
        country_data = self._country(country)
        return [state.name for state in State.get_states_of_country(country_data.iso2)]

    def cities(self, country: str, state: str) -> list[str]:
        country_data, state_data = self._state(country, state)
        return [
            city.name
            for city in City.get_cities_of_state(country_data.iso2, state_data.iso_code)
        ]

    def latitude_longitude(
        self,
        country: str,
        state: str,
        city: str,
    ) -> LatitudeLongitudeResponse:
        country_data, state_data, city_data = self._city(country, state, city)
        return LatitudeLongitudeResponse(
            country=country_data.name,
            state=state_data.name,
            city=city_data.name,
            latitude=float(city_data.latitude),
            longitude=float(city_data.longitude),
        )

    def set_city_preference(
        self,
        preference: CityPreferenceRequest,
    ) -> list[LatitudeLongitudeResponse]:
        preferences = self.get_city_preferences()
        next_value = LatitudeLongitudeResponse(**preference.model_dump())
        preferences = [
            value
            for value in preferences
            if _key(value.country, value.state, value.city)
            != _key(next_value.country, next_value.state, next_value.city)
        ]
        preferences.append(next_value)
        self._write_preferences(preferences)
        return preferences

    def get_city_preferences(self) -> list[LatitudeLongitudeResponse]:
        if not self.preferences_file.exists():
            return []
        with self.preferences_file.open(encoding="utf-8") as file:
            values = json.load(file)
        return [LatitudeLongitudeResponse(**value) for value in values]

    def _locations(self) -> list[dict[str, Any]]:
        if not self.locations_file.exists():
            raise HTTPException(status_code=500, detail="Location data file is missing.")
        with self.locations_file.open(encoding="utf-8") as file:
            return json.load(file)

    def _country(self, country: str):
        country_key = country.casefold()
        for value in Country.get_countries():
            if value.name.casefold() == country_key or value.iso2.casefold() == country_key:
                return value
        raise HTTPException(status_code=404, detail=f"Country not found: {country}")

    def _state(self, country: str, state: str):
        country_data = self._country(country)
        state_key = state.casefold()
        for value in State.get_states_of_country(country_data.iso2):
            if value.name.casefold() == state_key or value.iso_code.casefold() == state_key:
                return country_data, value
        raise HTTPException(
            status_code=404,
            detail=f"State not found for {country_data.name}: {state}",
        )

    def _city(self, country: str, state: str, city: str):
        country_data, state_data = self._state(country, state)
        city_key = city.casefold()
        for value in City.get_cities_of_state(country_data.iso2, state_data.iso_code):
            if value.name.casefold() == city_key:
                return country_data, state_data, value
        raise HTTPException(
            status_code=404,
            detail=f"City not found for {country_data.name}, {state_data.name}: {city}",
        )

    def _write_preferences(self, preferences: list[LatitudeLongitudeResponse]) -> None:
        self.preferences_file.parent.mkdir(parents=True, exist_ok=True)
        values = [preference.model_dump() for preference in preferences]
        with self.preferences_file.open("w", encoding="utf-8") as file:
            json.dump(values, file, indent=2)


def _key(country: str, state: str, city: str) -> tuple[str, str, str]:
    return country.casefold(), state.casefold(), city.casefold()
