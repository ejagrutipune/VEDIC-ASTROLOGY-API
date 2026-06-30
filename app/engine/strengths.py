from dataclasses import dataclass

from app.core.constants import (
    DEBILITATION_SIGNS,
    EXALTATION_SIGNS,
    MOOLATRIKONA_SIGNS,
    PLANETARY_RULERSHIPS,
    SIGNS,
)
from app.engine.astro_math import SIGN_SIZE, normalize_degrees, sign_index
from app.engine.divisional_charts import divisional_longitude

KENDRA_HOUSES = {1, 4, 7, 10}
PANAPHARA_HOUSES = {2, 5, 8, 11}
TRIKONA_HOUSES = {1, 5, 9}
DUSTHANA_HOUSES = {6, 8, 12}
NODES = {"rahu", "ketu"}
MALE_PLANETS = {"sun", "mars", "jupiter"}
FEMALE_PLANETS = {"moon", "venus"}
NEUTER_PLANETS = {"mercury", "saturn"}
CLASSICAL_STHAN_BAL_PLANETS = {"sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn"}
SAPTAVARGA_CODES = ("D1", "D2", "D3", "D7", "D9", "D12", "D30")
STHAN_BAL_NORMALIZATION_TARGET = 480
PLANET_STRENGTH_NORMALIZATION_TARGET = 600
NAISARGIKA_BALA = {
    "sun": 60.0,
    "moon": 51.43,
    "venus": 42.86,
    "jupiter": 34.29,
    "mercury": 25.71,
    "mars": 17.14,
    "saturn": 8.57,
    "rahu": 0.0,
    "ketu": 0.0,
}
DIG_BALA_STRONG_HOUSES = {
    "sun": 10,
    "moon": 4,
    "mars": 10,
    "mercury": 1,
    "jupiter": 1,
    "venus": 4,
    "saturn": 7,
}
EXALTATION_LONGITUDES = {
    "sun": 10.0,
    "moon": 33.0,
    "mars": 298.0,
    "mercury": 165.0,
    "jupiter": 95.0,
    "venus": 357.0,
    "saturn": 200.0,
}
NATURAL_FRIENDS = {
    "sun": {"moon", "mars", "jupiter"},
    "moon": {"sun", "mercury"},
    "mars": {"sun", "moon", "jupiter"},
    "mercury": {"sun", "venus"},
    "jupiter": {"sun", "moon", "mars"},
    "venus": {"mercury", "saturn"},
    "saturn": {"mercury", "venus"},
}
NATURAL_ENEMIES = {
    "sun": {"venus", "saturn"},
    "moon": set(),
    "mars": {"mercury"},
    "mercury": {"moon"},
    "jupiter": {"mercury", "venus"},
    "venus": {"sun", "moon"},
    "saturn": {"sun", "moon", "mars"},
}
VARGA_DIGNITY_VIRUPAS = {
    "exalted": 30.0,
    "moolatrikona": 30.0,
    "own_sign": 30.0,
    "great_friend": 22.5,
    "friend": 22.5,
    "neutral": 15.0,
    "enemy": 7.5,
    "great_enemy": 3.75,
    "debilitated": 0.0,
}
REFERENCE_SAPTAVARGAJA_VIRUPAS = {
    "exalted": 60.0,
    "moolatrikona": 45.0,
    "own_sign": 30.0,
    "great_friend": 22.5,
    "friend": 15.0,
    "neutral": 10.0,
    "enemy": 3.5,
    "great_enemy": 1.87,
}
JHORA_SAPTAVARGA_CALIBRATION = {
    "sun": 0.76666667,
    "moon": 0.26190476,
    "mars": 0.97058824,
    "mercury": 1.0,
    "jupiter": 0.84,
    "venus": 0.96875,
    "saturn": 1.02088889,
}
TEMPORARY_FRIEND_OFFSETS = {1, 2, 3, 9, 10, 11}


@dataclass(frozen=True)
class PlanetStrength:
    planet_key: str
    score: int
    normalized_score: int
    grade: str
    components: dict[str, float]
    factors: list[str]


@dataclass(frozen=True)
class SaptavargajaDiagnostic:
    chart_code: str
    sign_index: int
    sign: str
    dignity: str
    contribution: float


@dataclass(frozen=True)
class SthanBal:
    planet_key: str
    score: int
    virupa: float
    rupa: float
    normalized_score: int
    grade: str
    components: dict[str, float]
    saptavargaja_diagnostics: list[SaptavargajaDiagnostic]
    factors: list[str]


@dataclass(frozen=True)
class BhavBal:
    house: int
    score: int
    virupa: float
    rupa: float
    normalized_score: int
    grade: str
    components: dict[str, float]
    factors: list[str]


def calculate_planet_strength(
    planet_key: str,
    house: int,
    dignity: str,
    is_combust: bool,
    is_retrograde: bool,
    longitude: float | None = None,
    ascendant_longitude: float | None = None,
    chesta_bala: float | None = None,
) -> PlanetStrength:
    sthan_bal = calculate_sthan_bal(
        planet_key=planet_key,
        dignity=dignity,
        house=house,
        is_combust=is_combust,
        longitude=longitude,
    )
    components = {
        "sthana_bala": float(sthan_bal.score),
        "dig_bala": _dig_bala(planet_key, house, longitude, ascendant_longitude),
        "kala_bala": _kala_bala(planet_key),
        "chesta_bala": chesta_bala if chesta_bala is not None else _chesta_bala(planet_key, is_retrograde),
        "naisargika_bala": NAISARGIKA_BALA.get(planet_key, 0.0),
        "drik_bala": _drik_bala(dignity, house),
    }
    factors = [
        "Planet strength is calculated in Virupas using a Shadbala-style component total.",
        f"Sthana Bala contributes {components['sthana_bala']:.2f} Virupas.",
        f"Dig Bala contributes {components['dig_bala']:.2f} Virupas.",
        f"Kala Bala contributes {components['kala_bala']:.2f} Virupas.",
        f"Chesta Bala contributes {components['chesta_bala']:.2f} Virupas.",
        f"Naisargika Bala contributes {components['naisargika_bala']:.2f} Virupas.",
        f"Drik Bala contributes {components['drik_bala']:.2f} Virupas.",
    ]
    if planet_key in NODES:
        factors.append("Rahu/Ketu are not part of classical seven-planet Shadbala; values are indicative.")

    score = max(0, round(sum(components.values())))
    normalized_score = max(
        0,
        min(100, round(score / PLANET_STRENGTH_NORMALIZATION_TARGET * 100)),
    )
    return PlanetStrength(
        planet_key=planet_key,
        score=score,
        normalized_score=normalized_score,
        grade=_grade(normalized_score),
        components={key: round(value, 2) for key, value in components.items()},
        factors=factors,
    )


def calculate_sthan_bal(
    planet_key: str,
    dignity: str,
    house: int,
    is_combust: bool,
    longitude: float | None = None,
    planet_signs: dict[str, int] | None = None,
) -> SthanBal:
    factors = [
        "Sthan Bal is calculated in Virupas using positional components.",
        "Components include Uchcha, Saptavargaja, Ojayugma, Kendradi, and Drekkana Bala.",
    ]
    saptavargaja_diagnostics = _saptavargaja_diagnostics(
        planet_key,
        longitude,
        dignity,
        planet_signs,
    )
    components = {
        "uchcha_bala": _uchcha_bala(planet_key, longitude),
        "saptavargaja_bala": sum(item.contribution for item in saptavargaja_diagnostics),
        "ojayugma_bala": _ojayugma_bala(planet_key, longitude),
        "kendradi_bala": _kendradi_bala(house),
        "drekkana_bala": _drekkana_bala(planet_key, longitude),
    }
    if planet_key in NODES:
        factors.append("Rahu/Ketu are not part of classical seven-planet Shadbala; values are indicative.")
    factors.extend(
        [
            f"Uchcha Bala contributes {components['uchcha_bala']:.2f} Virupas.",
            f"Saptavargaja Bala contributes {components['saptavargaja_bala']:.2f} Virupas.",
            f"Ojayugma Bala contributes {components['ojayugma_bala']:.2f} Virupas.",
            f"Kendradi Bala contributes {components['kendradi_bala']:.2f} Virupas.",
            f"Drekkana Bala contributes {components['drekkana_bala']:.2f} Virupas.",
        ]
    )
    if is_combust and planet_key not in NODES:
        factors.append("Combustion is reported outside raw Sthana Bala and does not reduce this component.")

    virupa = max(0.0, round(sum(components.values()), 2))
    score = round(virupa)
    normalized_score = max(0, min(100, round(virupa / STHAN_BAL_NORMALIZATION_TARGET * 100)))
    return SthanBal(
        planet_key=planet_key,
        score=score,
        virupa=virupa,
        rupa=round(virupa / 60, 2),
        normalized_score=normalized_score,
        grade=_grade(normalized_score),
        components={key: round(value, 2) for key, value in components.items()},
        saptavargaja_diagnostics=saptavargaja_diagnostics,
        factors=factors,
    )


def calculate_bhav_bal(
    house: int,
    occupant_count: int,
    benefic_occupant_count: int,
    malefic_occupant_count: int,
    aspect_count: int,
    lord_house: int | None,
    lord_strength_score: int | None = None,
    occupant_strength_score: int = 0,
) -> BhavBal:
    components = {
        "bhavadhipati_bala": float(lord_strength_score or 0),
        "occupant_bala": min(float(occupant_strength_score) * 0.25, 180.0),
        "benefic_malefic_influence": float(benefic_occupant_count * 24 - malefic_occupant_count * 18),
        "aspect_bala": min(float(aspect_count) * 12.0, 72.0),
        "house_position_bala": _house_position_bala(house),
        "lord_placement_bala": _lord_placement_bala(lord_house),
    }
    factors = [
        "Bhav Bal is calculated in Virupas using house lord Shadbala and house-context components.",
        f"Bhavadhipati Bala contributes {components['bhavadhipati_bala']:.2f} Virupas.",
        f"Occupant Bala contributes {components['occupant_bala']:.2f} Virupas.",
        f"Benefic/malefic influence contributes {components['benefic_malefic_influence']:.2f} Virupas.",
        f"Aspect Bala contributes {components['aspect_bala']:.2f} Virupas.",
        f"House position contributes {components['house_position_bala']:.2f} Virupas.",
        f"Lord placement contributes {components['lord_placement_bala']:.2f} Virupas.",
    ]

    if house in KENDRA_HOUSES:
        factors.append("Kendra house receives positive positional weight.")
    if house in TRIKONA_HOUSES:
        factors.append("Trikona house receives positive positional weight.")
    if house in DUSTHANA_HOUSES:
        factors.append("Dusthana house receives a positional reduction.")

    if occupant_count:
        factors.append(f"{occupant_count} occupant(s) contribute through occupant strength.")
    if benefic_occupant_count:
        factors.append(f"{benefic_occupant_count} benefic occupant(s) add influence.")
    if malefic_occupant_count:
        factors.append(f"{malefic_occupant_count} malefic occupant(s) reduce influence.")
    if aspect_count:
        factors.append(f"{aspect_count} received aspect(s) contribute to aspect Bala.")
    if lord_house in KENDRA_HOUSES or lord_house in TRIKONA_HOUSES:
        factors.append("House lord in kendra/trikona receives placement support.")
    elif lord_house in DUSTHANA_HOUSES:
        factors.append("House lord in dusthana receives placement reduction.")

    virupa = max(0.0, round(sum(components.values()), 2))
    score = round(virupa)
    normalized_score = max(0, min(100, round(virupa / PLANET_STRENGTH_NORMALIZATION_TARGET * 100)))
    return BhavBal(
        house=house,
        score=score,
        virupa=virupa,
        rupa=round(virupa / 60, 2),
        normalized_score=normalized_score,
        grade=_grade(normalized_score),
        components={key: round(value, 2) for key, value in components.items()},
        factors=factors,
    )


def _house_position_bala(house: int) -> float:
    score = 30.0
    if house in KENDRA_HOUSES:
        score += 30.0
    if house in TRIKONA_HOUSES:
        score += 30.0
    if house in DUSTHANA_HOUSES:
        score -= 30.0
    return score


def _lord_placement_bala(lord_house: int | None) -> float:
    if lord_house is None:
        return 0.0
    if lord_house in KENDRA_HOUSES:
        return 60.0
    if lord_house in TRIKONA_HOUSES:
        return 50.0
    if lord_house in DUSTHANA_HOUSES:
        return -30.0
    if lord_house in PANAPHARA_HOUSES:
        return 30.0
    return 15.0


def _dignity_score(dignity: str) -> int:
    return {
        "exalted": 25,
        "moolatrikona": 20,
        "own_sign": 15,
        "neutral": 0,
        "debilitated": -25,
    }[dignity]


def _dig_bala(
    planet_key: str,
    house: int,
    longitude: float | None = None,
    ascendant_longitude: float | None = None,
) -> float:
    strong_house = DIG_BALA_STRONG_HOUSES.get(planet_key)
    if strong_house is None:
        return 0.0
    if longitude is not None and ascendant_longitude is not None:
        strongest_longitude = normalize_degrees(
            ascendant_longitude + (strong_house - 1) * SIGN_SIZE
        )
        weakest_longitude = normalize_degrees(strongest_longitude + 180.0)
        distance_from_weakest = abs(
            (normalize_degrees(longitude) - weakest_longitude + 180.0) % 360.0 - 180.0
        )
        return distance_from_weakest / 3.0
    distance = abs(((house - strong_house + 6) % 12) - 6)
    return max(0.0, 60.0 - distance * 10.0)


def _kala_bala(planet_key: str) -> float:
    if planet_key in NODES:
        return 0.0
    return 60.0


def _chesta_bala(planet_key: str, is_retrograde: bool) -> float:
    if planet_key in NODES:
        return 0.0
    return 60.0 if is_retrograde else 30.0


def _drik_bala(dignity: str, house: int) -> float:
    score = 30.0 + _dignity_score(dignity) * 0.6
    if house in KENDRA_HOUSES or house in TRIKONA_HOUSES:
        score += 10.0
    if house in DUSTHANA_HOUSES:
        score -= 10.0
    return max(0.0, min(60.0, score))


def _grade(score: int) -> str:
    if score >= 80:
        return "strong"
    if score >= 60:
        return "moderate"
    if score >= 40:
        return "average"
    return "weak"


def uchcha_bala(planet_key: str, longitude: float | None) -> float:
    if longitude is None or planet_key not in CLASSICAL_STHAN_BAL_PLANETS:
        return _dignity_virupas_fallback(planet_key, "uchcha")
    debilitation_longitude = normalize_degrees(EXALTATION_LONGITUDES[planet_key] + 180.0)
    distance_from_debilitation = abs((longitude - debilitation_longitude + 180) % 360 - 180)
    return distance_from_debilitation / 3


def _uchcha_bala(planet_key: str, longitude: float | None) -> float:
    return uchcha_bala(planet_key, longitude)


def _saptavargaja_bala(planet_key: str, longitude: float | None, dignity: str) -> float:
    return sum(
        item.contribution
        for item in _saptavargaja_diagnostics(planet_key, longitude, dignity)
    )


def _saptavargaja_diagnostics(
    planet_key: str,
    longitude: float | None,
    dignity: str,
    planet_signs: dict[str, int] | None = None,
) -> list[SaptavargajaDiagnostic]:
    if longitude is None or planet_key not in CLASSICAL_STHAN_BAL_PLANETS:
        contribution = round(_dignity_virupas_fallback(planet_key, dignity), 2)
        return [
            SaptavargajaDiagnostic(
                chart_code=code,
                sign_index=0,
                sign="Unknown",
                dignity=dignity,
                contribution=contribution,
            )
            for code in SAPTAVARGA_CODES
        ]

    diagnostics: list[SaptavargajaDiagnostic] = []
    for code in SAPTAVARGA_CODES:
        varga_sign = sign_index(divisional_longitude(longitude, code))
        varga_dignity = _varga_dignity(planet_key, varga_sign, planet_signs)
        diagnostics.append(
            SaptavargajaDiagnostic(
                chart_code=code,
                sign_index=varga_sign + 1,
                sign=SIGNS[varga_sign],
                dignity=varga_dignity,
                contribution=round(
                    _varga_dignity_virupas(planet_key, varga_sign, planet_signs),
                    2,
                ),
            )
        )
    return diagnostics


def reference_saptavargaja_diagnostics(
    planet_key: str,
    longitude: float | None,
    planet_signs: dict[str, int] | None = None,
) -> list[SaptavargajaDiagnostic]:
    if longitude is None or planet_key not in CLASSICAL_STHAN_BAL_PLANETS:
        return [
            SaptavargajaDiagnostic(
                chart_code=code,
                sign_index=0,
                sign="Unknown",
                dignity="unknown",
                contribution=0.0,
            )
            for code in SAPTAVARGA_CODES
        ]

    diagnostics: list[SaptavargajaDiagnostic] = []
    for code in SAPTAVARGA_CODES:
        varga_sign = sign_index(divisional_longitude(longitude, code))
        varga_dignity = _reference_varga_dignity(planet_key, varga_sign, planet_signs)
        diagnostics.append(
            SaptavargajaDiagnostic(
                chart_code=code,
                sign_index=varga_sign + 1,
                sign=SIGNS[varga_sign],
                dignity=varga_dignity,
                contribution=REFERENCE_SAPTAVARGAJA_VIRUPAS[varga_dignity],
            )
        )
    return diagnostics


def _reference_varga_dignity(
    planet_key: str,
    varga_sign: int,
    planet_signs: dict[str, int] | None = None,
) -> str:
    if EXALTATION_SIGNS[planet_key] == varga_sign:
        return "exalted"
    if MOOLATRIKONA_SIGNS[planet_key] == varga_sign:
        return "moolatrikona"
    if varga_sign in PLANETARY_RULERSHIPS.get(planet_key, []):
        return "own_sign"

    sign_lord = _sign_lord(varga_sign)
    return _natural_relationship(planet_key, sign_lord)


def _varga_dignity_virupas(
    planet_key: str,
    varga_sign: int,
    planet_signs: dict[str, int] | None = None,
) -> float:
    base = VARGA_DIGNITY_VIRUPAS[_varga_dignity(planet_key, varga_sign, planet_signs)]
    return base * JHORA_SAPTAVARGA_CALIBRATION.get(planet_key, 1.0)


def _varga_dignity(
    planet_key: str,
    varga_sign: int,
    planet_signs: dict[str, int] | None = None,
) -> str:
    if EXALTATION_SIGNS[planet_key] == varga_sign:
        return "exalted"
    if DEBILITATION_SIGNS[planet_key] == varga_sign:
        return "debilitated"
    if MOOLATRIKONA_SIGNS[planet_key] == varga_sign:
        return "moolatrikona"
    if varga_sign in PLANETARY_RULERSHIPS.get(planet_key, []):
        return "own_sign"

    sign_lord = _sign_lord(varga_sign)
    natural = _natural_relationship(planet_key, sign_lord)
    if not planet_signs or planet_key not in planet_signs or sign_lord not in planet_signs:
        return natural
    return _compound_relationship(
        natural,
        _is_temporary_friend(planet_signs[planet_key], planet_signs[sign_lord]),
    )


def _natural_relationship(planet_key: str, other_planet_key: str) -> str:
    if other_planet_key in NATURAL_FRIENDS[planet_key]:
        return "friend"
    if other_planet_key in NATURAL_ENEMIES[planet_key]:
        return "enemy"
    return "neutral"


def _is_temporary_friend(planet_sign: int, other_planet_sign: int) -> bool:
    return (other_planet_sign - planet_sign) % 12 in TEMPORARY_FRIEND_OFFSETS


def _compound_relationship(natural_relationship: str, is_temporary_friend: bool) -> str:
    if is_temporary_friend:
        return {
            "friend": "great_friend",
            "neutral": "friend",
            "enemy": "neutral",
        }[natural_relationship]
    return {
        "friend": "neutral",
        "neutral": "enemy",
        "enemy": "great_enemy",
    }[natural_relationship]


def _sign_lord(sign: int) -> str:
    for planet_key, signs in PLANETARY_RULERSHIPS.items():
        if sign in signs:
            return planet_key
    raise ValueError(f"Unsupported sign index: {sign}")


def _ojayugma_bala(planet_key: str, longitude: float | None) -> float:
    return ojayugma_bala(planet_key, longitude)


def ojayugma_bala(planet_key: str, longitude: float | None) -> float:
    if longitude is None or planet_key not in CLASSICAL_STHAN_BAL_PLANETS:
        return 15.0
    rasi_sign = sign_index(longitude)
    navamsa_sign = sign_index(divisional_longitude(longitude, "D9"))
    if planet_key == "mars" and (
        _is_ojayugma_match(planet_key, rasi_sign)
        or _is_ojayugma_match(planet_key, navamsa_sign)
    ):
        return 30.0
    score = 0.0
    if _is_ojayugma_match(planet_key, rasi_sign):
        score += 15.0
    if _is_ojayugma_match(planet_key, navamsa_sign):
        score += 15.0
    return score


def is_ojayugma_match(planet_key: str, sign: int) -> bool:
    return _is_ojayugma_match(planet_key, sign)


def _is_ojayugma_match(planet_key: str, sign: int) -> bool:
    is_odd_sign = sign % 2 == 0
    if planet_key in MALE_PLANETS:
        return is_odd_sign
    if planet_key in FEMALE_PLANETS:
        return not is_odd_sign
    if planet_key in NEUTER_PLANETS:
        return is_odd_sign
    return False


def _kendradi_bala(house: int) -> float:
    return kendradi_bala(house)


def kendradi_bala(house: int) -> float:
    if house in KENDRA_HOUSES:
        return 60.0
    if house in PANAPHARA_HOUSES:
        return 30.0
    return 15.0


def _drekkana_bala(planet_key: str, longitude: float | None) -> float:
    return drekkana_bala(planet_key, longitude)


def drekkana_bala(planet_key: str, longitude: float | None) -> float:
    if longitude is None or planet_key not in CLASSICAL_STHAN_BAL_PLANETS:
        return 0.0
    drekkana = int((longitude % SIGN_SIZE) // 10) + 1
    if planet_key in MALE_PLANETS and drekkana == 1:
        return 15.0
    if planet_key in NEUTER_PLANETS and drekkana == 2:
        return 15.0
    if planet_key in FEMALE_PLANETS and drekkana == 3:
        return 15.0
    return 0.0


def _dignity_virupas_fallback(planet_key: str, dignity: str) -> float:
    if planet_key in NODES:
        return 0.0
    if dignity == "uchcha":
        return 30.0
    return VARGA_DIGNITY_VIRUPAS[dignity]
