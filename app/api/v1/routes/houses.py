from fastapi import APIRouter

from app.models.chart import HouseAnalysisRequest, HouseAnalysisResponse
from app.services.chart_service import ChartService

router = APIRouter()
chart_service = ChartService()


@router.post("/analyze", response_model=HouseAnalysisResponse)
def analyze_houses(request: HouseAnalysisRequest) -> HouseAnalysisResponse:
    return chart_service.analyze_houses(request)
