from dataclasses import dataclass
from datetime import datetime

from app.core.constants import (
    FIXED_KARANAS,
    MOVABLE_KARANAS,
    NAKSHATRAS,
    TITHIS,
    VARAS,
    YOGAS,
)
from app.engine.astro_math import NAKSHATRA_SIZE, nakshatra_pada, normalize_degrees

TITHI_SIZE = 12.0
KARANA_SIZE = 6.0
YOGA_SIZE = 360.0 / 27.0


@dataclass(frozen=True)
class Panchanga:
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


def calculate_panchanga(
    sun_longitude: float,
    moon_longitude: float,
    birth_datetime: datetime,
) -> Panchanga:
    lunar_phase = normalize_degrees(moon_longitude - sun_longitude)
    tithi_index = int(lunar_phase // TITHI_SIZE)
    tithi_elapsed = (lunar_phase % TITHI_SIZE) / TITHI_SIZE * 100.0
    nakshatra_index = int(normalize_degrees(moon_longitude) // NAKSHATRA_SIZE)
    yoga_index = int(normalize_degrees(sun_longitude + moon_longitude) // YOGA_SIZE)
    karana_index = int(lunar_phase // KARANA_SIZE)

    return Panchanga(
        tithi_index=tithi_index,
        tithi=TITHIS[tithi_index],
        paksha="Shukla" if tithi_index < 15 else "Krishna",
        tithi_elapsed_percentage=tithi_elapsed,
        tithi_remaining_percentage=100.0 - tithi_elapsed,
        vara=_vara(birth_datetime),
        nakshatra_index=nakshatra_index,
        nakshatra=NAKSHATRAS[nakshatra_index],
        pada=nakshatra_pada(moon_longitude),
        yoga_index=yoga_index,
        yoga=YOGAS[yoga_index],
        karana_index=karana_index,
        karana=_karana(karana_index),
    )


def _vara(value: datetime) -> str:
    return VARAS[(value.weekday() + 1) % 7]


def _karana(karana_index: int) -> str:
    if karana_index in FIXED_KARANAS:
        return FIXED_KARANAS[karana_index]
    return MOVABLE_KARANAS[(karana_index - 1) % len(MOVABLE_KARANAS)]
