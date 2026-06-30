from fastapi import APIRouter

from app.models.chart import PlanetStatesRequest, PlanetStatesResponse
from app.services.chart_service import ChartService

router = APIRouter()
chart_service = ChartService()


@router.post("/planets", response_model=PlanetStatesResponse)
def calculate_planet_states(request: PlanetStatesRequest) -> PlanetStatesResponse:
    return chart_service.calculate_planet_states(request)
