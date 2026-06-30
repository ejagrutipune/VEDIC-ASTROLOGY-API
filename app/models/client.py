from pydantic import BaseModel, ConfigDict, EmailStr, Field

MANISH_CLIENT_EXAMPLE = {
    "name": "manish",
    "surname": "joshi",
    "email_id": "manish.joshi@gmail.com",
    "password": "StrongPass123",
}


class ClientDetailsRequest(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": MANISH_CLIENT_EXAMPLE})

    name: str = Field(min_length=1, examples=["manish"])
    surname: str = Field(min_length=1, examples=["joshi"])
    email_id: EmailStr = Field(examples=["manish.joshi@gmail.com"])
    password: str = Field(min_length=8, examples=["StrongPass123"])


class ClientLookupRequest(BaseModel):
    email_id: EmailStr = Field(examples=["manish.joshi@gmail.com"])


class ClientLoginRequest(BaseModel):
    email_id: EmailStr = Field(examples=["manish.joshi@gmail.com"])
    password: str = Field(min_length=1, examples=["StrongPass123"])


class ClientDetailsResponse(BaseModel):
    name: str
    surname: str
    email_id: EmailStr


class ClientStoredResponse(BaseModel):
    client: ClientDetailsResponse


class ClientLoginResponse(BaseModel):
    authenticated: bool
    client: ClientDetailsResponse
