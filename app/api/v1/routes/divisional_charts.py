from fastapi import APIRouter

from app.models.chart import DivisionalChartsRequest, DivisionalChartsResponse
from app.services.chart_service import ChartService

router = APIRouter()
chart_service = ChartService()


@router.post(
    "/calculate",
    response_model=DivisionalChartsResponse,
    summary="Calculate divisional charts",
    openapi_extra={
        "requestBody": {
            "content": {
                "application/json": {
                    "example": {
                        "birth": {
                            "date": "1979-06-12",
                            "time": "14:50:14",
                            "timezone": "Asia/Kolkata",
                            "latitude": 21.14631,
                            "longitude": 79.08491,
                        },
                        "settings": {
                            "ayanamsa": "lahiri",
                            "house_system": "whole_sign",
                        },
                        "charts": ["D9", "D10"],
                    }
                }
            }
        }
    },
)
def calculate_divisional_charts(request: DivisionalChartsRequest) -> DivisionalChartsResponse:
    return chart_service.calculate_divisional_charts(request)
