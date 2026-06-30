from dataclasses import dataclass

from app.core.constants import PLANETS, SIGNS, SPECIAL_ASPECT_OFFSETS

NODES = {"rahu", "ketu"}


@dataclass(frozen=True)
class PlanetAspect:
    source_key: str
    source: str
    target_key: str
    target: str
    aspect: str
    source_house: int
    target_house: int
    target_sign: str


@dataclass(frozen=True)
class PlanetConjunction:
    house: int
    sign: str
    planets: list[str]
    planet_keys: list[str]


@dataclass(frozen=True)
class PlanetRelationships:
    conjunctions: list[PlanetConjunction]
    aspects: list[PlanetAspect]


def analyze_relationships(
    planet_houses: dict[str, int],
    planet_signs: dict[str, int],
) -> PlanetRelationships:
    return PlanetRelationships(
        conjunctions=_conjunctions(planet_houses, planet_signs),
        aspects=_aspects(planet_houses, planet_signs),
    )


def _conjunctions(
    planet_houses: dict[str, int],
    planet_signs: dict[str, int],
) -> list[PlanetConjunction]:
    conjunctions: list[PlanetConjunction] = []
    for house in range(1, 13):
        planet_keys = [
            planet_key
            for planet_key, planet_house in planet_houses.items()
            if planet_house == house
        ]
        if len(planet_keys) < 2:
            continue
        sign_index = planet_signs[planet_keys[0]]
        conjunctions.append(
            PlanetConjunction(
                house=house,
                sign=SIGNS[sign_index],
                planets=[PLANETS[planet_key] for planet_key in planet_keys],
                planet_keys=planet_keys,
            )
        )
    return conjunctions


def _aspects(
    planet_houses: dict[str, int],
    planet_signs: dict[str, int],
) -> list[PlanetAspect]:
    aspects: list[PlanetAspect] = []
    for source_key, source_house in planet_houses.items():
        for offset in _aspect_offsets(source_key):
            target_house = ((source_house + offset - 2) % 12) + 1
            for target_key, planet_house in planet_houses.items():
                if source_key == target_key or planet_house != target_house:
                    continue
                aspects.append(
                    PlanetAspect(
                        source_key=source_key,
                        source=PLANETS[source_key],
                        target_key=target_key,
                        target=PLANETS[target_key],
                        aspect=f"{offset}th",
                        source_house=source_house,
                        target_house=target_house,
                        target_sign=SIGNS[planet_signs[target_key]],
                    )
                )
    return aspects


def _aspect_offsets(planet_key: str) -> list[int]:
    if planet_key in NODES:
        return [5, 7, 9]
    return SPECIAL_ASPECT_OFFSETS.get(planet_key, [7])
