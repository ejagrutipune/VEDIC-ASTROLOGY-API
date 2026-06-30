from fastapi import APIRouter

from app.models.chart import PanchangaRequest, PanchangaResponse
from app.services.chart_service import ChartService

router = APIRouter()
chart_service = ChartService()


@router.post("/calculate", response_model=PanchangaResponse)
def calculate_panchanga(request: PanchangaRequest) -> PanchangaResponse:
    return chart_service.calculate_panchanga(request)
