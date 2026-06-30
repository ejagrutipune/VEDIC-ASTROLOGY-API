from __future__ import annotations

from datetime import date as Date
from datetime import time as Time
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

MANISH_KUNDALI_EXAMPLE = {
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


class KundaliSaveRequest(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": MANISH_KUNDALI_EXAMPLE})

    email_id: EmailStr = Field(examples=["manish.joshi@gmail.com"])
    name: str = Field(min_length=1, examples=["manish subhash joshi"])
    gender: str = Field(min_length=1, examples=["Male"])
    birth_date: Date = Field(examples=["1979-06-12"])
    birth_time: Time = Field(examples=["14:50:14"])
    birth_place: str = Field(min_length=1, examples=["Nagpur"])
    timezone: str = Field(examples=["Asia/Kolkata"])
    latitude: float = Field(ge=-90, le=90, examples=[21.14631])
    longitude: float = Field(ge=-180, le=180, examples=[79.08491])

    @field_validator("timezone")
    @classmethod
    def timezone_must_exist(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except ZoneInfoNotFoundError as exc:
            raise ValueError(f"Unknown IANA timezone: {value}") from exc
        return value


class KundaliLookupRequest(BaseModel):
    email_id: EmailStr = Field(examples=["manish.joshi@gmail.com"])


class KundaliUpdateRequest(KundaliSaveRequest):
    existing_name: str = Field(min_length=1, examples=["manish subhash joshi"])


class KundaliDeleteRequest(BaseModel):
    email_id: EmailStr = Field(examples=["manish.joshi@gmail.com"])
    name: str = Field(min_length=1, examples=["manish subhash joshi"])


class KundaliSearchRequest(BaseModel):
    email_id: EmailStr = Field(examples=["manish.joshi@gmail.com"])
    query: str = Field(min_length=3, examples=["man"])


class KundaliDetails(BaseModel):
    email_id: EmailStr
    name: str
    gender: str
    birth_date: Date
    birth_time: Time
    birth_place: str
    timezone: str
    latitude: float
    longitude: float
    file_name: str


class KundaliSavedResponse(BaseModel):
    kundali: KundaliDetails


class KundaliListResponse(BaseModel):
    kundalis: list[KundaliDetails]


class KundaliDeletedResponse(BaseModel):
    deleted: bool
    file_name: str
