from fastapi import APIRouter

from app.models.chart import PlanetRelationshipsRequest, PlanetRelationshipsResponse
from app.services.chart_service import ChartService

router = APIRouter()
chart_service = ChartService()


@router.post("/analyze", response_model=PlanetRelationshipsResponse)
def analyze_relationships(
    request: PlanetRelationshipsRequest,
) -> PlanetRelationshipsResponse:
    return chart_service.analyze_relationships(request)
