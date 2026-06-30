from fastapi import APIRouter

from app.models.kundali import (
    KundaliDeletedResponse,
    KundaliDeleteRequest,
    KundaliListResponse,
    KundaliLookupRequest,
    KundaliSaveRequest,
    KundaliSavedResponse,
    KundaliSearchRequest,
    KundaliUpdateRequest,
)
from app.services.kundali_service import KundaliService

router = APIRouter()
kundali_service = KundaliService()


@router.post("/saveKundali", response_model=KundaliSavedResponse)
def save_kundali(request: KundaliSaveRequest) -> KundaliSavedResponse:
    return KundaliSavedResponse(kundali=kundali_service.save_kundali(request))


@router.post("/getAllKundalis", response_model=KundaliListResponse)
def get_all_kundalis(request: KundaliLookupRequest) -> KundaliListResponse:
    return KundaliListResponse(kundalis=kundali_service.get_all_kundalis(request.email_id))


@router.post("/search", response_model=KundaliListResponse)
def search_kundalis(request: KundaliSearchRequest) -> KundaliListResponse:
    return KundaliListResponse(
        kundalis=kundali_service.search_kundalis(request.email_id, request.query)
    )


@router.post("/updateKundali", response_model=KundaliSavedResponse)
def update_kundali(request: KundaliUpdateRequest) -> KundaliSavedResponse:
    return KundaliSavedResponse(kundali=kundali_service.update_kundali(request))


@router.post("/deleteKundali", response_model=KundaliDeletedResponse)
def delete_kundali(request: KundaliDeleteRequest) -> KundaliDeletedResponse:
    file_name = kundali_service.delete_kundali(request.email_id, request.name)
    return KundaliDeletedResponse(deleted=True, file_name=file_name)
