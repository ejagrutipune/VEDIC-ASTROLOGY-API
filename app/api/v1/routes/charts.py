from fastapi import APIRouter

from app.models.chart import BirthChartRequest, BirthChartResponse
from app.services.chart_service import ChartService

router = APIRouter()
chart_service = ChartService()


@router.post("/birth", response_model=BirthChartResponse)
def calculate_birth_chart(request: BirthChartRequest) -> BirthChartResponse:
    return chart_service.calculate_birth_chart(request)
