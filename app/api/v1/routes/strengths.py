from fastapi import APIRouter

from app.models.chart import (
    BalaRankingRequest,
    BalaRankingResponse,
    BalaSummaryRequest,
    BalaSummaryResponse,
    BhavBalRequest,
    BhavBalResponse,
    CheshtaBalResponse,
    DrekkanaBalResponse,
    KalaBalResponse,
    KendradiBalResponse,
    OjayugmaBalResponse,
    PlanetStrengthsRequest,
    PlanetStrengthsResponse,
    SaptavargajaDiagnosticsResponse,
    SthanBalComparisonRequest,
    SthanBalComparisonResponse,
    SthanBalRequest,
    SthanBalResponse,
    UchchaBalResponse,
)
from app.services.chart_service import ChartService

router = APIRouter()
chart_service = ChartService()


@router.post("/planets", response_model=PlanetStrengthsResponse)
def calculate_planet_strengths(request: PlanetStrengthsRequest) -> PlanetStrengthsResponse:
    return chart_service.calculate_planet_strengths(request)


@router.post("/planet-bal", response_model=PlanetStrengthsResponse)
def calculate_planet_bal(request: PlanetStrengthsRequest) -> PlanetStrengthsResponse:
    return chart_service.calculate_planet_strengths(request)


@router.post("/sthan-bal", response_model=SthanBalResponse)
def calculate_sthan_bal(request: SthanBalRequest) -> SthanBalResponse:
    return chart_service.calculate_sthan_bal(request)


@router.post("/uchcha-bal", response_model=UchchaBalResponse)
def calculate_uchcha_bal(request: SthanBalRequest) -> UchchaBalResponse:
    return chart_service.calculate_uchcha_bal(request)


@router.post("/oja-yugma-bal", response_model=OjayugmaBalResponse)
def calculate_oja_yugma_bal(request: SthanBalRequest) -> OjayugmaBalResponse:
    return chart_service.calculate_ojayugma_bal(request)


@router.post("/kendradi-bal", response_model=KendradiBalResponse)
def calculate_kendradi_bal(request: SthanBalRequest) -> KendradiBalResponse:
    return chart_service.calculate_kendradi_bal(request)


@router.post("/drekkana-bal", response_model=DrekkanaBalResponse)
def calculate_drekkana_bal(request: SthanBalRequest) -> DrekkanaBalResponse:
    return chart_service.calculate_drekkana_bal(request)


@router.post("/kala-bal", response_model=KalaBalResponse)
def calculate_kala_bal(request: SthanBalRequest) -> KalaBalResponse:
    return chart_service.calculate_kala_bal(request)


@router.post("/cheshta-bal", response_model=CheshtaBalResponse)
def calculate_cheshta_bal(request: SthanBalRequest) -> CheshtaBalResponse:
    return chart_service.calculate_cheshta_bal(request)


@router.post("/saptavargaja-diagnostics", response_model=SaptavargajaDiagnosticsResponse)
def calculate_saptavargaja_diagnostics(
    request: SthanBalRequest,
) -> SaptavargajaDiagnosticsResponse:
    return chart_service.calculate_saptavargaja_diagnostics(request)


@router.post("/saptavargaja-bal", response_model=SaptavargajaDiagnosticsResponse)
def calculate_saptavargaja_bal(request: SthanBalRequest) -> SaptavargajaDiagnosticsResponse:
    return chart_service.calculate_saptavargaja_bal(request)


@router.post("/sthan-bal/compare", response_model=SthanBalComparisonResponse)
def compare_sthan_bal(request: SthanBalComparisonRequest) -> SthanBalComparisonResponse:
    return chart_service.compare_sthan_bal(request)


@router.post("/bhav-bal", response_model=BhavBalResponse)
def calculate_bhav_bal(request: BhavBalRequest) -> BhavBalResponse:
    return chart_service.calculate_bhav_bal(request)


@router.post("/summary", response_model=BalaSummaryResponse)
def calculate_bala_summary(request: BalaSummaryRequest) -> BalaSummaryResponse:
    return chart_service.calculate_bala_summary(request)


@router.post("/bala-ranking", response_model=BalaRankingResponse)
def calculate_bala_ranking(request: BalaRankingRequest) -> BalaRankingResponse:
    return chart_service.calculate_bala_ranking(request)
