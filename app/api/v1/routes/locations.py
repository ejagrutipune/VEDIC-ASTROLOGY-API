from fastapi import APIRouter

from app.models.location import (
    CityListResponse,
    CityPreferenceRequest,
    CityPreferenceResponse,
    CountryListResponse,
    LatitudeLongitudeResponse,
    StateListResponse,
)
from app.services.location_service import LocationService

router = APIRouter()
location_service = LocationService()


@router.get("/getCountry", response_model=CountryListResponse)
def get_country() -> CountryListResponse:
    return CountryListResponse(countries=location_service.countries())


@router.get("/getState", response_model=StateListResponse)
def get_state(country: str) -> StateListResponse:
    return StateListResponse(
        country=country,
        states=location_service.states(country),
    )


@router.get("/getCity", response_model=CityListResponse)
def get_city(country: str, state: str) -> CityListResponse:
    return CityListResponse(
        country=country,
        state=state,
        cities=location_service.cities(country, state),
    )


@router.get("/getLattitudeLongitude", response_model=LatitudeLongitudeResponse)
def get_lattitude_longitude(
    country: str,
    state: str,
    city: str,
) -> LatitudeLongitudeResponse:
    return location_service.latitude_longitude(country, state, city)


@router.post("/setCityPreference", response_model=CityPreferenceResponse)
def set_city_preference(request: CityPreferenceRequest) -> CityPreferenceResponse:
    return CityPreferenceResponse(
        preferences=location_service.set_city_preference(request),
    )


@router.get("/getCityPreference", response_model=CityPreferenceResponse)
def get_city_preference() -> CityPreferenceResponse:
    return CityPreferenceResponse(preferences=location_service.get_city_preferences())
