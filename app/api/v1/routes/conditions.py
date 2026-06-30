from fastapi import APIRouter

from app.models.chart import ConditionsRequest, ConditionsResponse
from app.services.chart_service import ChartService

router = APIRouter()
chart_service = ChartService()


@router.post("/analyze", response_model=ConditionsResponse)
def analyze_conditions(request: ConditionsRequest) -> ConditionsResponse:
    return chart_service.analyze_conditions(request)
