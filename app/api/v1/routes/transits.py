from fastapi import APIRouter

from app.models.chart import TransitRequest, TransitResponse
from app.services.chart_service import ChartService

router = APIRouter()
chart_service = ChartService()


@router.post("/snapshot", response_model=TransitResponse)
def calculate_transit_snapshot(request: TransitRequest) -> TransitResponse:
    return chart_service.calculate_transit_snapshot(request)
