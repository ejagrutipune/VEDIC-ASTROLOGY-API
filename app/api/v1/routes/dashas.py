from fastapi import APIRouter

from app.models.chart import (
    CurrentVimshottariDashaRequest,
    CurrentVimshottariDashaResponse,
    VimshottariDashaRequest,
    VimshottariDashaResponse,
)
from app.services.chart_service import ChartService

router = APIRouter()
chart_service = ChartService()


@router.post("/vimshottari", response_model=VimshottariDashaResponse)
def calculate_vimshottari_dasha(request: VimshottariDashaRequest) -> VimshottariDashaResponse:
    return chart_service.calculate_vimshottari_dasha(request)


@router.post("/current", response_model=CurrentVimshottariDashaResponse)
def calculate_current_vimshottari_dasha(
    request: CurrentVimshottariDashaRequest,
) -> CurrentVimshottariDashaResponse:
    return chart_service.calculate_current_vimshottari_dasha(request)
