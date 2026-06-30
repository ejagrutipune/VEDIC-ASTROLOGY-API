from fastapi import APIRouter

from app.models.chart import UpagrahasRequest, UpagrahasResponse
from app.services.chart_service import ChartService

router = APIRouter()
chart_service = ChartService()


@router.post("/calculate", response_model=UpagrahasResponse)
def calculate_upagrahas(request: UpagrahasRequest) -> UpagrahasResponse:
    return chart_service.calculate_upagrahas(request)
