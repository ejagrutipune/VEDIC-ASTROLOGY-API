from fastapi import APIRouter

from app.models.chart import (
    AshtakavargaRequest,
    AshtakavargaSummaryResponse,
    BhinnaAshtakavargaResponse,
    SarvaAshtakavargaResponse,
)
from app.services.chart_service import ChartService

router = APIRouter()
chart_service = ChartService()


@router.post("/bhinna", response_model=BhinnaAshtakavargaResponse)
def calculate_bhinna_ashtakavarga(
    request: AshtakavargaRequest,
) -> BhinnaAshtakavargaResponse:
    return chart_service.calculate_bhinna_ashtakavarga(request)


@router.post("/sarva", response_model=SarvaAshtakavargaResponse)
def calculate_sarva_ashtakavarga(
    request: AshtakavargaRequest,
) -> SarvaAshtakavargaResponse:
    return chart_service.calculate_sarva_ashtakavarga(request)


@router.post("/summary", response_model=AshtakavargaSummaryResponse)
def calculate_ashtakavarga_summary(
    request: AshtakavargaRequest,
) -> AshtakavargaSummaryResponse:
    return chart_service.calculate_ashtakavarga_summary(request)
