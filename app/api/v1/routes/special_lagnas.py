from fastapi import APIRouter

from app.models.chart import (
    JaiminiKarakasRequest,
    JaiminiKarakasResponse,
    JaiminiPadasRequest,
    JaiminiPadasResponse,
    SpecialLagnasRequest,
    SpecialLagnasResponse,
)
from app.services.chart_service import ChartService

router = APIRouter()
chart_service = ChartService()


@router.post("/calculate", response_model=SpecialLagnasResponse)
def calculate_special_lagnas(request: SpecialLagnasRequest) -> SpecialLagnasResponse:
    return chart_service.calculate_special_lagnas(request)


@router.post("/jaimini-padas", response_model=JaiminiPadasResponse)
def calculate_jaimini_padas(request: JaiminiPadasRequest) -> JaiminiPadasResponse:
    return chart_service.calculate_jaimini_padas(request)


@router.post("/jaimini-karakas", response_model=JaiminiKarakasResponse)
def calculate_jaimini_karakas(request: JaiminiKarakasRequest) -> JaiminiKarakasResponse:
    return chart_service.calculate_jaimini_karakas(request)
