from dataclasses import dataclass

from app.core.constants import PLANETARY_RULERSHIPS, PLANETS, SIGNS, SPECIAL_ASPECT_OFFSETS

NODES = {"rahu", "ketu"}


@dataclass(frozen=True)
class HouseAnalysis:
    house: int
    sign: str
    sign_index: int
    lord_key: str | None
    lord: str | None
    lord_house: int | None
    lord_sign: str | None
    occupants: list[str]
    aspected_by: list[str]


def analyze_houses(
    house_signs: dict[int, int],
    planet_houses: dict[str, int],
    planet_signs: dict[str, int],
) -> list[HouseAnalysis]:
    return [
        _house_analysis(house, house_signs, planet_houses, planet_signs)
        for house in range(1, 13)
    ]


def _house_analysis(
    house: int,
    house_signs: dict[int, int],
    planet_houses: dict[str, int],
    planet_signs: dict[str, int],
) -> HouseAnalysis:
    sign = house_signs[house]
    lord_key = _lord_of_sign(sign)
    return HouseAnalysis(
        house=house,
        sign=SIGNS[sign],
        sign_index=sign,
        lord_key=lord_key,
        lord=PLANETS[lord_key] if lord_key else None,
        lord_house=planet_houses.get(lord_key) if lord_key else None,
        lord_sign=SIGNS[planet_signs[lord_key]] if lord_key else None,
        occupants=[
            PLANETS[planet_key]
            for planet_key, planet_house in planet_houses.items()
            if planet_house == house
        ],
        aspected_by=_aspected_by(house, planet_houses),
    )


def _aspected_by(target_house: int, planet_houses: dict[str, int]) -> list[str]:
    return [
        PLANETS[planet_key]
        for planet_key, source_house in planet_houses.items()
        if _aspects_house(planet_key, source_house, target_house)
    ]


def _aspects_house(planet_key: str, source_house: int, target_house: int) -> bool:
    offsets = SPECIAL_ASPECT_OFFSETS.get(planet_key, [7])
    if planet_key in NODES:
        offsets = [5, 7, 9]
    aspected_houses = {((source_house + offset - 2) % 12) + 1 for offset in offsets}
    return target_house in aspected_houses


def _lord_of_sign(sign: int) -> str | None:
    for planet_key, ruled_signs in PLANETARY_RULERSHIPS.items():
        if sign in ruled_signs:
            return planet_key
    return None
