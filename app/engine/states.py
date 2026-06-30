from dataclasses import dataclass

from app.engine.astro_math import degrees_in_sign, sign_index


@dataclass(frozen=True)
class PlanetState:
    planet_key: str
    age_avastha: str
    dignity_state: str
    degree_in_sign: float
    factors: list[str]


def calculate_planet_state(
    planet_key: str,
    longitude: float,
    dignity: str,
) -> PlanetState:
    degree = degrees_in_sign(longitude)
    age_avastha = _age_avastha(degree, sign_index(longitude))
    dignity_state = _dignity_state(dignity)
    return PlanetState(
        planet_key=planet_key,
        age_avastha=age_avastha,
        dignity_state=dignity_state,
        degree_in_sign=degree,
        factors=[
            f"Planet is at {degree:.2f} degrees within its sign.",
            f"Age avastha is {age_avastha}.",
            f"Dignity state is {dignity_state}.",
        ],
    )


def _age_avastha(degree: float, sign: int) -> str:
    sequence = ["bala", "kumara", "yuva", "vriddha", "mrita"]
    if sign % 2 == 1:
        sequence = list(reversed(sequence))
    return sequence[min(int(degree // 6), 4)]


def _dignity_state(dignity: str) -> str:
    return {
        "exalted": "deepta",
        "moolatrikona": "svastha",
        "own_sign": "svastha",
        "neutral": "shanta",
        "debilitated": "deena",
    }[dignity]
