from fastapi import APIRouter

from app.models.chart import YogasRequest, YogasResponse
from app.services.chart_service import ChartService

router = APIRouter()
chart_service = ChartService()


@router.post("/detect", response_model=YogasResponse)
def detect_yogas(request: YogasRequest) -> YogasResponse:
    return chart_service.detect_yogas(request)
