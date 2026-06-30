from dataclasses import dataclass

from app.core.constants import PLANETARY_RULERSHIPS, PLANETS

HOUSE_CATEGORIES = {
    1: ["kendra", "trikona"],
    2: ["maraka"],
    3: ["upachaya"],
    4: ["kendra"],
    5: ["trikona"],
    6: ["dusthana", "upachaya"],
    7: ["kendra", "maraka"],
    8: ["dusthana"],
    9: ["trikona"],
    10: ["kendra", "upachaya"],
    11: ["upachaya"],
    12: ["dusthana"],
}

NATURAL_NATURE = {
    "sun": "malefic",
    "moon": "benefic",
    "mars": "malefic",
    "mercury": "mixed",
    "jupiter": "benefic",
    "venus": "benefic",
    "saturn": "malefic",
    "rahu": "malefic",
    "ketu": "malefic",
}


@dataclass(frozen=True)
class PlanetClassification:
    planet_key: str
    natural_nature: str
    functional_nature: str
    ruled_houses: list[int]
    reasons: list[str]


@dataclass(frozen=True)
class HouseClassification:
    house: int
    categories: list[str]


@dataclass(frozen=True)
class ChartClassification:
    planets: list[PlanetClassification]
    houses: list[HouseClassification]


def classify_chart(house_signs: dict[int, int]) -> ChartClassification:
    return ChartClassification(
        planets=[_planet_classification(planet_key, house_signs) for planet_key in PLANETS],
        houses=[
            HouseClassification(house=house, categories=HOUSE_CATEGORIES[house])
            for house in range(1, 13)
        ],
    )


def _planet_classification(
    planet_key: str,
    house_signs: dict[int, int],
) -> PlanetClassification:
    ruled_houses = _ruled_houses(planet_key, house_signs)
    natural_nature = NATURAL_NATURE[planet_key]
    functional_nature = _functional_nature(planet_key, ruled_houses)
    return PlanetClassification(
        planet_key=planet_key,
        natural_nature=natural_nature,
        functional_nature=functional_nature,
        ruled_houses=ruled_houses,
        reasons=_reasons(planet_key, natural_nature, functional_nature, ruled_houses),
    )


def _ruled_houses(planet_key: str, house_signs: dict[int, int]) -> list[int]:
    ruled_signs = PLANETARY_RULERSHIPS.get(planet_key, [])
    return [
        house
        for house, sign in house_signs.items()
        if sign in ruled_signs
    ]


def _functional_nature(planet_key: str, ruled_houses: list[int]) -> str:
    if planet_key in {"rahu", "ketu"}:
        return "shadow"
    if any(house in {5, 9} for house in ruled_houses):
        return "functional_benefic"
    if any(house in {6, 8, 12} for house in ruled_houses):
        return "functional_malefic"
    if any(house in {2, 7} for house in ruled_houses):
        return "maraka"
    return "neutral"


def _reasons(
    planet_key: str,
    natural_nature: str,
    functional_nature: str,
    ruled_houses: list[int],
) -> list[str]:
    reasons = [f"{PLANETS[planet_key]} is naturally {natural_nature}."]
    if ruled_houses:
        houses = ", ".join(str(house) for house in ruled_houses)
        reasons.append(f"{PLANETS[planet_key]} rules house(s): {houses}.")
    else:
        reasons.append(f"{PLANETS[planet_key]} does not own a sign in classical rulership.")
    reasons.append(f"Functional classification is {functional_nature}.")
    return reasons
