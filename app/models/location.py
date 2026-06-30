from pydantic import BaseModel, ConfigDict, Field

MANISH_CITY_PREFERENCE_EXAMPLE = {
    "country": "India",
    "state": "Maharashtra",
    "city": "Nagpur",
    "latitude": 21.14631,
    "longitude": 79.08491,
}


class CountryListResponse(BaseModel):
    countries: list[str]


class StateListResponse(BaseModel):
    country: str
    states: list[str]


class CityListResponse(BaseModel):
    country: str
    state: str
    cities: list[str]


class LatitudeLongitudeResponse(BaseModel):
    country: str
    state: str
    city: str
    latitude: float
    longitude: float


class CityPreferenceRequest(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": MANISH_CITY_PREFERENCE_EXAMPLE})

    country: str = Field(min_length=1, examples=["India"])
    state: str = Field(min_length=1, examples=["Maharashtra"])
    city: str = Field(min_length=1, examples=["Nagpur"])
    latitude: float = Field(ge=-90, le=90, examples=[21.14631])
    longitude: float = Field(ge=-180, le=180, examples=[79.08491])


class CityPreferenceResponse(BaseModel):
    preferences: list[LatitudeLongitudeResponse]
