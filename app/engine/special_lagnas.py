from dataclasses import dataclass
from datetime import datetime

from app.core.constants import PLANETARY_RULERSHIPS
from app.engine.astro_math import SIGN_SIZE, normalize_degrees, sign_index
from app.engine.divisional_charts import divisional_longitude

RULER_BY_SIGN = {
    sign: planet_key
    for planet_key, signs in PLANETARY_RULERSHIPS.items()
    for sign in signs
}
JAIMINI_KARAKA_PLANETS = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn")
JAIMINI_KARAKAS = (
    ("atmakaraka", "Atmakaraka"),
    ("amatyakaraka", "Amatyakaraka"),
    ("bhratrikaraka", "Bhratrikaraka"),
    ("matrikaraka", "Matrikaraka"),
    ("putrakaraka", "Putrakaraka"),
    ("gnatikaraka", "Gnatikaraka"),
    ("darakaraka", "Darakaraka"),
)


@dataclass(frozen=True)
class SpecialLagna:
    key: str
    name: str
    longitude: float
    sign_index: int
    house: int
    factors: list[str]


@dataclass(frozen=True)
class ArudhaPada:
    key: str
    name: str
    source_house: int
    source_sign_index: int
    lord_key: str
    lord_sign_index: int
    longitude: float
    sign_index: int
    house: int
    is_exception_applied: bool
    aliases: list[str]
    factors: list[str]


@dataclass(frozen=True)
class JaiminiKaraka:
    key: str
    name: str
    planet_key: str
    degree_in_sign: float
    rank: int
    factors: list[str]


def calculate_jaimini_karakas(
    planet_longitudes: dict[str, float],
) -> list[JaiminiKaraka]:
    ranked_planets = sorted(
        JAIMINI_KARAKA_PLANETS,
        key=lambda planet_key: planet_longitudes[planet_key] % SIGN_SIZE,
        reverse=True,
    )
    return [
        JaiminiKaraka(
            key=karaka_key,
            name=karaka_name,
            planet_key=planet_key,
            degree_in_sign=planet_longitudes[planet_key] % SIGN_SIZE,
            rank=index + 1,
            factors=[
                "Seven-karaka Jaimini scheme using Sun through Saturn.",
                "Planets are ranked by sidereal degree within their current sign.",
            ],
        )
        for index, ((karaka_key, karaka_name), planet_key) in enumerate(
            zip(JAIMINI_KARAKAS, ranked_planets, strict=True)
        )
    ]


def calculate_arudha_padas(
    ascendant_sign: int,
    planet_signs: dict[str, int],
) -> list[ArudhaPada]:
    return [
        calculate_arudha_pada(source_house, ascendant_sign, planet_signs)
        for source_house in range(1, 13)
    ]


def calculate_arudha_pada(
    source_house: int,
    ascendant_sign: int,
    planet_signs: dict[str, int],
) -> ArudhaPada:
    source_sign = (ascendant_sign + source_house - 1) % 12
    sign, is_exception_applied = _arudha_sign_with_exception(source_sign, planet_signs)
    lord_key = RULER_BY_SIGN[source_sign]
    aliases = []
    if source_house == 1:
        aliases.append("AL")
    if source_house == 12:
        aliases.append("UL")
    return ArudhaPada(
        key=f"A{source_house}",
        name=f"Arudha Pada {source_house}",
        source_house=source_house,
        source_sign_index=source_sign,
        lord_key=lord_key,
        lord_sign_index=planet_signs[lord_key],
        longitude=sign * SIGN_SIZE,
        sign_index=sign,
        house=_house_from_sign(sign, ascendant_sign),
        is_exception_applied=is_exception_applied,
        aliases=aliases,
        factors=[
            f"Calculated as the arudha pada of house {source_house}.",
            "Count from the source sign to its lord, then count the same distance from the lord.",
            "If the pada falls in the source sign or seventh from it, use the tenth from the lord.",
        ],
    )


def calculate_arudha_lagna(
    ascendant_sign: int,
    planet_signs: dict[str, int],
) -> SpecialLagna:
    sign = _arudha_sign(ascendant_sign, planet_signs)
    return _lagna(
        key="arudha_lagna",
        name="Arudha Lagna",
        sign=sign,
        ascendant_sign=ascendant_sign,
        factors=[
            "Calculated as the pada of the ascendant sign.",
            "If the pada falls in the source sign or seventh from it, the tenth from the lord is used.",
        ],
    )


def calculate_upapada_lagna(
    ascendant_sign: int,
    planet_signs: dict[str, int],
) -> SpecialLagna:
    twelfth_sign = (ascendant_sign + 11) % 12
    sign = _arudha_sign(twelfth_sign, planet_signs)
    return _lagna(
        key="upapada_lagna",
        name="Upapada Lagna",
        sign=sign,
        ascendant_sign=ascendant_sign,
        factors=[
            "Calculated as the arudha pada of the twelfth house.",
            "The same source/seventh exception rule used for Arudha Lagna is applied.",
        ],
    )


def calculate_karakamsha_lagna(
    ascendant_sign: int,
    planet_longitudes: dict[str, float],
) -> tuple[SpecialLagna, str]:
    atmakaraka = calculate_jaimini_karakas(planet_longitudes)[0].planet_key
    navamsa_longitude = divisional_longitude(planet_longitudes[atmakaraka], "D9")
    sign = sign_index(navamsa_longitude)
    return (
        _lagna(
            key="karakamsha_lagna",
            name="Karakamsha Lagna",
            sign=sign,
            ascendant_sign=ascendant_sign,
            factors=[
                f"Atmakaraka is {atmakaraka}.",
                "Karakamsha is the Navamsa sign occupied by the Atmakaraka.",
            ],
        ),
        atmakaraka,
    )


def calculate_varnada_lagna(
    ascendant_sign: int,
    hora_lagna_sign: int,
) -> SpecialLagna:
    sign = (ascendant_sign + hora_lagna_sign) % 12
    return _lagna(
        key="varnada_lagna",
        name="Varnada Lagna",
        sign=sign,
        ascendant_sign=ascendant_sign,
        factors=[
            "Preliminary Varnada Lagna derived from ascendant sign and Hora Lagna sign.",
            "This endpoint keeps the formula versioned for later tradition-specific refinement.",
        ],
    )


def calculate_hora_lagna(
    birth_datetime: datetime,
    ascendant_longitude: float,
) -> SpecialLagna:
    elapsed_hours = _elapsed_hours(birth_datetime)
    longitude = normalize_degrees(ascendant_longitude + elapsed_hours * SIGN_SIZE)
    sign = sign_index(longitude)
    return SpecialLagna(
        key="hora_lagna",
        name="Hora Lagna",
        longitude=longitude,
        sign_index=sign,
        house=_house_from_sign(sign, sign_index(ascendant_longitude)),
        factors=[
            "Preliminary Hora Lagna advances one sign per elapsed civil hour after midnight.",
            "A sunrise-based variant can be added as a later formula option.",
        ],
    )


def calculate_ghatika_lagna(
    birth_datetime: datetime,
    ascendant_longitude: float,
) -> SpecialLagna:
    elapsed_ghatis = _elapsed_hours(birth_datetime) * 2.5
    longitude = normalize_degrees(ascendant_longitude + elapsed_ghatis * SIGN_SIZE)
    sign = sign_index(longitude)
    return SpecialLagna(
        key="ghatika_lagna",
        name="Ghatika Lagna",
        longitude=longitude,
        sign_index=sign,
        house=_house_from_sign(sign, sign_index(ascendant_longitude)),
        factors=[
            "Preliminary Ghatika Lagna advances one sign per elapsed ghati after midnight.",
            "A sunrise-based variant can be added as a later formula option.",
        ],
    )


def _arudha_sign(source_sign: int, planet_signs: dict[str, int]) -> int:
    sign, _ = _arudha_sign_with_exception(source_sign, planet_signs)
    return sign


def _arudha_sign_with_exception(
    source_sign: int,
    planet_signs: dict[str, int],
) -> tuple[int, bool]:
    lord_key = RULER_BY_SIGN[source_sign]
    lord_sign = planet_signs[lord_key]
    distance = (lord_sign - source_sign) % 12
    pada_sign = (lord_sign + distance) % 12
    if pada_sign in {source_sign, (source_sign + 6) % 12}:
        return (lord_sign + 9) % 12, True
    return pada_sign, False


def _lagna(
    key: str,
    name: str,
    sign: int,
    ascendant_sign: int,
    factors: list[str],
) -> SpecialLagna:
    return SpecialLagna(
        key=key,
        name=name,
        longitude=sign * SIGN_SIZE,
        sign_index=sign,
        house=_house_from_sign(sign, ascendant_sign),
        factors=factors,
    )


def _house_from_sign(body_sign: int, ascendant_sign: int) -> int:
    return ((body_sign - ascendant_sign) % 12) + 1


def _elapsed_hours(value: datetime) -> float:
    return value.hour + value.minute / 60 + value.second / 3600 + value.microsecond / 3_600_000_000
