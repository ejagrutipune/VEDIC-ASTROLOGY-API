from fastapi import APIRouter

from app.models.chart import (
    CompatibilityRequest,
    CompatibilityResponse,
    CompatibilitySummaryRequest,
    CompatibilitySummaryResponse,
)
from app.services.chart_service import ChartService

router = APIRouter()
chart_service = ChartService()


@router.post("/ashtakoota", response_model=CompatibilityResponse)
def calculate_ashtakoota_compatibility(request: CompatibilityRequest) -> CompatibilityResponse:
    return chart_service.calculate_compatibility(request)


@router.post("/summary", response_model=CompatibilitySummaryResponse)
def summarize_compatibility(request: CompatibilitySummaryRequest) -> CompatibilitySummaryResponse:
    return chart_service.summarize_compatibility(request)
