from fastapi import APIRouter

from app.models.chart import KundliSummaryRequest, KundliSummaryResponse
from app.services.chart_service import ChartService

router = APIRouter()
chart_service = ChartService()


@router.post("/kundli", response_model=KundliSummaryResponse)
def summarize_kundli(request: KundliSummaryRequest) -> KundliSummaryResponse:
    return chart_service.summarize_kundli(request)
