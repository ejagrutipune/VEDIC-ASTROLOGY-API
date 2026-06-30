from fastapi import APIRouter

from app.models.chart import ChartClassificationRequest, ChartClassificationResponse
from app.services.chart_service import ChartService

router = APIRouter()
chart_service = ChartService()


@router.post("/chart", response_model=ChartClassificationResponse)
def classify_chart(request: ChartClassificationRequest) -> ChartClassificationResponse:
    return chart_service.classify_chart(request)
