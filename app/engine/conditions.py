from dataclasses import dataclass

from app.core.constants import (
    COMBUSTION_ORBS,
    DEBILITATION_SIGNS,
    EXALTATION_SIGNS,
    MOOLATRIKONA_SIGNS,
    PLANETARY_RULERSHIPS,
    SPECIAL_ASPECT_OFFSETS,
)
from app.engine.astro_math import normalize_degrees, sign_index


@dataclass(frozen=True)
class PlanetCondition:
    planet_key: str
    dignity: str
    is_exalted: bool
    is_debilitated: bool
    is_own_sign: bool
    is_moolatrikona: bool
    is_combust: bool
    combustion_distance: float | None
    aspects: list[int]


def analyze_planet_condition(
    planet_key: str,
    planet_longitude: float,
    sun_longitude: float,
) -> PlanetCondition:
    planet_sign = sign_index(planet_longitude)
    is_exalted = EXALTATION_SIGNS.get(planet_key) == planet_sign
    is_debilitated = DEBILITATION_SIGNS.get(planet_key) == planet_sign
    is_own_sign = planet_sign in PLANETARY_RULERSHIPS.get(planet_key, [])
    is_moolatrikona = MOOLATRIKONA_SIGNS.get(planet_key) == planet_sign
    combustion_distance = _combustion_distance(planet_key, planet_longitude, sun_longitude)

    return PlanetCondition(
        planet_key=planet_key,
        dignity=_dignity(is_exalted, is_debilitated, is_moolatrikona, is_own_sign),
        is_exalted=is_exalted,
        is_debilitated=is_debilitated,
        is_own_sign=is_own_sign,
        is_moolatrikona=is_moolatrikona,
        is_combust=combustion_distance is not None,
        combustion_distance=combustion_distance,
        aspects=_aspected_houses(planet_key, planet_sign),
    )


def _dignity(
    is_exalted: bool,
    is_debilitated: bool,
    is_moolatrikona: bool,
    is_own_sign: bool,
) -> str:
    if is_exalted:
        return "exalted"
    if is_debilitated:
        return "debilitated"
    if is_moolatrikona:
        return "moolatrikona"
    if is_own_sign:
        return "own_sign"
    return "neutral"


def _combustion_distance(
    planet_key: str,
    planet_longitude: float,
    sun_longitude: float,
) -> float | None:
    orb = COMBUSTION_ORBS.get(planet_key)
    if orb is None:
        return None
    distance = abs(normalize_degrees(planet_longitude - sun_longitude))
    shortest_distance = min(distance, 360.0 - distance)
    if shortest_distance <= orb:
        return shortest_distance
    return None


def _aspected_houses(planet_key: str, planet_sign: int) -> list[int]:
    offsets = SPECIAL_ASPECT_OFFSETS.get(planet_key, [7])
    return [((planet_sign + offset - 1) % 12) + 1 for offset in offsets]
