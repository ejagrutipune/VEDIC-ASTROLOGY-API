from dataclasses import dataclass
from datetime import datetime, timedelta

from app.core.constants import NAKSHATRAS, VIMSHOTTARI_SEQUENCE
from app.engine.astro_math import NAKSHATRA_SIZE, normalize_degrees

SIDEREAL_YEAR_DAYS = 365.25636


@dataclass(frozen=True)
class VimshottariPeriod:
    lord_key: str
    lord: str
    start: datetime
    end: datetime
    duration_years: float
    antardashas: list["VimshottariSubPeriod"]


@dataclass(frozen=True)
class VimshottariSubPeriod:
    lord_key: str
    lord: str
    start: datetime
    end: datetime
    duration_years: float
    pratyantardashas: list["VimshottariSubPeriod"] | None = None


@dataclass(frozen=True)
class VimshottariTimeline:
    moon_nakshatra: str
    moon_nakshatra_index: int
    birth_dasha_lord_key: str
    birth_dasha_lord: str
    balance_years: float
    mahadashas: list[VimshottariPeriod]


@dataclass(frozen=True)
class ActiveVimshottariPeriod:
    mahadasha: VimshottariPeriod
    antardasha: VimshottariSubPeriod
    pratyantardasha: VimshottariSubPeriod


def calculate_vimshottari(moon_longitude: float, birth_datetime: datetime) -> VimshottariTimeline:
    normalized_moon = normalize_degrees(moon_longitude)
    nakshatra_index = int(normalized_moon // NAKSHATRA_SIZE)
    sequence_index = nakshatra_index % len(VIMSHOTTARI_SEQUENCE)
    lord_key, lord, lord_years = VIMSHOTTARI_SEQUENCE[sequence_index]

    elapsed_in_nakshatra = normalized_moon % NAKSHATRA_SIZE
    remaining_fraction = (NAKSHATRA_SIZE - elapsed_in_nakshatra) / NAKSHATRA_SIZE
    balance_years = lord_years * remaining_fraction

    mahadashas: list[VimshottariPeriod] = []
    current_start = birth_datetime
    current_sequence_index = sequence_index
    first_duration = balance_years

    while (current_start - birth_datetime).days / SIDEREAL_YEAR_DAYS < 120:
        period_key, period_lord, period_years = VIMSHOTTARI_SEQUENCE[current_sequence_index]
        duration_years = first_duration if not mahadashas else period_years
        current_end = current_start + timedelta(days=duration_years * SIDEREAL_YEAR_DAYS)
        antardashas = _antardashas(
            mahadasha_lord_key=period_key,
            mahadasha_start=current_start,
            mahadasha_duration_years=duration_years,
        )
        mahadashas.append(
            VimshottariPeriod(
                lord_key=period_key,
                lord=period_lord,
                start=current_start,
                end=current_end,
                duration_years=duration_years,
                antardashas=antardashas,
            )
        )
        current_start = current_end
        current_sequence_index = (current_sequence_index + 1) % len(VIMSHOTTARI_SEQUENCE)

    return VimshottariTimeline(
        moon_nakshatra=NAKSHATRAS[nakshatra_index],
        moon_nakshatra_index=nakshatra_index,
        birth_dasha_lord_key=lord_key,
        birth_dasha_lord=lord,
        balance_years=balance_years,
        mahadashas=mahadashas,
    )


def active_vimshottari_period(
    timeline: VimshottariTimeline,
    target_datetime: datetime,
) -> ActiveVimshottariPeriod:
    mahadasha = _period_containing(timeline.mahadashas, target_datetime)
    antardasha = _period_containing(mahadasha.antardashas, target_datetime)
    pratyantardashas = antardasha.pratyantardashas or []
    pratyantardasha = _period_containing(pratyantardashas, target_datetime)
    return ActiveVimshottariPeriod(
        mahadasha=mahadasha,
        antardasha=antardasha,
        pratyantardasha=pratyantardasha,
    )


def _period_containing(periods, target_datetime: datetime):
    for period in periods:
        if period.start <= target_datetime < period.end:
            return period
    raise ValueError("Target datetime is outside the calculated Vimshottari timeline.")


def _antardashas(
    mahadasha_lord_key: str,
    mahadasha_start: datetime,
    mahadasha_duration_years: float,
) -> list[VimshottariSubPeriod]:
    sequence_index = _sequence_index(mahadasha_lord_key)
    antardashas: list[VimshottariSubPeriod] = []
    current_start = mahadasha_start

    for offset in range(len(VIMSHOTTARI_SEQUENCE)):
        lord_key, lord, lord_years = VIMSHOTTARI_SEQUENCE[
            (sequence_index + offset) % len(VIMSHOTTARI_SEQUENCE)
        ]
        duration_years = mahadasha_duration_years * lord_years / 120.0
        current_end = current_start + timedelta(days=duration_years * SIDEREAL_YEAR_DAYS)
        pratyantardashas = _sub_periods(
            parent_lord_key=lord_key,
            parent_start=current_start,
            parent_duration_years=duration_years,
            include_children=False,
        )
        antardashas.append(
            VimshottariSubPeriod(
                lord_key=lord_key,
                lord=lord,
                start=current_start,
                end=current_end,
                duration_years=duration_years,
                pratyantardashas=pratyantardashas,
            )
        )
        current_start = current_end

    return antardashas


def _sub_periods(
    parent_lord_key: str,
    parent_start: datetime,
    parent_duration_years: float,
    include_children: bool,
) -> list[VimshottariSubPeriod]:
    sequence_index = _sequence_index(parent_lord_key)
    sub_periods: list[VimshottariSubPeriod] = []
    current_start = parent_start

    for offset in range(len(VIMSHOTTARI_SEQUENCE)):
        lord_key, lord, lord_years = VIMSHOTTARI_SEQUENCE[
            (sequence_index + offset) % len(VIMSHOTTARI_SEQUENCE)
        ]
        duration_years = parent_duration_years * lord_years / 120.0
        current_end = current_start + timedelta(days=duration_years * SIDEREAL_YEAR_DAYS)
        sub_periods.append(
            VimshottariSubPeriod(
                lord_key=lord_key,
                lord=lord,
                start=current_start,
                end=current_end,
                duration_years=duration_years,
                pratyantardashas=[] if include_children else None,
            )
        )
        current_start = current_end

    return sub_periods


def _sequence_index(lord_key: str) -> int:
    return next(
        index
        for index, (sequence_lord_key, _, _) in enumerate(VIMSHOTTARI_SEQUENCE)
        if sequence_lord_key == lord_key
    )
