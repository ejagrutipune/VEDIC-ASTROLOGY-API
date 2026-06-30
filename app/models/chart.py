from __future__ import annotations

from datetime import date as Date
from datetime import time as Time
from enum import StrEnum
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, Field, field_validator

MANISH_BIRTH_EXAMPLE = {
    "date": "1979-06-12",
    "time": "14:50:14",
    "timezone": "Asia/Kolkata",
    "latitude": 21.14631,
    "longitude": 79.08491,
}

MANISH_CHART_REQUEST_EXAMPLE = {
    "birth": MANISH_BIRTH_EXAMPLE,
    "settings": {
        "ayanamsa": "lahiri",
        "house_system": "whole_sign",
    },
}
MANISH_CURRENT_DASHA_REQUEST_EXAMPLE = {
    **MANISH_CHART_REQUEST_EXAMPLE,
    "target": MANISH_BIRTH_EXAMPLE,
}
MANISH_TRANSIT_REQUEST_EXAMPLE = {
    "transit": MANISH_BIRTH_EXAMPLE,
    "settings": {
        "ayanamsa": "lahiri",
        "house_system": "whole_sign",
    },
}
MANISH_COMPATIBILITY_REQUEST_EXAMPLE = {
    "profile_a": MANISH_BIRTH_EXAMPLE,
    "profile_b": MANISH_BIRTH_EXAMPLE,
    "settings": {
        "ayanamsa": "lahiri",
        "house_system": "whole_sign",
    },
}
MANISH_DIVISIONAL_CHARTS_REQUEST_EXAMPLE = {
    **MANISH_CHART_REQUEST_EXAMPLE,
    "charts": ["D1", "D2", "D3", "D4", "D7", "D9", "D10", "D12"],
}
MANISH_STHAN_BAL_COMPARISON_EXAMPLE = {
    **MANISH_CHART_REQUEST_EXAMPLE,
    "expected_virupa": {
        "sun": 160.46,
        "moon": 87.83,
        "mars": 244.19,
        "mercury": 216.71,
        "jupiter": 274.59,
        "venus": 222.82,
        "saturn": 205.07,
    },
}


class Ayanamsa(StrEnum):
    LAHIRI = "lahiri"
    RAMAN = "raman"
    KRISHNAMURTI = "krishnamurti"
    YUKTESHWAR = "yukteshwar"


class HouseSystem(StrEnum):
    WHOLE_SIGN = "whole_sign"


class BirthData(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": MANISH_BIRTH_EXAMPLE})

    date: Date = Field(examples=["1979-06-12"])
    time: Time = Field(examples=["14:50:14"])
    timezone: str = Field(examples=["Asia/Kolkata"])
    latitude: float = Field(ge=-90, le=90, examples=[21.14631])
    longitude: float = Field(ge=-180, le=180, examples=[79.08491])

    @field_validator("timezone")
    @classmethod
    def timezone_must_exist(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except ZoneInfoNotFoundError as exc:
            raise ValueError(f"Unknown IANA timezone: {value}") from exc
        return value


class ChartSettings(BaseModel):
    ayanamsa: Ayanamsa = Ayanamsa.LAHIRI
    house_system: HouseSystem = HouseSystem.WHOLE_SIGN


class ChartBirthRequest(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": MANISH_CHART_REQUEST_EXAMPLE})

    birth: BirthData
    settings: ChartSettings = Field(default_factory=ChartSettings)


class BirthChartRequest(ChartBirthRequest):
    pass


class PanchangaRequest(ChartBirthRequest):
    pass


class ConditionsRequest(ChartBirthRequest):
    pass


class YogasRequest(ChartBirthRequest):
    pass


class VimshottariDashaRequest(ChartBirthRequest):
    pass


class TargetDateTime(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": MANISH_BIRTH_EXAMPLE})

    date: Date = Field(examples=["1979-06-12"])
    time: Time = Field(examples=["14:50:14"])
    timezone: str = Field(examples=["Asia/Kolkata"])

    @field_validator("timezone")
    @classmethod
    def timezone_must_exist(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except ZoneInfoNotFoundError as exc:
            raise ValueError(f"Unknown IANA timezone: {value}") from exc
        return value


class CurrentVimshottariDashaRequest(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": MANISH_CURRENT_DASHA_REQUEST_EXAMPLE})

    birth: BirthData
    target: TargetDateTime
    settings: ChartSettings = Field(default_factory=ChartSettings)


class DivisionalChartsRequest(ChartBirthRequest):
    model_config = ConfigDict(
        json_schema_extra={"example": MANISH_DIVISIONAL_CHARTS_REQUEST_EXAMPLE}
    )

    charts: list[str] = Field(
        default_factory=lambda: ["D1", "D2", "D3", "D4", "D7", "D9", "D10", "D12"],
        examples=[["D1", "D2", "D3", "D4", "D7", "D9", "D10", "D12", "D60"]],
        description=(
            "Supported chart codes: D1, D2, D3, D4, D7, D9, D10, D12, "
            "D16, D20, D24, D27, D30, D40, D45, D60."
        ),
    )

    @field_validator("charts")
    @classmethod
    def charts_must_be_supported(cls, value: list[str]) -> list[str]:
        supported = {
            "D1",
            "D2",
            "D3",
            "D4",
            "D7",
            "D9",
            "D10",
            "D12",
            "D16",
            "D20",
            "D24",
            "D27",
            "D30",
            "D40",
            "D45",
            "D60",
        }
        normalized = [chart.upper() for chart in value]
        unsupported = sorted(set(normalized) - supported)
        if unsupported:
            raise ValueError(f"Unsupported divisional charts: {', '.join(unsupported)}")
        return normalized


class HouseAnalysisRequest(ChartBirthRequest):
    pass


class PlanetRelationshipsRequest(ChartBirthRequest):
    pass


class PlanetStrengthsRequest(ChartBirthRequest):
    pass


class SthanBalRequest(ChartBirthRequest):
    pass


class SthanBalComparisonRequest(ChartBirthRequest):
    model_config = ConfigDict(
        json_schema_extra={"example": MANISH_STHAN_BAL_COMPARISON_EXAMPLE}
    )

    expected_virupa: dict[str, float] = Field(
        examples=[
            {
                "sun": 160.46,
                "moon": 87.83,
                "mars": 244.19,
                "mercury": 216.71,
                "jupiter": 274.59,
                "venus": 222.82,
                "saturn": 205.07,
            }
        ],
        description=(
            "Expected Sthana Bala totals in Virupas keyed by planet key "
            "(sun, moon, mars, mercury, jupiter, venus, saturn)."
        ),
    )
    expected_components: dict[str, dict[str, float]] = Field(
        default_factory=dict,
        examples=[
            {
                "sun": {
                    "uchcha_bala": 17.94,
                    "saptavargaja_bala": 90.0,
                    "ojayugma_bala": 15.0,
                    "kendradi_bala": 15.0,
                    "drekkana_bala": 15.0,
                }
            }
        ],
        description=(
            "Optional expected component values keyed by planet key and component name. "
            "Use uchcha_bala, saptavargaja_bala, ojayugma_bala, kendradi_bala, drekkana_bala."
        ),
    )

    @field_validator("expected_virupa")
    @classmethod
    def expected_virupa_planets_must_be_supported(
        cls,
        value: dict[str, float],
    ) -> dict[str, float]:
        supported = {"sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn"}
        normalized = {planet.lower(): virupa for planet, virupa in value.items()}
        unsupported = sorted(set(normalized) - supported)
        if unsupported:
            raise ValueError(f"Unsupported planet key(s): {', '.join(unsupported)}")
        return normalized


class BhavBalRequest(ChartBirthRequest):
    pass


class BalaSummaryRequest(ChartBirthRequest):
    pass


class BalaRankingRequest(ChartBirthRequest):
    pass


class AshtakavargaRequest(ChartBirthRequest):
    pass


class SpecialLagnasRequest(ChartBirthRequest):
    pass


class JaiminiPadasRequest(ChartBirthRequest):
    pass


class JaiminiKarakasRequest(ChartBirthRequest):
    pass


class UpagrahasRequest(ChartBirthRequest):
    pass


class PlanetStatesRequest(ChartBirthRequest):
    pass


class ChartClassificationRequest(ChartBirthRequest):
    pass


class KundliSummaryRequest(ChartBirthRequest):
    pass


class TransitData(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": MANISH_BIRTH_EXAMPLE})

    date: Date = Field(examples=["1979-06-12"])
    time: Time = Field(examples=["14:50:14"])
    timezone: str = Field(examples=["Asia/Kolkata"])
    latitude: float | None = Field(default=None, ge=-90, le=90, examples=[21.14631])
    longitude: float | None = Field(default=None, ge=-180, le=180, examples=[79.08491])

    @field_validator("timezone")
    @classmethod
    def timezone_must_exist(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except ZoneInfoNotFoundError as exc:
            raise ValueError(f"Unknown IANA timezone: {value}") from exc
        return value


class TransitRequest(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": MANISH_TRANSIT_REQUEST_EXAMPLE})

    transit: TransitData
    settings: ChartSettings = Field(default_factory=ChartSettings)


class CompatibilityRequest(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": MANISH_COMPATIBILITY_REQUEST_EXAMPLE})

    profile_a: BirthData
    profile_b: BirthData
    settings: ChartSettings = Field(default_factory=ChartSettings)


class CompatibilitySummaryRequest(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": MANISH_COMPATIBILITY_REQUEST_EXAMPLE})

    profile_a: BirthData
    profile_b: BirthData
    settings: ChartSettings = Field(default_factory=ChartSettings)


class ZodiacPosition(BaseModel):
    longitude: float
    sign: str
    degrees_in_sign: float
    nakshatra: str
    pada: int


class PlanetPosition(BaseModel):
    key: str
    name: str
    position: ZodiacPosition
    house: int
    latitude: float
    speed_longitude: float
    is_retrograde: bool


class PlanetConditionDetails(BaseModel):
    planet_key: str
    planet: str
    dignity: str
    is_exalted: bool
    is_debilitated: bool
    is_own_sign: bool
    is_moolatrikona: bool
    is_combust: bool
    combustion_distance: float | None
    aspects: list[int]


class DivisionalPlanetPosition(BaseModel):
    key: str
    name: str
    position: ZodiacPosition


class DivisionalChart(BaseModel):
    code: str
    name: str
    ascendant: ZodiacPosition
    planets: list[DivisionalPlanetPosition]


class House(BaseModel):
    number: int
    sign: str
    sign_index: int


class HouseAnalysisDetails(BaseModel):
    house: int
    sign: str
    sign_index: int
    lord_key: str | None
    lord: str | None
    lord_house: int | None
    lord_sign: str | None
    occupants: list[str]
    aspected_by: list[str]


class PlanetAspectDetails(BaseModel):
    source_key: str
    source: str
    target_key: str
    target: str
    aspect: str
    source_house: int
    target_house: int
    target_sign: str


class PlanetConjunctionDetails(BaseModel):
    house: int
    sign: str
    planets: list[str]
    planet_keys: list[str]


class PlanetRelationshipsDetails(BaseModel):
    conjunctions: list[PlanetConjunctionDetails]
    aspects: list[PlanetAspectDetails]


class PlanetStrengthDetails(BaseModel):
    planet_key: str
    planet: str
    score: int
    score_unit: str
    virupa: float
    rupa: float
    normalized_score: int
    grade: str
    components: dict[str, float]
    factors: list[str]


class SthanBalDetails(BaseModel):
    planet_key: str
    planet: str
    score: int
    sthana_bala: float
    uchcha: float
    saptavargaja: float
    oja_yugma: float
    kendra: float
    drekkana: float
    score_unit: str
    virupa: float
    rupa: float
    normalized_score: int
    grade: str
    components: dict[str, float]
    saptavargaja_diagnostics: list["SaptavargajaDiagnosticDetails"]
    factors: list[str]


class UchchaBalDetails(BaseModel):
    planet_key: str
    planet: str
    longitude: float
    exaltation_longitude: float
    debilitation_longitude: float
    distance_from_debilitation: float
    virupa: float
    rupa: float


class OjayugmaPlacementDetails(BaseModel):
    chart_code: str
    sign_index: int
    sign: str
    is_odd_sign: bool
    matched: bool
    contribution: float


class OjayugmaBalDetails(BaseModel):
    planet_key: str
    planet: str
    planet_type: str
    virupa: float
    rupa: float
    placements: list[OjayugmaPlacementDetails]


class KendradiBalDetails(BaseModel):
    planet_key: str
    planet: str
    house: int
    house_category: str
    virupa: float
    rupa: float


class DrekkanaBalDetails(BaseModel):
    planet_key: str
    planet: str
    planet_type: str
    longitude: float
    degrees_in_sign: float
    drekkana: int
    matched: bool
    virupa: float
    rupa: float


class KalaBalDetails(BaseModel):
    planet_key: str
    planet: str
    kala_bala: float
    rupa: float
    natonnata: float
    paksha: float
    tribhaga: float
    abda: float
    maasa: float
    vaara: float
    hora: float
    ayana: float
    yuddha: float


class KalaBalDiagnostics(BaseModel):
    abda_lord_key: str
    abda_lord: str
    maasa_lord_key: str
    maasa_lord: str
    vaara_lord_key: str
    vaara_lord: str
    hora_lord_key: str
    hora_lord: str
    is_daytime: bool


class CheshtaBalDetails(BaseModel):
    planet_key: str
    planet: str
    cheshta_bala: float
    rupa: float
    sidereal_longitude: float
    tropical_longitude: float
    daily_motion: float
    is_retrograde: bool
    solar_elongation: float
    cheshta_kendra: float
    calculation_basis: str


class SaptavargajaDiagnosticDetails(BaseModel):
    chart_code: str
    sign_index: int
    sign: str
    dignity: str
    contribution: float


class SaptavargajaPlanetDiagnostics(BaseModel):
    planet_key: str
    planet: str
    total_virupa: float
    total_rupa: float
    diagnostics: list[SaptavargajaDiagnosticDetails]


class SthanBalComparisonDetails(BaseModel):
    planet_key: str
    planet: str
    expected_virupa: float
    calculated_virupa: float
    delta_virupa: float
    calculated_saptavargaja_virupa: float
    required_saptavargaja_virupa: float
    saptavargaja_delta_virupa: float
    non_saptavargaja_virupa: float
    component_deltas: dict[str, float]
    diagnostics: list[SaptavargajaDiagnosticDetails]


class BhavBalDetails(BaseModel):
    house: int
    score: int
    score_unit: str
    virupa: float
    rupa: float
    normalized_score: int
    grade: str
    components: dict[str, float]
    factors: list[str]


class BalaRankingDetails(BaseModel):
    planet_key: str
    planet: str
    house: int
    total_score: int
    grade: str
    planet_bal_score: int
    sthan_bal_score: int
    bhav_bal_score: int
    factors: list[str]


class AshtakavargaSignPoints(BaseModel):
    sign_index: int
    sign: str
    house: int
    points: int


class BhinnaAshtakavargaDetails(BaseModel):
    planet_key: str
    planet: str
    total_points: int
    expected_total_points: int
    points: list[AshtakavargaSignPoints]
    factors: list[str]


class SarvaAshtakavargaDetails(BaseModel):
    total_points: int
    expected_total_points: int
    points: list[AshtakavargaSignPoints]


class AshtakavargaSummaryDetails(BaseModel):
    strongest_houses: list[int]
    weakest_houses: list[int]
    transit_supportive_houses: list[int]
    transit_sensitive_houses: list[int]
    factors: list[str]


class SpecialLagnaDetails(BaseModel):
    key: str
    name: str
    longitude: float
    sign_index: int
    sign: str
    house: int
    factors: list[str]


class ArudhaPadaDetails(BaseModel):
    key: str
    name: str
    source_house: int
    source_sign_index: int
    source_sign: str
    lord_key: str
    lord: str
    lord_sign_index: int
    lord_sign: str
    longitude: float
    sign_index: int
    sign: str
    house: int
    is_exception_applied: bool
    aliases: list[str]
    factors: list[str]


class UpagrahaDetails(BaseModel):
    key: str
    name: str
    longitude: float
    sign_index: int
    sign: str
    house: int
    calculation_basis: str
    factors: list[str]


class JaiminiKarakaDetails(BaseModel):
    key: str
    name: str
    planet_key: str
    planet: str
    degree_in_sign: float
    rank: int
    factors: list[str]


class PlanetStateDetails(BaseModel):
    planet_key: str
    planet: str
    age_avastha: str
    dignity_state: str
    degree_in_sign: float
    factors: list[str]


class PlanetClassificationDetails(BaseModel):
    planet_key: str
    planet: str
    natural_nature: str
    functional_nature: str
    ruled_houses: list[int]
    reasons: list[str]


class HouseClassificationDetails(BaseModel):
    house: int
    categories: list[str]


class ChartClassificationDetails(BaseModel):
    planets: list[PlanetClassificationDetails]
    houses: list[HouseClassificationDetails]


class DashaSubPeriod(BaseModel):
    lord_key: str
    lord: str
    start: str
    end: str
    duration_years: float
    pratyantardashas: list["DashaSubPeriod"] | None = None


class DashaPeriod(BaseModel):
    lord_key: str
    lord: str
    start: str
    end: str
    duration_years: float
    antardashas: list[DashaSubPeriod]


class VimshottariDasha(BaseModel):
    moon_nakshatra: str
    moon_nakshatra_index: int
    birth_dasha_lord_key: str
    birth_dasha_lord: str
    balance_years: float
    mahadashas: list[DashaPeriod]


class ActiveVimshottariDasha(BaseModel):
    mahadasha: DashaSubPeriod
    antardasha: DashaSubPeriod
    pratyantardasha: DashaSubPeriod


class PanchangaDetails(BaseModel):
    tithi_index: int
    tithi: str
    paksha: str
    tithi_elapsed_percentage: float
    tithi_remaining_percentage: float
    vara: str
    nakshatra_index: int
    nakshatra: str
    pada: int
    yoga_index: int
    yoga: str
    karana_index: int
    karana: str


class YogaDetails(BaseModel):
    key: str
    name: str
    is_present: bool
    strength: str
    factors: list[str]


class BirthChartResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    house_system: HouseSystem
    ascendant: ZodiacPosition
    houses: list[House]
    planets: list[PlanetPosition]
    panchanga: PanchangaDetails
    conditions: list[PlanetConditionDetails]
    yogas: list[YogaDetails]
    house_analysis: list[HouseAnalysisDetails]
    planet_relationships: PlanetRelationshipsDetails
    planet_strengths: list[PlanetStrengthDetails]
    planet_states: list[PlanetStateDetails]
    classifications: ChartClassificationDetails
    divisional_charts: list[DivisionalChart]
    vimshottari_dasha: VimshottariDasha


class PanchangaResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    sun: ZodiacPosition
    moon: ZodiacPosition
    panchanga: PanchangaDetails


class ConditionsResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    conditions: list[PlanetConditionDetails]


class YogasResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    yogas: list[YogaDetails]


class VimshottariDashaResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    moon: ZodiacPosition
    vimshottari_dasha: VimshottariDasha


class CurrentVimshottariDashaResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    moon: ZodiacPosition
    active_dasha: ActiveVimshottariDasha


class DivisionalChartsResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    divisional_charts: list[DivisionalChart]


class HouseAnalysisResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    house_analysis: list[HouseAnalysisDetails]


class PlanetRelationshipsResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    planet_relationships: PlanetRelationshipsDetails


class PlanetStrengthsResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    scoring_method: str
    planet_strengths: list[PlanetStrengthDetails]


class SthanBalResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    scoring_method: str
    sthan_bal: list[SthanBalDetails]


class UchchaBalResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    scoring_method: str
    uchcha_bal: list[UchchaBalDetails]


class OjayugmaBalResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    scoring_method: str
    ojayugma_bal: list[OjayugmaBalDetails]


class KendradiBalResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    scoring_method: str
    kendradi_bal: list[KendradiBalDetails]


class DrekkanaBalResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    scoring_method: str
    drekkana_bal: list[DrekkanaBalDetails]


class KalaBalResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    scoring_method: str
    diagnostics: KalaBalDiagnostics
    kala_bal: list[KalaBalDetails]


class CheshtaBalResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    scoring_method: str
    cheshta_bal: list[CheshtaBalDetails]


class SaptavargajaDiagnosticsResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    scoring_method: str
    saptavargaja_diagnostics: list[SaptavargajaPlanetDiagnostics]


class SthanBalComparisonResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    scoring_method: str
    comparisons: list[SthanBalComparisonDetails]


class BhavBalResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    scoring_method: str
    bhav_bal: list[BhavBalDetails]


class BalaSummaryResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    scoring_method: str
    sthan_bal: list[SthanBalDetails]
    bhav_bal: list[BhavBalDetails]
    planet_bal: list[PlanetStrengthDetails]


class BalaRankingResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    scoring_method: str
    rankings: list[BalaRankingDetails]


class BhinnaAshtakavargaResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    scoring_method: str
    bhinna_ashtakavarga: list[BhinnaAshtakavargaDetails]


class SarvaAshtakavargaResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    scoring_method: str
    sarva_ashtakavarga: SarvaAshtakavargaDetails


class AshtakavargaSummaryResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    scoring_method: str
    bhinna_ashtakavarga: list[BhinnaAshtakavargaDetails]
    sarva_ashtakavarga: SarvaAshtakavargaDetails
    summary: AshtakavargaSummaryDetails


class SpecialLagnasResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    calculation_method: str
    atmakaraka: str
    atmakaraka_key: str
    lagnas: list[SpecialLagnaDetails]


class JaiminiPadasResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    calculation_method: str
    arudha_lagna: ArudhaPadaDetails
    upapada_lagna: ArudhaPadaDetails
    padas: list[ArudhaPadaDetails]


class JaiminiKarakasResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    calculation_method: str
    karakas: list[JaiminiKarakaDetails]
    karakamsha_lagna: SpecialLagnaDetails


class UpagrahasResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    calculation_method: str
    karakamsha_lagna: SpecialLagnaDetails
    atmakaraka: str
    atmakaraka_key: str
    upagrahas: list[UpagrahaDetails]


class PlanetStatesResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    planet_states: list[PlanetStateDetails]


class ChartClassificationResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    classifications: ChartClassificationDetails


class KundliSummaryResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    ascendant: ZodiacPosition
    sun: ZodiacPosition
    moon: ZodiacPosition
    panchanga: PanchangaDetails
    birth_dasha_lord: str
    birth_dasha_balance_years: float
    present_yogas: list[YogaDetails]
    strongest_planets: list[PlanetStrengthDetails]
    weakest_planets: list[PlanetStrengthDetails]


class TransitResponse(BaseModel):
    chart_type: str
    julian_day: float
    ayanamsa: Ayanamsa
    ascendant: ZodiacPosition | None = None
    houses: list[House] | None = None
    planets: list[PlanetPosition]


class CompatibilityProfileDetails(BaseModel):
    moon_longitude: float
    moon_sign_index: int
    moon_nakshatra_index: int
    moon_sign: str
    moon_nakshatra: str


class KootaScoreDetails(BaseModel):
    key: str
    name: str
    score: float
    max_score: float
    factors: list[str]


class CompatibilityResponse(BaseModel):
    chart_type: str
    ayanamsa: Ayanamsa
    method: str
    profile_a: CompatibilityProfileDetails
    profile_b: CompatibilityProfileDetails
    total_score: float
    max_score: float
    verdict: str
    kootas: list[KootaScoreDetails]


class CompatibilitySummaryResponse(BaseModel):
    chart_type: str
    ayanamsa: Ayanamsa
    method: str
    total_score: float
    max_score: float
    verdict: str
    strengths: list[str]
    concerns: list[str]
    recommendation: str
    profile_a: CompatibilityProfileDetails
    profile_b: CompatibilityProfileDetails
