from fastapi import APIRouter

from app.models.client import (
    ClientDetailsRequest,
    ClientLoginRequest,
    ClientLoginResponse,
    ClientLookupRequest,
    ClientStoredResponse,
)
from app.services.client_service import ClientService

router = APIRouter()
client_service = ClientService()


@router.post("/setClientDetails", response_model=ClientStoredResponse)
def set_client_details(request: ClientDetailsRequest) -> ClientStoredResponse:
    return ClientStoredResponse(client=client_service.set_client_details(request))


@router.post("/getClientDetails", response_model=ClientStoredResponse)
def get_client_details(request: ClientLookupRequest) -> ClientStoredResponse:
    return ClientStoredResponse(client=client_service.get_client_details(request.email_id))


@router.post("/verifyClientLogin", response_model=ClientLoginResponse)
def verify_client_login(request: ClientLoginRequest) -> ClientLoginResponse:
    return ClientLoginResponse(
        authenticated=True,
        client=client_service.verify_client_login(request),
    )
