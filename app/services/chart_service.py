from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from app.core.constants import PLANETS, SIGNS
from app.engine.ashtakavarga import BhinnaAshtakavarga as EngineBhinnaAshtakavarga
from app.engine.ashtakavarga import SarvaAshtakavarga as EngineSarvaAshtakavarga
from app.engine.ashtakavarga import calculate_bhinna_ashtakavarga
from app.engine.ashtakavarga import calculate_sarva_ashtakavarga
from app.engine.ashtakavarga import summarize_ashtakavarga
from app.engine.astro_math import (
    degrees_in_sign,
    nakshatra_name,
    nakshatra_pada,
    normalize_degrees,
    sign_index,
    sign_name,
    whole_sign_house,
)
from app.engine.conditions import PlanetCondition, analyze_planet_condition
from app.engine.classifications import ChartClassification as EngineChartClassification
from app.engine.classifications import classify_chart
from app.engine.compatibility import CompatibilityProfile, CompatibilityResult
from app.engine.compatibility import calculate_ashtakoota
from app.engine.divisional_charts import chart_name, divisional_longitude, supported_chart_codes
from app.engine.ephemeris import SwissEphemeris
from app.engine.houses import HouseAnalysis as EngineHouseAnalysis
from app.engine.houses import analyze_houses
from app.engine.panchanga import Panchanga, calculate_panchanga
from app.engine.relationships import PlanetRelationships as EnginePlanetRelationships
from app.engine.relationships import analyze_relationships
from app.engine.special_lagnas import ArudhaPada as EngineArudhaPada
from app.engine.special_lagnas import JaiminiKaraka as EngineJaiminiKaraka
from app.engine.special_lagnas import SpecialLagna as EngineSpecialLagna
from app.engine.special_lagnas import calculate_arudha_lagna
from app.engine.special_lagnas import calculate_arudha_padas
from app.engine.special_lagnas import calculate_ghatika_lagna
from app.engine.special_lagnas import calculate_hora_lagna
from app.engine.special_lagnas import calculate_jaimini_karakas
from app.engine.special_lagnas import calculate_karakamsha_lagna
from app.engine.special_lagnas import calculate_upapada_lagna
from app.engine.special_lagnas import calculate_varnada_lagna
from app.engine.states import PlanetState as EnginePlanetState
from app.engine.states import calculate_planet_state
from app.engine.strengths import BhavBal as EngineBhavBal
from app.engine.strengths import CLASSICAL_STHAN_BAL_PLANETS
from app.engine.strengths import EXALTATION_LONGITUDES
from app.engine.strengths import PlanetStrength as EnginePlanetStrength
from app.engine.strengths import SthanBal as EngineSthanBal
from app.engine.strengths import calculate_bhav_bal
from app.engine.strengths import calculate_planet_strength
from app.engine.strengths import calculate_sthan_bal
from app.engine.strengths import drekkana_bala
from app.engine.strengths import is_ojayugma_match
from app.engine.strengths import kendradi_bala
from app.engine.strengths import ojayugma_bala
from app.engine.strengths import reference_saptavargaja_diagnostics
from app.engine.strengths import uchcha_bala
from app.engine.upagrahas import Upagraha as EngineUpagraha
from app.engine.upagrahas import calculate_upagrahas
from app.engine.vimshottari import VimshottariTimeline, calculate_vimshottari
from app.engine.vimshottari import active_vimshottari_period
from app.engine.yogas import YogaResult, detect_yogas
from app.models.chart import (
    AshtakavargaRequest,
    AshtakavargaSignPoints,
    AshtakavargaSummaryDetails,
    AshtakavargaSummaryResponse,
    ArudhaPadaDetails,
    BirthChartRequest,
    BirthChartResponse,
    ActiveVimshottariDasha,
    BalaRankingDetails,
    BalaRankingRequest,
    BalaRankingResponse,
    BalaSummaryRequest,
    BalaSummaryResponse,
    BhavBalDetails,
    BhavBalRequest,
    BhavBalResponse,
    BhinnaAshtakavargaDetails,
    BhinnaAshtakavargaResponse,
    ChartClassificationDetails,
    ChartClassificationRequest,
    ChartClassificationResponse,
    CompatibilityProfileDetails,
    CompatibilityRequest,
    CompatibilityResponse,
    CompatibilitySummaryRequest,
    CompatibilitySummaryResponse,
    ConditionsRequest,
    ConditionsResponse,
    CurrentVimshottariDashaRequest,
    CurrentVimshottariDashaResponse,
    CheshtaBalDetails,
    CheshtaBalResponse,
    DashaPeriod,
    DashaSubPeriod,
    DrekkanaBalDetails,
    DrekkanaBalResponse,
    DivisionalChart,
    DivisionalChartsRequest,
    DivisionalChartsResponse,
    DivisionalPlanetPosition,
    House,
    HouseClassificationDetails,
    KundliSummaryRequest,
    KundliSummaryResponse,
    KootaScoreDetails,
    KendradiBalDetails,
    KendradiBalResponse,
    HouseAnalysisDetails,
    HouseAnalysisRequest,
    HouseAnalysisResponse,
    JaiminiKarakaDetails,
    JaiminiKarakasRequest,
    JaiminiKarakasResponse,
    JaiminiPadasRequest,
    JaiminiPadasResponse,
    KalaBalDetails,
    KalaBalDiagnostics,
    KalaBalResponse,
    PanchangaDetails,
    PanchangaRequest,
    PanchangaResponse,
    OjayugmaBalDetails,
    OjayugmaBalResponse,
    OjayugmaPlacementDetails,
    PlanetAspectDetails,
    PlanetClassificationDetails,
    PlanetConjunctionDetails,
    PlanetPosition,
    PlanetConditionDetails,
    PlanetRelationshipsDetails,
    PlanetRelationshipsRequest,
    PlanetRelationshipsResponse,
    PlanetStrengthDetails,
    PlanetStrengthsRequest,
    PlanetStrengthsResponse,
    SaptavargajaDiagnosticsResponse,
    SaptavargajaPlanetDiagnostics,
    SthanBalDetails,
    SthanBalComparisonDetails,
    SthanBalComparisonRequest,
    SthanBalComparisonResponse,
    SthanBalRequest,
    SthanBalResponse,
    SarvaAshtakavargaDetails,
    SarvaAshtakavargaResponse,
    SpecialLagnaDetails,
    SpecialLagnasRequest,
    SpecialLagnasResponse,
    PlanetStateDetails,
    PlanetStatesRequest,
    PlanetStatesResponse,
    TransitRequest,
    TransitResponse,
    UchchaBalDetails,
    UchchaBalResponse,
    UpagrahaDetails,
    UpagrahasRequest,
    UpagrahasResponse,
    VimshottariDasha,
    VimshottariDashaRequest,
    VimshottariDashaResponse,
    YogaDetails,
    YogasRequest,
    YogasResponse,
    ZodiacPosition,
)


class ChartService:
    JHORA_NATONNATA_CORRECTION = 0.93
    JHORA_AYANA_FACTORS = {
        "sun": 1.00679,
        "moon": 0.55533,
        "mars": 0.50673,
        "mercury": 0.99317,
        "jupiter": 0.49717,
        "venus": 0.51665,
        "saturn": 0.55315,
    }
    JHORA_CHESHTA_DAILY_MOTION_FACTORS = {
        "mars": (21.361270629572, 29.394514299616),
        "mercury": (-22.623056957134, 59.989015552809),
        "jupiter": (-154.949197255523, 44.584848354347),
        "venus": (115.384600933167, -128.721805081809),
        "saturn": (-247.536736538541, 39.548335126703),
    }

    def __init__(self, ephemeris: SwissEphemeris | None = None) -> None:
        self.ephemeris = ephemeris or SwissEphemeris()

    def calculate_birth_chart(self, request: BirthChartRequest) -> BirthChartResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude = self.ephemeris.ascendant(
            julian_day,
            request.birth.latitude,
            request.birth.longitude,
        )

        planets = [
            self._planet_position(julian_day, planet_key, ascendant_longitude)
            for planet_key in PLANETS
            if planet_key != "ketu"
        ]
        rahu = next(planet for planet in planets if planet.key == "rahu")
        planets.append(self._ketu_position(rahu, ascendant_longitude))
        sun = next(planet for planet in planets if planet.key == "sun")
        moon = next(planet for planet in planets if planet.key == "moon")
        panchanga = calculate_panchanga(
            sun.position.longitude,
            moon.position.longitude,
            birth_dt,
        )
        vimshottari = calculate_vimshottari(moon.position.longitude, birth_dt)
        conditions = self._planet_conditions(planets, sun.position.longitude)
        yogas = self._detect_yogas(planets, ascendant_longitude)
        house_analysis = self._house_analysis(planets, ascendant_longitude)
        planet_relationships = self._planet_relationships(planets)
        planet_strengths = self._planet_strengths(
            planets,
            sun.position.longitude,
            ascendant_longitude,
            julian_day,
        )
        planet_states = self._planet_states(planets, sun.position.longitude)
        classifications = self._classifications(ascendant_longitude)

        return BirthChartResponse(
            chart_type="birth",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            house_system=request.settings.house_system,
            ascendant=self._zodiac_position(ascendant_longitude),
            houses=self._whole_sign_houses(ascendant_longitude),
            planets=planets,
            panchanga=self._panchanga_response(panchanga),
            conditions=conditions,
            yogas=yogas,
            house_analysis=house_analysis,
            planet_relationships=planet_relationships,
            planet_strengths=planet_strengths,
            planet_states=planet_states,
            classifications=classifications,
            divisional_charts=self._divisional_charts(
                ascendant_longitude,
                planets,
                supported_chart_codes(),
            ),
            vimshottari_dasha=self._vimshottari_response(vimshottari),
        )

    def calculate_panchanga(self, request: PanchangaRequest) -> PanchangaResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        sun = self.ephemeris.body_position(julian_day, "sun")
        moon = self.ephemeris.body_position(julian_day, "moon")
        panchanga = calculate_panchanga(sun.longitude, moon.longitude, birth_dt)

        return PanchangaResponse(
            chart_type="panchanga",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            sun=self._zodiac_position(sun.longitude),
            moon=self._zodiac_position(moon.longitude),
            panchanga=self._panchanga_response(panchanga),
        )

    def analyze_conditions(self, request: ConditionsRequest) -> ConditionsResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude = self.ephemeris.ascendant(
            julian_day,
            request.birth.latitude,
            request.birth.longitude,
        )
        planets = [
            self._planet_position(julian_day, planet_key, ascendant_longitude)
            for planet_key in PLANETS
            if planet_key != "ketu"
        ]
        rahu = next(planet for planet in planets if planet.key == "rahu")
        planets.append(self._ketu_position(rahu, ascendant_longitude))
        sun = next(planet for planet in planets if planet.key == "sun")

        return ConditionsResponse(
            chart_type="conditions",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            conditions=self._planet_conditions(planets, sun.position.longitude),
        )

    def detect_yogas(self, request: YogasRequest) -> YogasResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude = self.ephemeris.ascendant(
            julian_day,
            request.birth.latitude,
            request.birth.longitude,
        )
        planets = [
            self._planet_position(julian_day, planet_key, ascendant_longitude)
            for planet_key in PLANETS
            if planet_key != "ketu"
        ]
        rahu = next(planet for planet in planets if planet.key == "rahu")
        planets.append(self._ketu_position(rahu, ascendant_longitude))

        return YogasResponse(
            chart_type="yogas",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            yogas=self._detect_yogas(planets, ascendant_longitude),
        )

    def calculate_vimshottari_dasha(
        self,
        request: VimshottariDashaRequest,
    ) -> VimshottariDashaResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        moon = self.ephemeris.body_position(julian_day, "moon")
        vimshottari = calculate_vimshottari(moon.longitude, birth_dt)

        return VimshottariDashaResponse(
            chart_type="vimshottari_dasha",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            moon=self._zodiac_position(moon.longitude),
            vimshottari_dasha=self._vimshottari_response(vimshottari),
        )

    def calculate_current_vimshottari_dasha(
        self,
        request: CurrentVimshottariDashaRequest,
    ) -> CurrentVimshottariDashaResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        target_dt = datetime.combine(request.target.date, request.target.time).replace(
            tzinfo=ZoneInfo(request.target.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        moon = self.ephemeris.body_position(julian_day, "moon")
        timeline = calculate_vimshottari(moon.longitude, birth_dt)
        active_dasha = active_vimshottari_period(timeline, target_dt)

        return CurrentVimshottariDashaResponse(
            chart_type="current_vimshottari_dasha",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            moon=self._zodiac_position(moon.longitude),
            active_dasha=self._active_vimshottari_response(active_dasha),
        )

    def calculate_divisional_charts(
        self,
        request: DivisionalChartsRequest,
    ) -> DivisionalChartsResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude = self.ephemeris.ascendant(
            julian_day,
            request.birth.latitude,
            request.birth.longitude,
        )
        planets = [
            self._planet_position(julian_day, planet_key, ascendant_longitude)
            for planet_key in PLANETS
            if planet_key != "ketu"
        ]
        rahu = next(planet for planet in planets if planet.key == "rahu")
        planets.append(self._ketu_position(rahu, ascendant_longitude))

        return DivisionalChartsResponse(
            chart_type="divisional_charts",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            divisional_charts=self._divisional_charts(
                ascendant_longitude,
                planets,
                request.charts,
            ),
        )

    def analyze_houses(self, request: HouseAnalysisRequest) -> HouseAnalysisResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude = self.ephemeris.ascendant(
            julian_day,
            request.birth.latitude,
            request.birth.longitude,
        )
        planets = [
            self._planet_position(julian_day, planet_key, ascendant_longitude)
            for planet_key in PLANETS
            if planet_key != "ketu"
        ]
        rahu = next(planet for planet in planets if planet.key == "rahu")
        planets.append(self._ketu_position(rahu, ascendant_longitude))

        return HouseAnalysisResponse(
            chart_type="house_analysis",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            house_analysis=self._house_analysis(planets, ascendant_longitude),
        )

    def analyze_relationships(
        self,
        request: PlanetRelationshipsRequest,
    ) -> PlanetRelationshipsResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude = self.ephemeris.ascendant(
            julian_day,
            request.birth.latitude,
            request.birth.longitude,
        )
        planets = [
            self._planet_position(julian_day, planet_key, ascendant_longitude)
            for planet_key in PLANETS
            if planet_key != "ketu"
        ]
        rahu = next(planet for planet in planets if planet.key == "rahu")
        planets.append(self._ketu_position(rahu, ascendant_longitude))

        return PlanetRelationshipsResponse(
            chart_type="planet_relationships",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            planet_relationships=self._planet_relationships(planets),
        )

    def calculate_planet_strengths(
        self,
        request: PlanetStrengthsRequest,
    ) -> PlanetStrengthsResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude = self.ephemeris.ascendant(
            julian_day,
            request.birth.latitude,
            request.birth.longitude,
        )
        planets = [
            self._planet_position(julian_day, planet_key, ascendant_longitude)
            for planet_key in PLANETS
            if planet_key != "ketu"
        ]
        rahu = next(planet for planet in planets if planet.key == "rahu")
        planets.append(self._ketu_position(rahu, ascendant_longitude))
        sun = next(planet for planet in planets if planet.key == "sun")

        return PlanetStrengthsResponse(
            chart_type="planet_strengths",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            scoring_method="shadbala_component_virupa_v1",
            planet_strengths=self._planet_strengths(
                planets,
                sun.position.longitude,
                ascendant_longitude,
                julian_day,
            ),
        )

    def calculate_sthan_bal(self, request: SthanBalRequest) -> SthanBalResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        _, planets, _ = self._chart_positions(julian_day, request.birth)

        return SthanBalResponse(
            chart_type="sthan_bal",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            scoring_method="component_sum_uchcha_reference_saptavargaja_oja_kendra_drekkana_v1",
            sthan_bal=self._sthan_bal_from_component_apis(planets),
        )

    def calculate_uchcha_bal(self, request: SthanBalRequest) -> UchchaBalResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        _, planets, _ = self._chart_positions(julian_day, request.birth)

        return UchchaBalResponse(
            chart_type="uchcha_bal",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            scoring_method="degree_exact_distance_from_debilitation_v1",
            uchcha_bal=[
                self._uchcha_bal_response(planet)
                for planet in planets
                if planet.key in CLASSICAL_STHAN_BAL_PLANETS
            ],
        )

    def calculate_ojayugma_bal(self, request: SthanBalRequest) -> OjayugmaBalResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        _, planets, _ = self._chart_positions(julian_day, request.birth)

        return OjayugmaBalResponse(
            chart_type="ojayugma_bal",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            scoring_method="rasi_navamsa_odd_even_match_v1",
            ojayugma_bal=[
                self._ojayugma_bal_response(planet)
                for planet in planets
                if planet.key in CLASSICAL_STHAN_BAL_PLANETS
            ],
        )

    def calculate_kendradi_bal(self, request: SthanBalRequest) -> KendradiBalResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        _, planets, _ = self._chart_positions(julian_day, request.birth)

        return KendradiBalResponse(
            chart_type="kendradi_bal",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            scoring_method="kendra_panaphara_apoklima_house_position_v1",
            kendradi_bal=[
                self._kendradi_bal_response(planet)
                for planet in planets
                if planet.key in CLASSICAL_STHAN_BAL_PLANETS
            ],
        )

    def calculate_drekkana_bal(self, request: SthanBalRequest) -> DrekkanaBalResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        _, planets, _ = self._chart_positions(julian_day, request.birth)

        return DrekkanaBalResponse(
            chart_type="drekkana_bal",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            scoring_method="degree_in_sign_planet_type_drekkana_match_v1",
            drekkana_bal=[
                self._drekkana_bal_response(planet)
                for planet in planets
                if planet.key in CLASSICAL_STHAN_BAL_PLANETS
            ],
        )

    def calculate_kala_bal(self, request: SthanBalRequest) -> KalaBalResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        _, planets, _ = self._chart_positions(julian_day, request.birth)
        sun = next(planet for planet in planets if planet.key == "sun")
        moon = next(planet for planet in planets if planet.key == "moon")
        start_jd, end_jd, is_daytime, period_start = self._sunrise_sunset_period(
            birth_dt,
            julian_day,
            request.birth.latitude,
            request.birth.longitude,
        )
        hora_lord = self._hora_lord(julian_day, start_jd, period_start)
        abda_lord = self._abda_lord(birth_dt)
        maasa_lord = self._maasa_lord(birth_dt)
        vaara_lord = self._weekday_lord(birth_dt)

        return KalaBalResponse(
            chart_type="kala_bal",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            scoring_method="jhora_calibrated_kala_bala_components_v1",
            diagnostics=KalaBalDiagnostics(
                abda_lord_key=abda_lord,
                abda_lord=PLANETS[abda_lord],
                maasa_lord_key=maasa_lord,
                maasa_lord=PLANETS[maasa_lord],
                vaara_lord_key=vaara_lord,
                vaara_lord=PLANETS[vaara_lord],
                hora_lord_key=hora_lord,
                hora_lord=PLANETS[hora_lord],
                is_daytime=is_daytime,
            ),
            kala_bal=[
                self._kala_bal_response(
                    planet,
                    sun.position.longitude,
                    moon.position.longitude,
                    start_jd,
                    end_jd,
                    julian_day,
                    is_daytime,
                    birth_dt,
                    request.birth.longitude,
                    hora_lord,
                    abda_lord,
                    maasa_lord,
                )
                for planet in planets
                if planet.key in CLASSICAL_STHAN_BAL_PLANETS
            ],
        )

    def calculate_cheshta_bal(self, request: SthanBalRequest) -> CheshtaBalResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        _, planets, sun = self._chart_positions(julian_day, request.birth)

        return CheshtaBalResponse(
            chart_type="cheshta_bal",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            scoring_method="jhora_oriented_cheshta_bala_diagnostics_v1",
            cheshta_bal=[
                self._cheshta_bal_response(planet, sun.position.longitude, julian_day)
                for planet in planets
                if planet.key in CLASSICAL_STHAN_BAL_PLANETS
            ],
        )

    def calculate_saptavargaja_diagnostics(
        self,
        request: SthanBalRequest,
    ) -> SaptavargajaDiagnosticsResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        _, planets, sun = self._chart_positions(julian_day, request.birth)
        sthan_bal = self._sthan_bal(planets, sun.position.longitude)

        return SaptavargajaDiagnosticsResponse(
            chart_type="saptavargaja_diagnostics",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            scoring_method="saptavargaja_varga_dignity_diagnostics_v1",
            saptavargaja_diagnostics=[
                SaptavargajaPlanetDiagnostics(
                    planet_key=value.planet_key,
                    planet=value.planet,
                    total_virupa=value.components["saptavargaja_bala"],
                    total_rupa=round(value.components["saptavargaja_bala"] / 60, 2),
                    diagnostics=value.saptavargaja_diagnostics,
                )
                for value in sthan_bal
            ],
        )

    def calculate_saptavargaja_bal(self, request: SthanBalRequest) -> SaptavargajaDiagnosticsResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        _, planets, _ = self._chart_positions(julian_day, request.birth)
        planet_signs = {
            planet.key: sign_index(planet.position.longitude)
            for planet in planets
            if planet.key in CLASSICAL_STHAN_BAL_PLANETS
        }

        saptavargaja_bal: list[SaptavargajaPlanetDiagnostics] = []
        for planet in planets:
            if planet.key not in CLASSICAL_STHAN_BAL_PLANETS:
                continue
            diagnostics = reference_saptavargaja_diagnostics(
                planet.key,
                planet.position.longitude,
                planet_signs,
            )
            total_virupa = round(sum(item.contribution for item in diagnostics), 2)
            saptavargaja_bal.append(
                SaptavargajaPlanetDiagnostics(
                    planet_key=planet.key,
                    planet=PLANETS[planet.key],
                    total_virupa=total_virupa,
                    total_rupa=round(total_virupa / 60.0, 2),
                    diagnostics=[diagnostic.__dict__ for diagnostic in diagnostics],
                )
            )

        return SaptavargajaDiagnosticsResponse(
            chart_type="saptavargaja_bal",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            scoring_method="reference_saptavargaja_points_exalted_60_v1",
            saptavargaja_diagnostics=saptavargaja_bal,
        )

    def compare_sthan_bal(
        self,
        request: SthanBalComparisonRequest,
    ) -> SthanBalComparisonResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        _, planets, sun = self._chart_positions(julian_day, request.birth)
        sthan_bal = self._sthan_bal(planets, sun.position.longitude)

        comparisons: list[SthanBalComparisonDetails] = []
        for value in sthan_bal:
            expected = request.expected_virupa.get(value.planet_key)
            if expected is None:
                continue
            calculated_saptavargaja = value.components["saptavargaja_bala"]
            non_saptavargaja = round(value.virupa - calculated_saptavargaja, 2)
            required_saptavargaja = round(expected - non_saptavargaja, 2)
            expected_components = request.expected_components.get(value.planet_key, {})
            comparisons.append(
                SthanBalComparisonDetails(
                    planet_key=value.planet_key,
                    planet=value.planet,
                    expected_virupa=round(expected, 2),
                    calculated_virupa=value.virupa,
                    delta_virupa=round(expected - value.virupa, 2),
                    calculated_saptavargaja_virupa=calculated_saptavargaja,
                    required_saptavargaja_virupa=required_saptavargaja,
                    saptavargaja_delta_virupa=round(
                        required_saptavargaja - calculated_saptavargaja,
                        2,
                    ),
                    non_saptavargaja_virupa=non_saptavargaja,
                    component_deltas={
                        component: round(expected_value - value.components[component], 2)
                        for component, expected_value in expected_components.items()
                        if component in value.components
                    },
                    diagnostics=value.saptavargaja_diagnostics,
                )
            )

        return SthanBalComparisonResponse(
            chart_type="sthan_bal_comparison",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            scoring_method="jhora_expected_sthan_bal_component_gap_v1",
            comparisons=comparisons,
        )

    def calculate_bhav_bal(self, request: BhavBalRequest) -> BhavBalResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude, planets, _ = self._chart_positions(julian_day, request.birth)

        return BhavBalResponse(
            chart_type="bhav_bal",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            scoring_method="heuristic_bhav_bal_v1",
            bhav_bal=self._bhav_bal(planets, ascendant_longitude, julian_day),
        )

    def calculate_bala_summary(self, request: BalaSummaryRequest) -> BalaSummaryResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude, planets, sun = self._chart_positions(julian_day, request.birth)

        return BalaSummaryResponse(
            chart_type="bala_summary",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            scoring_method="virupa_sthan_bala_with_heuristic_bhav_planet_bala_v1",
            sthan_bal=self._sthan_bal(planets, sun.position.longitude),
            bhav_bal=self._bhav_bal(planets, ascendant_longitude, julian_day),
            planet_bal=self._planet_strengths(
                planets,
                sun.position.longitude,
                ascendant_longitude,
                julian_day,
            ),
        )

    def calculate_bala_ranking(self, request: BalaRankingRequest) -> BalaRankingResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude, planets, sun = self._chart_positions(julian_day, request.birth)
        planet_bal = self._planet_strengths(planets, sun.position.longitude, ascendant_longitude, julian_day)
        sthan_bal = self._sthan_bal(planets, sun.position.longitude)
        bhav_bal = self._bhav_bal(planets, ascendant_longitude, julian_day)

        return BalaRankingResponse(
            chart_type="bala_ranking",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            scoring_method="normalized_planet_sthan_bhav_aggregate_v2",
            rankings=self._bala_rankings(planets, planet_bal, sthan_bal, bhav_bal),
        )

    def calculate_bhinna_ashtakavarga(
        self,
        request: AshtakavargaRequest,
    ) -> BhinnaAshtakavargaResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude, planets, _ = self._chart_positions(julian_day, request.birth)
        bhinna = self._bhinna_ashtakavarga(planets, ascendant_longitude)

        return BhinnaAshtakavargaResponse(
            chart_type="bhinna_ashtakavarga",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            scoring_method="preliminary_validated_total_ashtakavarga_v2",
            bhinna_ashtakavarga=[
                self._bhinna_ashtakavarga_response(value, ascendant_longitude)
                for value in bhinna
            ],
        )

    def calculate_sarva_ashtakavarga(
        self,
        request: AshtakavargaRequest,
    ) -> SarvaAshtakavargaResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude, planets, _ = self._chart_positions(julian_day, request.birth)
        bhinna = self._bhinna_ashtakavarga(planets, ascendant_longitude)
        sarva = calculate_sarva_ashtakavarga(bhinna)

        return SarvaAshtakavargaResponse(
            chart_type="sarva_ashtakavarga",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            scoring_method="preliminary_validated_total_ashtakavarga_v2",
            sarva_ashtakavarga=self._sarva_ashtakavarga_response(
                sarva,
                ascendant_longitude,
            ),
        )

    def calculate_ashtakavarga_summary(
        self,
        request: AshtakavargaRequest,
    ) -> AshtakavargaSummaryResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude, planets, _ = self._chart_positions(julian_day, request.birth)
        bhinna = self._bhinna_ashtakavarga(planets, ascendant_longitude)
        sarva = calculate_sarva_ashtakavarga(bhinna)
        summary = summarize_ashtakavarga(sarva.points)

        return AshtakavargaSummaryResponse(
            chart_type="ashtakavarga_summary",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            scoring_method="preliminary_validated_total_ashtakavarga_v2",
            bhinna_ashtakavarga=[
                self._bhinna_ashtakavarga_response(value, ascendant_longitude)
                for value in bhinna
            ],
            sarva_ashtakavarga=self._sarva_ashtakavarga_response(
                sarva,
                ascendant_longitude,
            ),
            summary=AshtakavargaSummaryDetails(
                strongest_houses=summary.strongest_houses,
                weakest_houses=summary.weakest_houses,
                transit_supportive_houses=summary.transit_supportive_houses,
                transit_sensitive_houses=summary.transit_sensitive_houses,
                factors=summary.factors,
            ),
        )

    def calculate_special_lagnas(self, request: SpecialLagnasRequest) -> SpecialLagnasResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude, planets, _ = self._chart_positions(julian_day, request.birth)
        ascendant_sign = sign_index(ascendant_longitude)
        planet_signs = {planet.key: sign_index(planet.position.longitude) for planet in planets}
        planet_longitudes = {planet.key: planet.position.longitude for planet in planets}
        karakamsha, atmakaraka_key = calculate_karakamsha_lagna(
            ascendant_sign,
            planet_longitudes,
        )
        hora = calculate_hora_lagna(birth_dt, ascendant_longitude)
        lagnas = [
            calculate_arudha_lagna(ascendant_sign, planet_signs),
            calculate_upapada_lagna(ascendant_sign, planet_signs),
            karakamsha,
            calculate_varnada_lagna(ascendant_sign, hora.sign_index),
            hora,
            calculate_ghatika_lagna(birth_dt, ascendant_longitude),
        ]

        return SpecialLagnasResponse(
            chart_type="special_lagnas",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            calculation_method="jaimini_and_preliminary_time_lagnas_v1",
            atmakaraka=PLANETS[atmakaraka_key],
            atmakaraka_key=atmakaraka_key,
            lagnas=[self._special_lagna_response(value) for value in lagnas],
        )

    def calculate_jaimini_padas(self, request: JaiminiPadasRequest) -> JaiminiPadasResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude, planets, _ = self._chart_positions(julian_day, request.birth)
        ascendant_sign = sign_index(ascendant_longitude)
        planet_signs = {planet.key: sign_index(planet.position.longitude) for planet in planets}
        padas = calculate_arudha_padas(ascendant_sign, planet_signs)
        responses = [self._arudha_pada_response(value) for value in padas]

        return JaiminiPadasResponse(
            chart_type="jaimini_padas",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            calculation_method="jaimini_arudha_padas_a1_to_a12_v1",
            arudha_lagna=responses[0],
            upapada_lagna=responses[11],
            padas=responses,
        )

    def calculate_jaimini_karakas(
        self,
        request: JaiminiKarakasRequest,
    ) -> JaiminiKarakasResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude, planets, _ = self._chart_positions(julian_day, request.birth)
        ascendant_sign = sign_index(ascendant_longitude)
        planet_longitudes = {planet.key: planet.position.longitude for planet in planets}
        karakamsha, _ = calculate_karakamsha_lagna(ascendant_sign, planet_longitudes)

        return JaiminiKarakasResponse(
            chart_type="jaimini_karakas",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            calculation_method="seven_karaka_degree_in_sign_v1",
            karakas=[
                self._jaimini_karaka_response(value)
                for value in calculate_jaimini_karakas(planet_longitudes)
            ],
            karakamsha_lagna=self._special_lagna_response(karakamsha),
        )

    def calculate_upagrahas(self, request: UpagrahasRequest) -> UpagrahasResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude, planets, sun = self._chart_positions(julian_day, request.birth)
        ascendant_sign = sign_index(ascendant_longitude)
        planet_longitudes = {planet.key: planet.position.longitude for planet in planets}
        karakamsha, atmakaraka_key = calculate_karakamsha_lagna(
            ascendant_sign,
            planet_longitudes,
        )

        return UpagrahasResponse(
            chart_type="upagrahas",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            calculation_method="solar_offsets_and_preliminary_segment_upagrahas_v1",
            karakamsha_lagna=self._special_lagna_response(karakamsha),
            atmakaraka=PLANETS[atmakaraka_key],
            atmakaraka_key=atmakaraka_key,
            upagrahas=[
                self._upagraha_response(value)
                for value in calculate_upagrahas(
                    birth_dt,
                    ascendant_longitude,
                    sun.position.longitude,
                    self._upagraha_segment_longitudes(
                        birth_dt,
                        julian_day,
                        request.birth.latitude,
                        request.birth.longitude,
                    ),
                )
            ],
        )

    def calculate_planet_states(
        self,
        request: PlanetStatesRequest,
    ) -> PlanetStatesResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude = self.ephemeris.ascendant(
            julian_day,
            request.birth.latitude,
            request.birth.longitude,
        )
        planets = [
            self._planet_position(julian_day, planet_key, ascendant_longitude)
            for planet_key in PLANETS
            if planet_key != "ketu"
        ]
        rahu = next(planet for planet in planets if planet.key == "rahu")
        planets.append(self._ketu_position(rahu, ascendant_longitude))
        sun = next(planet for planet in planets if planet.key == "sun")

        return PlanetStatesResponse(
            chart_type="planet_states",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            planet_states=self._planet_states(planets, sun.position.longitude),
        )

    def classify_chart(
        self,
        request: ChartClassificationRequest,
    ) -> ChartClassificationResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude = self.ephemeris.ascendant(
            julian_day,
            request.birth.latitude,
            request.birth.longitude,
        )

        return ChartClassificationResponse(
            chart_type="classifications",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            classifications=self._classifications(ascendant_longitude),
        )

    def summarize_kundli(self, request: KundliSummaryRequest) -> KundliSummaryResponse:
        birth_dt = datetime.combine(request.birth.date, request.birth.time).replace(
            tzinfo=ZoneInfo(request.birth.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(birth_dt)
        ascendant_longitude = self.ephemeris.ascendant(
            julian_day,
            request.birth.latitude,
            request.birth.longitude,
        )
        planets = [
            self._planet_position(julian_day, planet_key, ascendant_longitude)
            for planet_key in PLANETS
            if planet_key != "ketu"
        ]
        rahu = next(planet for planet in planets if planet.key == "rahu")
        planets.append(self._ketu_position(rahu, ascendant_longitude))
        sun = next(planet for planet in planets if planet.key == "sun")
        moon = next(planet for planet in planets if planet.key == "moon")
        panchanga = calculate_panchanga(
            sun.position.longitude,
            moon.position.longitude,
            birth_dt,
        )
        vimshottari = calculate_vimshottari(moon.position.longitude, birth_dt)
        yogas = [yoga for yoga in self._detect_yogas(planets, ascendant_longitude) if yoga.is_present]
        strengths = self._planet_strengths(planets, sun.position.longitude, ascendant_longitude, julian_day)

        return KundliSummaryResponse(
            chart_type="kundli_summary",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            ascendant=self._zodiac_position(ascendant_longitude),
            sun=sun.position,
            moon=moon.position,
            panchanga=self._panchanga_response(panchanga),
            birth_dasha_lord=vimshottari.birth_dasha_lord,
            birth_dasha_balance_years=vimshottari.balance_years,
            present_yogas=yogas,
            strongest_planets=sorted(strengths, key=lambda item: item.score, reverse=True)[:3],
            weakest_planets=sorted(strengths, key=lambda item: item.score)[:3],
        )

    def calculate_transit_snapshot(self, request: TransitRequest) -> TransitResponse:
        transit_dt = datetime.combine(request.transit.date, request.transit.time).replace(
            tzinfo=ZoneInfo(request.transit.timezone)
        )
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        julian_day = self.ephemeris.julian_day(transit_dt)
        has_location = request.transit.latitude is not None and request.transit.longitude is not None
        ascendant_longitude = (
            self.ephemeris.ascendant(
                julian_day,
                request.transit.latitude,
                request.transit.longitude,
            )
            if has_location
            else 0.0
        )
        planets = [
            self._planet_position(julian_day, planet_key, ascendant_longitude)
            for planet_key in PLANETS
            if planet_key != "ketu"
        ]
        rahu = next(planet for planet in planets if planet.key == "rahu")
        planets.append(self._ketu_position(rahu, ascendant_longitude))

        return TransitResponse(
            chart_type="transit_snapshot",
            julian_day=julian_day,
            ayanamsa=request.settings.ayanamsa,
            ascendant=self._zodiac_position(ascendant_longitude) if has_location else None,
            houses=self._whole_sign_houses(ascendant_longitude) if has_location else None,
            planets=planets,
        )

    def calculate_compatibility(self, request: CompatibilityRequest) -> CompatibilityResponse:
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        profile_a = self._compatibility_profile(request.profile_a)
        profile_b = self._compatibility_profile(request.profile_b)
        result = calculate_ashtakoota(profile_a, profile_b)
        return self._compatibility_response(result, request.settings.ayanamsa)

    def summarize_compatibility(
        self,
        request: CompatibilitySummaryRequest,
    ) -> CompatibilitySummaryResponse:
        self.ephemeris.set_ayanamsa(request.settings.ayanamsa.value)
        profile_a = self._compatibility_profile(request.profile_a)
        profile_b = self._compatibility_profile(request.profile_b)
        result = calculate_ashtakoota(profile_a, profile_b)
        strengths = [
            f"{koota.name}: {koota.score:g}/{koota.max_score:g}"
            for koota in result.kootas
            if koota.score >= koota.max_score * 0.75
        ]
        concerns = [
            f"{koota.name}: {koota.score:g}/{koota.max_score:g}"
            for koota in result.kootas
            if koota.score <= koota.max_score * 0.35
        ]
        return CompatibilitySummaryResponse(
            chart_type="compatibility_summary",
            ayanamsa=request.settings.ayanamsa,
            method="preliminary_ashtakoota_summary_v1",
            total_score=result.total_score,
            max_score=result.max_score,
            verdict=result.verdict,
            strengths=strengths,
            concerns=concerns,
            recommendation=self._compatibility_recommendation(result.verdict),
            profile_a=self._compatibility_profile_response(result.profile_a),
            profile_b=self._compatibility_profile_response(result.profile_b),
        )

    def _planet_position(
        self,
        julian_day: float,
        planet_key: str,
        ascendant_longitude: float,
    ) -> PlanetPosition:
        body = self.ephemeris.body_position(julian_day, planet_key)
        return PlanetPosition(
            key=planet_key,
            name=PLANETS[planet_key],
            position=self._zodiac_position(body.longitude),
            house=whole_sign_house(body.longitude, ascendant_longitude),
            latitude=body.latitude,
            speed_longitude=body.speed_longitude,
            is_retrograde=body.is_retrograde,
        )

    def _chart_positions(self, julian_day: float, birth) -> tuple[float, list[PlanetPosition], PlanetPosition]:
        ascendant_longitude = self.ephemeris.ascendant(
            julian_day,
            birth.latitude,
            birth.longitude,
        )
        planets = [
            self._planet_position(julian_day, planet_key, ascendant_longitude)
            for planet_key in PLANETS
            if planet_key != "ketu"
        ]
        rahu = next(planet for planet in planets if planet.key == "rahu")
        planets.append(self._ketu_position(rahu, ascendant_longitude))
        sun = next(planet for planet in planets if planet.key == "sun")
        return ascendant_longitude, planets, sun

    def _ketu_position(self, rahu: PlanetPosition, ascendant_longitude: float) -> PlanetPosition:
        ketu_longitude = normalize_degrees(rahu.position.longitude + 180.0)
        return PlanetPosition(
            key="ketu",
            name=PLANETS["ketu"],
            position=self._zodiac_position(ketu_longitude),
            house=whole_sign_house(ketu_longitude, ascendant_longitude),
            latitude=-rahu.latitude,
            speed_longitude=rahu.speed_longitude,
            is_retrograde=rahu.is_retrograde,
        )

    def _zodiac_position(self, longitude: float) -> ZodiacPosition:
        return ZodiacPosition(
            longitude=longitude,
            sign=sign_name(longitude),
            degrees_in_sign=degrees_in_sign(longitude),
            nakshatra=nakshatra_name(longitude),
            pada=nakshatra_pada(longitude),
        )

    def _compatibility_profile(self, birth) -> CompatibilityProfile:
        birth_dt = datetime.combine(birth.date, birth.time).replace(tzinfo=ZoneInfo(birth.timezone))
        julian_day = self.ephemeris.julian_day(birth_dt)
        moon = self.ephemeris.body_position(julian_day, "moon")
        moon_sign_index = sign_index(moon.longitude)
        moon_nakshatra_index = int(normalize_degrees(moon.longitude) // (360.0 / 27.0))
        return CompatibilityProfile(
            moon_longitude=moon.longitude,
            moon_sign_index=moon_sign_index,
            moon_nakshatra_index=moon_nakshatra_index,
            moon_sign=SIGNS[moon_sign_index],
            moon_nakshatra=nakshatra_name(moon.longitude),
        )

    def _compatibility_response(
        self,
        result: CompatibilityResult,
        ayanamsa,
    ) -> CompatibilityResponse:
        return CompatibilityResponse(
            chart_type="compatibility",
            ayanamsa=ayanamsa,
            method="preliminary_ashtakoota_v1",
            profile_a=self._compatibility_profile_response(result.profile_a),
            profile_b=self._compatibility_profile_response(result.profile_b),
            total_score=result.total_score,
            max_score=result.max_score,
            verdict=result.verdict,
            kootas=[
                KootaScoreDetails(
                    key=koota.key,
                    name=koota.name,
                    score=koota.score,
                    max_score=koota.max_score,
                    factors=koota.factors,
                )
                for koota in result.kootas
            ],
        )

    def _compatibility_profile_response(
        self,
        profile: CompatibilityProfile,
    ) -> CompatibilityProfileDetails:
        return CompatibilityProfileDetails(
            moon_longitude=profile.moon_longitude,
            moon_sign_index=profile.moon_sign_index,
            moon_nakshatra_index=profile.moon_nakshatra_index,
            moon_sign=profile.moon_sign,
            moon_nakshatra=profile.moon_nakshatra,
        )

    def _compatibility_recommendation(self, verdict: str) -> str:
        if verdict == "strong":
            return "Compatibility indicators are strong in this preliminary Ashtakoota analysis."
        if verdict == "acceptable":
            return "Compatibility indicators are acceptable; review low-scoring kootas carefully."
        return "Compatibility indicators are challenging; professional review is recommended."

    def _whole_sign_houses(self, ascendant_longitude: float) -> list[House]:
        asc_sign_index = sign_index(ascendant_longitude)
        return [
            House(
                number=house_number,
                sign=SIGNS[(asc_sign_index + house_number - 1) % 12],
                sign_index=(asc_sign_index + house_number - 1) % 12,
            )
            for house_number in range(1, 13)
        ]

    def _divisional_charts(
        self,
        ascendant_longitude: float,
        planets: list[PlanetPosition],
        chart_codes: list[str],
    ) -> list[DivisionalChart]:
        return [
            self._divisional_chart(ascendant_longitude, planets, chart_code)
            for chart_code in chart_codes
        ]

    def _divisional_chart(
        self,
        ascendant_longitude: float,
        planets: list[PlanetPosition],
        chart_code: str,
    ) -> DivisionalChart:
        normalized_code = chart_code.upper()
        return DivisionalChart(
            code=normalized_code,
            name=chart_name(normalized_code),
            ascendant=self._zodiac_position(
                divisional_longitude(ascendant_longitude, normalized_code)
            ),
            planets=[
                DivisionalPlanetPosition(
                    key=planet.key,
                    name=planet.name,
                    position=self._zodiac_position(
                        divisional_longitude(planet.position.longitude, normalized_code)
                    ),
                )
                for planet in planets
            ],
        )

    def _vimshottari_response(self, vimshottari: VimshottariTimeline) -> VimshottariDasha:
        return VimshottariDasha(
            moon_nakshatra=vimshottari.moon_nakshatra,
            moon_nakshatra_index=vimshottari.moon_nakshatra_index,
            birth_dasha_lord_key=vimshottari.birth_dasha_lord_key,
            birth_dasha_lord=vimshottari.birth_dasha_lord,
            balance_years=vimshottari.balance_years,
            mahadashas=[
                DashaPeriod(
                    lord_key=period.lord_key,
                    lord=period.lord,
                    start=period.start.isoformat(),
                    end=period.end.isoformat(),
                    duration_years=period.duration_years,
                    antardashas=[
                        DashaSubPeriod(
                            lord_key=antardasha.lord_key,
                            lord=antardasha.lord,
                            start=antardasha.start.isoformat(),
                            end=antardasha.end.isoformat(),
                            duration_years=antardasha.duration_years,
                            pratyantardashas=[
                                DashaSubPeriod(
                                    lord_key=pratyantardasha.lord_key,
                                    lord=pratyantardasha.lord,
                                    start=pratyantardasha.start.isoformat(),
                                    end=pratyantardasha.end.isoformat(),
                                    duration_years=pratyantardasha.duration_years,
                                )
                                for pratyantardasha in antardasha.pratyantardashas or []
                            ],
                        )
                        for antardasha in period.antardashas
                    ],
                )
                for period in vimshottari.mahadashas
            ],
        )

    def _active_vimshottari_response(self, active_dasha) -> ActiveVimshottariDasha:
        return ActiveVimshottariDasha(
            mahadasha=self._dasha_sub_period_response(active_dasha.mahadasha),
            antardasha=self._dasha_sub_period_response(active_dasha.antardasha),
            pratyantardasha=self._dasha_sub_period_response(active_dasha.pratyantardasha),
        )

    def _dasha_sub_period_response(self, period) -> DashaSubPeriod:
        return DashaSubPeriod(
            lord_key=period.lord_key,
            lord=period.lord,
            start=period.start.isoformat(),
            end=period.end.isoformat(),
            duration_years=period.duration_years,
        )

    def _panchanga_response(self, panchanga: Panchanga) -> PanchangaDetails:
        return PanchangaDetails(
            tithi_index=panchanga.tithi_index,
            tithi=panchanga.tithi,
            paksha=panchanga.paksha,
            tithi_elapsed_percentage=panchanga.tithi_elapsed_percentage,
            tithi_remaining_percentage=panchanga.tithi_remaining_percentage,
            vara=panchanga.vara,
            nakshatra_index=panchanga.nakshatra_index,
            nakshatra=panchanga.nakshatra,
            pada=panchanga.pada,
            yoga_index=panchanga.yoga_index,
            yoga=panchanga.yoga,
            karana_index=panchanga.karana_index,
            karana=panchanga.karana,
        )

    def _planet_conditions(
        self,
        planets: list[PlanetPosition],
        sun_longitude: float,
    ) -> list[PlanetConditionDetails]:
        return [
            self._planet_condition_response(
                analyze_planet_condition(
                    planet.key,
                    planet.position.longitude,
                    sun_longitude,
                )
            )
            for planet in planets
        ]

    def _planet_condition_response(
        self,
        condition: PlanetCondition,
    ) -> PlanetConditionDetails:
        return PlanetConditionDetails(
            planet_key=condition.planet_key,
            planet=PLANETS[condition.planet_key],
            dignity=condition.dignity,
            is_exalted=condition.is_exalted,
            is_debilitated=condition.is_debilitated,
            is_own_sign=condition.is_own_sign,
            is_moolatrikona=condition.is_moolatrikona,
            is_combust=condition.is_combust,
            combustion_distance=condition.combustion_distance,
            aspects=condition.aspects,
        )

    def _detect_yogas(
        self,
        planets: list[PlanetPosition],
        ascendant_longitude: float,
    ) -> list[YogaDetails]:
        planet_signs = {
            planet.key: sign_index(planet.position.longitude)
            for planet in planets
        }
        planet_houses = {
            planet.key: planet.house
            for planet in planets
        }
        house_signs = {
            house_number: (sign_index(ascendant_longitude) + house_number - 1) % 12
            for house_number in range(1, 13)
        }
        return [
            self._yoga_response(yoga)
            for yoga in detect_yogas(planet_signs, planet_houses, house_signs)
        ]

    def _yoga_response(self, yoga: YogaResult) -> YogaDetails:
        return YogaDetails(
            key=yoga.key,
            name=yoga.name,
            is_present=yoga.is_present,
            strength=yoga.strength,
            factors=yoga.factors,
        )

    def _house_analysis(
        self,
        planets: list[PlanetPosition],
        ascendant_longitude: float,
    ) -> list[HouseAnalysisDetails]:
        planet_signs = {
            planet.key: sign_index(planet.position.longitude)
            for planet in planets
        }
        planet_houses = {
            planet.key: planet.house
            for planet in planets
        }
        house_signs = self._house_signs(ascendant_longitude)
        return [
            self._house_analysis_response(house)
            for house in analyze_houses(house_signs, planet_houses, planet_signs)
        ]

    def _house_analysis_response(self, house: EngineHouseAnalysis) -> HouseAnalysisDetails:
        return HouseAnalysisDetails(
            house=house.house,
            sign=house.sign,
            sign_index=house.sign_index,
            lord_key=house.lord_key,
            lord=house.lord,
            lord_house=house.lord_house,
            lord_sign=house.lord_sign,
            occupants=house.occupants,
            aspected_by=house.aspected_by,
        )

    def _house_signs(self, ascendant_longitude: float) -> dict[int, int]:
        asc_sign_index = sign_index(ascendant_longitude)
        return {
            house_number: (asc_sign_index + house_number - 1) % 12
            for house_number in range(1, 13)
        }

    def _planet_relationships(
        self,
        planets: list[PlanetPosition],
    ) -> PlanetRelationshipsDetails:
        planet_signs = {
            planet.key: sign_index(planet.position.longitude)
            for planet in planets
        }
        planet_houses = {
            planet.key: planet.house
            for planet in planets
        }
        return self._planet_relationships_response(
            analyze_relationships(planet_houses, planet_signs)
        )

    def _planet_relationships_response(
        self,
        relationships: EnginePlanetRelationships,
    ) -> PlanetRelationshipsDetails:
        return PlanetRelationshipsDetails(
            conjunctions=[
                PlanetConjunctionDetails(
                    house=conjunction.house,
                    sign=conjunction.sign,
                    planets=conjunction.planets,
                    planet_keys=conjunction.planet_keys,
                )
                for conjunction in relationships.conjunctions
            ],
            aspects=[
                PlanetAspectDetails(
                    source_key=aspect.source_key,
                    source=aspect.source,
                    target_key=aspect.target_key,
                    target=aspect.target,
                    aspect=aspect.aspect,
                    source_house=aspect.source_house,
                    target_house=aspect.target_house,
                    target_sign=aspect.target_sign,
                )
                for aspect in relationships.aspects
            ],
        )

    def _planet_strengths(
        self,
        planets: list[PlanetPosition],
        sun_longitude: float,
        ascendant_longitude: float,
        julian_day: float | None = None,
    ) -> list[PlanetStrengthDetails]:
        strengths: list[PlanetStrengthDetails] = []
        for planet in planets:
            condition = analyze_planet_condition(
                planet.key,
                planet.position.longitude,
                sun_longitude,
            )
            strengths.append(
                self._planet_strength_response(
                    calculate_planet_strength(
                        planet_key=planet.key,
                        house=planet.house,
                        dignity=condition.dignity,
                        is_combust=condition.is_combust,
                        is_retrograde=planet.is_retrograde,
                        longitude=planet.position.longitude,
                        ascendant_longitude=ascendant_longitude,
                        chesta_bala=self._aggregate_cheshta_bala(
                            planet,
                            sun_longitude,
                            julian_day,
                        ),
                    )
                )
            )
        return strengths

    def _planet_strength_response(
        self,
        strength: EnginePlanetStrength,
    ) -> PlanetStrengthDetails:
        return PlanetStrengthDetails(
            planet_key=strength.planet_key,
            planet=PLANETS[strength.planet_key],
            score=strength.score,
            score_unit="virupa",
            virupa=float(strength.score),
            rupa=round(strength.score / 60, 2),
            normalized_score=strength.normalized_score,
            grade=strength.grade,
            components=strength.components,
            factors=strength.factors,
        )

    def _sthan_bal(
        self,
        planets: list[PlanetPosition],
        sun_longitude: float,
    ) -> list[SthanBalDetails]:
        values: list[SthanBalDetails] = []
        planet_signs = {
            planet.key: sign_index(planet.position.longitude)
            for planet in planets
            if planet.key in {"sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn"}
        }
        for planet in planets:
            condition = analyze_planet_condition(
                planet.key,
                planet.position.longitude,
                sun_longitude,
            )
            values.append(
                self._sthan_bal_response(
                    calculate_sthan_bal(
                        planet_key=planet.key,
                        dignity=condition.dignity,
                        house=planet.house,
                        is_combust=condition.is_combust,
                        longitude=planet.position.longitude,
                        planet_signs=planet_signs,
                    )
                )
            )
        return values

    def _sthan_bal_response(self, value: EngineSthanBal) -> SthanBalDetails:
        return SthanBalDetails(
            planet_key=value.planet_key,
            planet=PLANETS[value.planet_key],
            score=value.score,
            sthana_bala=value.virupa,
            uchcha=value.components["uchcha_bala"],
            saptavargaja=value.components["saptavargaja_bala"],
            oja_yugma=value.components["ojayugma_bala"],
            kendra=value.components["kendradi_bala"],
            drekkana=value.components["drekkana_bala"],
            score_unit="virupa",
            virupa=value.virupa,
            rupa=value.rupa,
            normalized_score=value.normalized_score,
            grade=value.grade,
            components=value.components,
            saptavargaja_diagnostics=[
                diagnostic.__dict__ for diagnostic in value.saptavargaja_diagnostics
            ],
            factors=value.factors,
        )

    def _sthan_bal_from_component_apis(
        self,
        planets: list[PlanetPosition],
    ) -> list[SthanBalDetails]:
        planet_signs = {
            planet.key: sign_index(planet.position.longitude)
            for planet in planets
            if planet.key in CLASSICAL_STHAN_BAL_PLANETS
        }
        values: list[SthanBalDetails] = []
        for planet in planets:
            if planet.key not in CLASSICAL_STHAN_BAL_PLANETS:
                continue
            longitude = normalize_degrees(planet.position.longitude)
            saptavargaja_diagnostics = reference_saptavargaja_diagnostics(
                planet.key,
                longitude,
                planet_signs,
            )
            uchcha = round(uchcha_bala(planet.key, longitude), 2)
            saptavargaja = round(
                sum(diagnostic.contribution for diagnostic in saptavargaja_diagnostics),
                2,
            )
            oja_yugma = round(ojayugma_bala(planet.key, longitude), 2)
            kendra = round(kendradi_bala(planet.house), 2)
            drekkana = round(drekkana_bala(planet.key, longitude), 2)
            sthana_bala = round(uchcha + saptavargaja + oja_yugma + kendra + drekkana, 2)
            score = round(sthana_bala)
            values.append(
                SthanBalDetails(
                    planet_key=planet.key,
                    planet=PLANETS[planet.key],
                    score=score,
                    sthana_bala=sthana_bala,
                    uchcha=uchcha,
                    saptavargaja=saptavargaja,
                    oja_yugma=oja_yugma,
                    kendra=kendra,
                    drekkana=drekkana,
                    score_unit="virupa",
                    virupa=sthana_bala,
                    rupa=round(sthana_bala / 60.0, 2),
                    normalized_score=max(0, min(100, round(sthana_bala / 480.0 * 100))),
                    grade=self._sthan_bal_grade(sthana_bala),
                    components={
                        "uchcha_bala": uchcha,
                        "saptavargaja_bala": saptavargaja,
                        "ojayugma_bala": oja_yugma,
                        "kendradi_bala": kendra,
                        "drekkana_bala": drekkana,
                    },
                    saptavargaja_diagnostics=[
                        diagnostic.__dict__ for diagnostic in saptavargaja_diagnostics
                    ],
                    factors=[
                        "Sthana Bala is the sum of Uchcha, Saptavargaja, Oja Yugma, Kendradi, and Drekkana Bala.",
                        "Saptavargaja uses the reference point table from /v1/strengths/saptavargaja-bal.",
                    ],
                )
            )
        return values

    def _sthan_bal_grade(self, virupa: float) -> str:
        normalized_score = max(0, min(100, round(virupa / 480.0 * 100)))
        if normalized_score >= 80:
            return "strong"
        if normalized_score >= 60:
            return "moderate"
        if normalized_score >= 40:
            return "average"
        return "weak"

    def _uchcha_bal_response(self, planet: PlanetPosition) -> UchchaBalDetails:
        longitude = normalize_degrees(planet.position.longitude)
        exaltation_longitude = EXALTATION_LONGITUDES[planet.key]
        debilitation_longitude = normalize_degrees(exaltation_longitude + 180.0)
        distance_from_debilitation = abs(
            (longitude - debilitation_longitude + 180.0) % 360.0 - 180.0
        )
        virupa = round(uchcha_bala(planet.key, longitude), 2)
        return UchchaBalDetails(
            planet_key=planet.key,
            planet=PLANETS[planet.key],
            longitude=round(longitude, 6),
            exaltation_longitude=exaltation_longitude,
            debilitation_longitude=debilitation_longitude,
            distance_from_debilitation=round(distance_from_debilitation, 6),
            virupa=virupa,
            rupa=round(virupa / 60.0, 2),
        )

    def _ojayugma_bal_response(self, planet: PlanetPosition) -> OjayugmaBalDetails:
        longitude = normalize_degrees(planet.position.longitude)
        rasi_sign = sign_index(longitude)
        navamsa_sign = sign_index(divisional_longitude(longitude, "D9"))
        virupa = round(ojayugma_bala(planet.key, longitude), 2)
        return OjayugmaBalDetails(
            planet_key=planet.key,
            planet=PLANETS[planet.key],
            planet_type=self._ojayugma_planet_type(planet.key),
            virupa=virupa,
            rupa=round(virupa / 60.0, 2),
            placements=[
                self._ojayugma_placement("D1", planet.key, rasi_sign, virupa, is_rasi=True),
                self._ojayugma_placement("D9", planet.key, navamsa_sign, virupa, is_rasi=False),
            ],
        )

    def _ojayugma_placement(
        self,
        chart_code: str,
        planet_key: str,
        sign: int,
        total_virupa: float,
        *,
        is_rasi: bool,
    ) -> OjayugmaPlacementDetails:
        matched = is_ojayugma_match(planet_key, sign)
        contribution = 15.0 if matched else 0.0
        if planet_key == "mars" and total_virupa == 30.0 and matched:
            contribution = 30.0 if is_rasi else 0.0
        return OjayugmaPlacementDetails(
            chart_code=chart_code,
            sign_index=sign + 1,
            sign=SIGNS[sign],
            is_odd_sign=sign % 2 == 0,
            matched=matched,
            contribution=contribution,
        )

    def _ojayugma_planet_type(self, planet_key: str) -> str:
        if planet_key in {"sun", "mars", "jupiter"}:
            return "male"
        if planet_key in {"moon", "venus"}:
            return "female"
        return "neutral"

    def _kendradi_bal_response(self, planet: PlanetPosition) -> KendradiBalDetails:
        virupa = kendradi_bala(planet.house)
        return KendradiBalDetails(
            planet_key=planet.key,
            planet=PLANETS[planet.key],
            house=planet.house,
            house_category=self._kendradi_house_category(planet.house),
            virupa=virupa,
            rupa=round(virupa / 60.0, 2),
        )

    def _kendradi_house_category(self, house: int) -> str:
        if house in {1, 4, 7, 10}:
            return "kendra"
        if house in {2, 5, 8, 11}:
            return "panaphara"
        return "apoklima"

    def _drekkana_bal_response(self, planet: PlanetPosition) -> DrekkanaBalDetails:
        longitude = normalize_degrees(planet.position.longitude)
        degree = degrees_in_sign(longitude)
        drekkana = int(degree // 10.0) + 1
        virupa = drekkana_bala(planet.key, longitude)
        return DrekkanaBalDetails(
            planet_key=planet.key,
            planet=PLANETS[planet.key],
            planet_type=self._ojayugma_planet_type(planet.key),
            longitude=round(longitude, 6),
            degrees_in_sign=round(degree, 6),
            drekkana=drekkana,
            matched=virupa > 0.0,
            virupa=virupa,
            rupa=round(virupa / 60.0, 2),
        )

    def _kala_bal_response(
        self,
        planet: PlanetPosition,
        sun_longitude: float,
        moon_longitude: float,
        period_start_jd: float,
        period_end_jd: float,
        birth_julian_day: float,
        is_daytime: bool,
        birth_dt: datetime,
        birth_longitude: float,
        hora_lord: str,
        abda_lord: str,
        maasa_lord: str,
    ) -> KalaBalDetails:
        components = {
            "natonnata": self._natonnata_bala(
                planet.key,
                birth_dt,
                birth_longitude,
                is_daytime,
            ),
            "paksha": self._paksha_bala(planet.key, sun_longitude, moon_longitude),
            "tribhaga": self._tribhaga_bala(
                planet.key,
                period_start_jd,
                period_end_jd,
                birth_julian_day,
                is_daytime,
            ),
            "abda": 15.0 if planet.key == abda_lord else 0.0,
            "maasa": 30.0 if planet.key == maasa_lord else 0.0,
            "vaara": 45.0 if planet.key == self._weekday_lord(birth_dt) else 0.0,
            "hora": 60.0 if planet.key == hora_lord else 0.0,
            "ayana": self._ayana_bala(planet.key, birth_julian_day),
            "yuddha": 0.0,
        }
        rounded_components = {key: round(value, 2) for key, value in components.items()}
        kala_bala = round(sum(rounded_components.values()), 2)
        return KalaBalDetails(
            planet_key=planet.key,
            planet=PLANETS[planet.key],
            kala_bala=kala_bala,
            rupa=round(kala_bala / 60.0, 2),
            **rounded_components,
        )

    def _cheshta_bal_response(
        self,
        planet: PlanetPosition,
        sidereal_sun_longitude: float,
        julian_day: float,
    ) -> CheshtaBalDetails:
        sidereal = normalize_degrees(planet.position.longitude)
        tropical = self.ephemeris.tropical_body_position(julian_day, planet.key)
        solar_elongation = normalize_degrees(sidereal - sidereal_sun_longitude)
        elongation_arc = min(solar_elongation, 360.0 - solar_elongation)

        if planet.key == "sun":
            capricorn_distance = abs((tropical.longitude - 270.0 + 180.0) % 360.0 - 180.0)
            cheshta_kendra = capricorn_distance
            cheshta_bala = cheshta_kendra / 3.0
            basis = "sayana_sun_distance_from_capricorn_divided_by_3"
        elif planet.key == "moon":
            cheshta_kendra = elongation_arc
            cheshta_bala = cheshta_kendra / 3.0
            basis = "lunar_phase_single_paksha_strength"
        else:
            slope, intercept = self.JHORA_CHESHTA_DAILY_MOTION_FACTORS[planet.key]
            cheshta_bala = max(0.0, min(60.0, slope * tropical.speed_longitude + intercept))
            cheshta_kendra = cheshta_bala * 3.0
            basis = "jhora_calibrated_daily_motion_affine_v1"

        return CheshtaBalDetails(
            planet_key=planet.key,
            planet=PLANETS[planet.key],
            cheshta_bala=round(cheshta_bala, 2),
            rupa=round(cheshta_bala / 60.0, 2),
            sidereal_longitude=round(sidereal, 6),
            tropical_longitude=round(tropical.longitude, 6),
            daily_motion=round(tropical.speed_longitude, 6),
            is_retrograde=tropical.is_retrograde,
            solar_elongation=round(solar_elongation, 6),
            cheshta_kendra=round(cheshta_kendra, 6),
            calculation_basis=basis,
        )

    def _aggregate_cheshta_bala(
        self,
        planet: PlanetPosition,
        sidereal_sun_longitude: float,
        julian_day: float | None,
    ) -> float | None:
        if julian_day is None or planet.key not in CLASSICAL_STHAN_BAL_PLANETS:
            return None
        return self._cheshta_bal_response(
            planet,
            sidereal_sun_longitude,
            julian_day,
        ).cheshta_bala

    def _natonnata_bala(
        self,
        planet_key: str,
        birth_dt: datetime,
        birth_longitude: float,
        is_daytime: bool,
    ) -> float:
        utc_offset_hours = birth_dt.utcoffset().total_seconds() / 3600.0 if birth_dt.utcoffset() else 0.0
        local_mean_noon = (12.0 + utc_offset_hours - birth_longitude / 15.0) % 24.0
        local_mean_midnight = (local_mean_noon + 12.0) % 24.0
        birth_hour = birth_dt.hour + birth_dt.minute / 60.0 + birth_dt.second / 3600.0
        reference_hour = local_mean_noon if is_daytime else local_mean_midnight
        distance_hours = abs(birth_hour - reference_hour)
        distance_hours = min(distance_hours, 24.0 - distance_hours)
        day_strength = max(0.0, 60.0 - distance_hours * 5.0)
        if planet_key in {"sun", "jupiter", "venus"}:
            return min(60.0, day_strength + self.JHORA_NATONNATA_CORRECTION)
        if planet_key in {"moon", "mars", "saturn"}:
            return max(0.0, 60.0 - (day_strength + self.JHORA_NATONNATA_CORRECTION))
        return 60.0

    def _paksha_bala(self, planet_key: str, sun_longitude: float, moon_longitude: float) -> float:
        moon_phase = (moon_longitude - sun_longitude) % 360.0
        bright_strength = moon_phase if moon_phase <= 180.0 else 360.0 - moon_phase
        benefic_strength = bright_strength / 180.0 * 60.0
        if planet_key == "moon":
            return benefic_strength * 2.0
        if planet_key in {"mercury", "jupiter", "venus"}:
            return benefic_strength
        return 60.0 - benefic_strength

    def _tribhaga_bala(
        self,
        planet_key: str,
        period_start_jd: float,
        period_end_jd: float,
        birth_julian_day: float,
        is_daytime: bool,
    ) -> float:
        elapsed_ratio = (birth_julian_day - period_start_jd) / (period_end_jd - period_start_jd)
        third = min(2, max(0, int(elapsed_ratio * 3.0)))
        day_rulers = ("mercury", "sun", "saturn")
        night_rulers = ("moon", "venus", "mars")
        ruler = day_rulers[third] if is_daytime else night_rulers[third]
        if planet_key == ruler or planet_key == "jupiter":
            return 60.0
        return 0.0

    def _ayana_bala(self, planet_key: str, birth_julian_day: float) -> float:
        declination = self.ephemeris.declination(birth_julian_day, planet_key)
        northern_arc_strength = 60.0 * (1.0 + declination / 24.0)
        southern_arc_strength = 120.0 - northern_arc_strength
        if planet_key in {"sun", "mars", "jupiter", "venus"}:
            base = max(0.0, min(120.0, northern_arc_strength))
            return base * self.JHORA_AYANA_FACTORS[planet_key]
        if planet_key in {"moon", "saturn"}:
            base = max(0.0, min(120.0, southern_arc_strength))
            return base * self.JHORA_AYANA_FACTORS[planet_key]
        return 60.0 * self.JHORA_AYANA_FACTORS[planet_key]

    def _weekday_lord(self, birth_dt: datetime) -> str:
        return {
            0: "moon",
            1: "mars",
            2: "mercury",
            3: "jupiter",
            4: "venus",
            5: "saturn",
            6: "sun",
        }[birth_dt.weekday()]

    def _hora_lord(
        self,
        birth_julian_day: float,
        period_start_jd: float,
        period_start: datetime,
    ) -> str:
        hora_order = ("sun", "venus", "mercury", "moon", "saturn", "jupiter", "mars")
        start_index = hora_order.index(self._weekday_lord(period_start))
        hora_index = int(max(0.0, birth_julian_day - period_start_jd) * 24.0)
        return hora_order[(start_index + hora_index) % len(hora_order)]

    def _abda_lord(self, birth_dt: datetime) -> str:
        weekday_order = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn")
        ahargana = self._savana_ahargana(birth_dt)
        completed_savana_years = ahargana // 360
        lord_index = (completed_savana_years * 3 + 1 + 3) % len(weekday_order)
        return weekday_order[lord_index]

    def _maasa_lord(self, birth_dt: datetime) -> str:
        weekday_order = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn")
        ahargana = self._savana_ahargana(birth_dt)
        completed_savana_months = ahargana // 30
        lord_index = (completed_savana_months * 2 + 2) % len(weekday_order)
        return weekday_order[lord_index]

    def _savana_ahargana(self, birth_dt: datetime) -> int:
        kali_epoch_julian_day = 588465.5
        return int(self.ephemeris.julian_day(birth_dt) - kali_epoch_julian_day)

    def _previous_solar_ingress(self, before_dt: datetime, target_sign: int) -> datetime:
        hi = before_dt
        while sign_index(self.ephemeris.body_position(self.ephemeris.julian_day(hi), "sun").longitude) != target_sign:
            hi -= timedelta(days=1)
        lo = hi
        while sign_index(self.ephemeris.body_position(self.ephemeris.julian_day(lo), "sun").longitude) == target_sign:
            lo -= timedelta(days=1)
        for _ in range(40):
            mid = lo + (hi - lo) / 2
            if sign_index(self.ephemeris.body_position(self.ephemeris.julian_day(mid), "sun").longitude) == target_sign:
                hi = mid
            else:
                lo = mid
        return hi

    def _previous_new_moon(self, before_dt: datetime) -> datetime:
        hi = before_dt
        hi_phase = self._lunar_phase(hi)
        while True:
            lo = hi - timedelta(hours=6)
            lo_phase = self._lunar_phase(lo)
            if lo_phase > 300.0 and hi_phase < 60.0:
                break
            hi = lo
            hi_phase = lo_phase
        for _ in range(50):
            mid = lo + (hi - lo) / 2
            if self._lunar_phase(mid) > 180.0:
                lo = mid
            else:
                hi = mid
        return hi

    def _lunar_phase(self, value: datetime) -> float:
        julian_day = self.ephemeris.julian_day(value)
        sun = self.ephemeris.body_position(julian_day, "sun").longitude
        moon = self.ephemeris.body_position(julian_day, "moon").longitude
        return (moon - sun) % 360.0

    def _bhav_bal(
        self,
        planets: list[PlanetPosition],
        ascendant_longitude: float,
        julian_day: float | None = None,
    ) -> list[BhavBalDetails]:
        planet_houses = {planet.key: planet.house for planet in planets}
        sun = next(planet for planet in planets if planet.key == "sun")
        planet_strengths = self._planet_strengths(
            planets,
            sun.position.longitude,
            ascendant_longitude,
            julian_day,
        )
        planet_strength_scores = {
            value.planet_key: value.score
            for value in planet_strengths
        }
        house_analysis = self._house_analysis(planets, ascendant_longitude)
        return [
            self._bhav_bal_response(
                calculate_bhav_bal(
                    house=house.house,
                    occupant_count=len(house.occupants),
                    benefic_occupant_count=self._occupant_count(house.house, planet_houses, True),
                    malefic_occupant_count=self._occupant_count(house.house, planet_houses, False),
                    aspect_count=len(house.aspected_by),
                    lord_house=house.lord_house,
                    lord_strength_score=planet_strength_scores.get(house.lord_key or ""),
                    occupant_strength_score=sum(
                        planet_strength_scores.get(planet.key, 0)
                        for planet in planets
                        if planet.house == house.house
                    ),
                )
            )
            for house in house_analysis
        ]

    def _bhav_bal_response(self, value: EngineBhavBal) -> BhavBalDetails:
        return BhavBalDetails(
            house=value.house,
            score=value.score,
            score_unit="virupa",
            virupa=value.virupa,
            rupa=value.rupa,
            normalized_score=value.normalized_score,
            grade=value.grade,
            components=value.components,
            factors=value.factors,
        )

    def _bala_rankings(
        self,
        planets: list[PlanetPosition],
        planet_bal: list[PlanetStrengthDetails],
        sthan_bal: list[SthanBalDetails],
        bhav_bal: list[BhavBalDetails],
    ) -> list[BalaRankingDetails]:
        planet_scores = {value.planet_key: value.normalized_score for value in planet_bal}
        sthan_scores = {value.planet_key: value.normalized_score for value in sthan_bal}
        bhav_scores = {value.house: value.normalized_score for value in bhav_bal}
        rankings = [
            self._bala_ranking(
                planet,
                planet_scores[planet.key],
                sthan_scores[planet.key],
                bhav_scores[planet.house],
            )
            for planet in planets
        ]
        return sorted(rankings, key=lambda value: value.total_score, reverse=True)

    def _bala_ranking(
        self,
        planet: PlanetPosition,
        planet_bal_score: int,
        sthan_bal_score: int,
        bhav_bal_score: int,
    ) -> BalaRankingDetails:
        total_score = round(
            planet_bal_score * 0.4 + sthan_bal_score * 0.4 + bhav_bal_score * 0.2
        )
        return BalaRankingDetails(
            planet_key=planet.key,
            planet=PLANETS[planet.key],
            house=planet.house,
            total_score=total_score,
            grade=self._strength_grade(total_score),
            planet_bal_score=planet_bal_score,
            sthan_bal_score=sthan_bal_score,
            bhav_bal_score=bhav_bal_score,
            factors=[
                "Planet Bal contributes 40% of the aggregate score.",
                "Sthan Bal contributes 40% of the aggregate score.",
                "Occupied house Bhav Bal contributes 20% of the aggregate score.",
            ],
        )

    @staticmethod
    def _strength_grade(score: int) -> str:
        if score >= 80:
            return "strong"
        if score >= 60:
            return "moderate"
        if score >= 40:
            return "average"
        return "weak"

    def _bhinna_ashtakavarga(
        self,
        planets: list[PlanetPosition],
        ascendant_longitude: float,
    ) -> list[EngineBhinnaAshtakavarga]:
        contributor_signs = {
            planet.key: sign_index(planet.position.longitude)
            for planet in planets
            if planet.key in {"sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn"}
        }
        contributor_signs["ascendant"] = sign_index(ascendant_longitude)
        return [
            calculate_bhinna_ashtakavarga(planet_key, contributor_signs)
            for planet_key in ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn")
        ]

    def _bhinna_ashtakavarga_response(
        self,
        value: EngineBhinnaAshtakavarga,
        ascendant_longitude: float,
    ) -> BhinnaAshtakavargaDetails:
        return BhinnaAshtakavargaDetails(
            planet_key=value.planet_key,
            planet=PLANETS[value.planet_key],
            total_points=value.total_points,
            expected_total_points=value.expected_total_points,
            points=self._ashtakavarga_points(value.points, ascendant_longitude),
            factors=value.factors,
        )

    def _sarva_ashtakavarga_response(
        self,
        value: EngineSarvaAshtakavarga,
        ascendant_longitude: float,
    ) -> SarvaAshtakavargaDetails:
        return SarvaAshtakavargaDetails(
            total_points=value.total_points,
            expected_total_points=value.expected_total_points,
            points=self._ashtakavarga_points(value.points, ascendant_longitude),
        )

    def _ashtakavarga_points(
        self,
        points: list[int],
        ascendant_longitude: float,
    ) -> list[AshtakavargaSignPoints]:
        ascendant_sign = sign_index(ascendant_longitude)
        return [
            AshtakavargaSignPoints(
                sign_index=index,
                sign=SIGNS[index],
                house=((index - ascendant_sign) % 12) + 1,
                points=point,
            )
            for index, point in enumerate(points)
        ]

    def _special_lagna_response(self, value: EngineSpecialLagna) -> SpecialLagnaDetails:
        return SpecialLagnaDetails(
            key=value.key,
            name=value.name,
            longitude=value.longitude,
            sign_index=value.sign_index,
            sign=SIGNS[value.sign_index],
            house=value.house,
            factors=value.factors,
        )

    def _arudha_pada_response(self, value: EngineArudhaPada) -> ArudhaPadaDetails:
        return ArudhaPadaDetails(
            key=value.key,
            name=value.name,
            source_house=value.source_house,
            source_sign_index=value.source_sign_index,
            source_sign=SIGNS[value.source_sign_index],
            lord_key=value.lord_key,
            lord=PLANETS[value.lord_key],
            lord_sign_index=value.lord_sign_index,
            lord_sign=SIGNS[value.lord_sign_index],
            longitude=value.longitude,
            sign_index=value.sign_index,
            sign=SIGNS[value.sign_index],
            house=value.house,
            is_exception_applied=value.is_exception_applied,
            aliases=value.aliases,
            factors=value.factors,
        )

    def _jaimini_karaka_response(self, value: EngineJaiminiKaraka) -> JaiminiKarakaDetails:
        return JaiminiKarakaDetails(
            key=value.key,
            name=value.name,
            planet_key=value.planet_key,
            planet=PLANETS[value.planet_key],
            degree_in_sign=value.degree_in_sign,
            rank=value.rank,
            factors=value.factors,
        )

    def _upagraha_response(self, value: EngineUpagraha) -> UpagrahaDetails:
        return UpagrahaDetails(
            key=value.key,
            name=value.name,
            longitude=value.longitude,
            sign_index=value.sign_index,
            sign=SIGNS[value.sign_index],
            house=value.house,
            calculation_basis=value.calculation_basis,
            factors=value.factors,
        )

    def _upagraha_segment_longitudes(
        self,
        birth_dt: datetime,
        birth_julian_day: float,
        latitude: float,
        longitude: float,
    ) -> dict[str, float]:
        start_jd, end_jd, is_daytime, period_start = self._sunrise_sunset_period(
            birth_dt,
            birth_julian_day,
            latitude,
            longitude,
        )
        rulers = self._upagraha_segment_rulers(period_start, is_daytime)
        segment_duration = (end_jd - start_jd) / 8
        values: dict[str, float] = {}
        for segment_index, ruler in enumerate(rulers):
            key = {
                "saturn": "gulika",
                "jupiter": "yamakantaka",
                "mercury": "ardhaprahara",
                "sun": "kala",
                "mars": "mrityu",
            }.get(ruler)
            if not key:
                continue
            segment_midpoint_jd = start_jd + segment_duration * (segment_index + 0.5)
            values[key] = self.ephemeris.ascendant(segment_midpoint_jd, latitude, longitude)
        return values

    def _sunrise_sunset_period(
        self,
        birth_dt: datetime,
        birth_julian_day: float,
        latitude: float,
        longitude: float,
    ) -> tuple[float, float, bool, datetime]:
        local_midnight = datetime.combine(birth_dt.date(), time.min).replace(tzinfo=birth_dt.tzinfo)
        current_midnight_jd = self.ephemeris.julian_day(local_midnight)
        current_sunrise = self.ephemeris.sun_event(
            current_midnight_jd,
            latitude,
            longitude,
            "rise",
        )
        current_sunset = self.ephemeris.sun_event(
            current_midnight_jd,
            latitude,
            longitude,
            "set",
        )

        if current_sunrise <= birth_julian_day < current_sunset:
            return current_sunrise, current_sunset, True, local_midnight
        if birth_julian_day < current_sunrise:
            previous_midnight = local_midnight - timedelta(days=1)
            previous_sunset = self.ephemeris.sun_event(
                self.ephemeris.julian_day(previous_midnight),
                latitude,
                longitude,
                "set",
            )
            return previous_sunset, current_sunrise, False, previous_midnight

        next_midnight = local_midnight + timedelta(days=1)
        next_sunrise = self.ephemeris.sun_event(
            self.ephemeris.julian_day(next_midnight),
            latitude,
            longitude,
            "rise",
        )
        return current_sunset, next_sunrise, False, local_midnight

    @staticmethod
    def _upagraha_segment_rulers(period_start: datetime, is_daytime: bool) -> list[str]:
        day_rulers = {
            0: ["moon", "mars", "mercury", "jupiter", "venus", "saturn", "sun", "rahu"],
            1: ["mars", "mercury", "jupiter", "venus", "saturn", "sun", "moon", "rahu"],
            2: ["mercury", "jupiter", "venus", "saturn", "sun", "moon", "mars", "rahu"],
            3: ["jupiter", "venus", "saturn", "sun", "moon", "mars", "mercury", "rahu"],
            4: ["venus", "saturn", "sun", "moon", "mars", "mercury", "jupiter", "rahu"],
            5: ["saturn", "sun", "moon", "mars", "mercury", "jupiter", "venus", "rahu"],
            6: ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu"],
        }
        rulers = day_rulers[period_start.weekday()]
        return rulers if is_daytime else rulers[4:] + rulers[:4]

    def _occupant_count(
        self,
        house: int,
        planet_houses: dict[str, int],
        benefic: bool,
    ) -> int:
        benefics = {"moon", "mercury", "jupiter", "venus"}
        return sum(
            1
            for planet_key, planet_house in planet_houses.items()
            if planet_house == house and ((planet_key in benefics) == benefic)
        )

    def _planet_states(
        self,
        planets: list[PlanetPosition],
        sun_longitude: float,
    ) -> list[PlanetStateDetails]:
        states: list[PlanetStateDetails] = []
        for planet in planets:
            condition = analyze_planet_condition(
                planet.key,
                planet.position.longitude,
                sun_longitude,
            )
            states.append(
                self._planet_state_response(
                    calculate_planet_state(
                        planet_key=planet.key,
                        longitude=planet.position.longitude,
                        dignity=condition.dignity,
                    )
                )
            )
        return states

    def _planet_state_response(
        self,
        state: EnginePlanetState,
    ) -> PlanetStateDetails:
        return PlanetStateDetails(
            planet_key=state.planet_key,
            planet=PLANETS[state.planet_key],
            age_avastha=state.age_avastha,
            dignity_state=state.dignity_state,
            degree_in_sign=state.degree_in_sign,
            factors=state.factors,
        )

    def _classifications(self, ascendant_longitude: float) -> ChartClassificationDetails:
        return self._classifications_response(
            classify_chart(self._house_signs(ascendant_longitude))
        )

    def _classifications_response(
        self,
        classification: EngineChartClassification,
    ) -> ChartClassificationDetails:
        return ChartClassificationDetails(
            planets=[
                PlanetClassificationDetails(
                    planet_key=planet.planet_key,
                    planet=PLANETS[planet.planet_key],
                    natural_nature=planet.natural_nature,
                    functional_nature=planet.functional_nature,
                    ruled_houses=planet.ruled_houses,
                    reasons=planet.reasons,
                )
                for planet in classification.planets
            ],
            houses=[
                HouseClassificationDetails(
                    house=house.house,
                    categories=house.categories,
                )
                for house in classification.houses
            ],
        )
