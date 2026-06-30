from dataclasses import dataclass
from datetime import datetime

from app.engine.astro_math import normalize_degrees, sign_index, whole_sign_house

SOLAR_OFFSET = 133.33333333333334
UPAKETU_OFFSET = 16.666666666666668
DAY_SEGMENT_RULERS = {
    0: ["moon", "mars", "mercury", "jupiter", "venus", "saturn", "sun", "rahu"],
    1: ["mars", "mercury", "jupiter", "venus", "saturn", "sun", "moon", "rahu"],
    2: ["mercury", "jupiter", "venus", "saturn", "sun", "moon", "mars", "rahu"],
    3: ["jupiter", "venus", "saturn", "sun", "moon", "mars", "mercury", "rahu"],
    4: ["venus", "saturn", "sun", "moon", "mars", "mercury", "jupiter", "rahu"],
    5: ["saturn", "sun", "moon", "mars", "mercury", "jupiter", "venus", "rahu"],
    6: ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu"],
}
NIGHT_SEGMENT_RULERS = {
    weekday: rulers[4:] + rulers[:4]
    for weekday, rulers in DAY_SEGMENT_RULERS.items()
}
SEGMENT_UPAGRAHAS = {
    "saturn": "gulika",
    "jupiter": "yamakantaka",
    "mercury": "ardhaprahara",
    "sun": "kala",
    "mars": "mrityu",
}
UPAGRAHA_NAMES = {
    "mandi": "Mandi",
    "gulika": "Gulika",
    "yamakantaka": "Yamakantaka",
    "ardhaprahara": "Ardhaprahara",
    "kala": "Kala",
    "mrityu": "Mrityu",
    "dhuma": "Dhuma",
    "vyatipata": "Vyatipata",
    "parivesha": "Parivesha",
    "indrachapa": "Indrachapa",
    "upaketu": "Upaketu",
}


@dataclass(frozen=True)
class Upagraha:
    key: str
    name: str
    longitude: float
    sign_index: int
    house: int
    calculation_basis: str
    factors: list[str]


def calculate_upagrahas(
    birth_datetime: datetime,
    ascendant_longitude: float,
    sun_longitude: float,
    segment_longitudes: dict[str, float] | None = None,
) -> list[Upagraha]:
    ascendant_sign = sign_index(ascendant_longitude)
    segment_points = _segment_upagrahas(birth_datetime, ascendant_sign, segment_longitudes)
    solar_points = _solar_upagrahas(sun_longitude, ascendant_sign)
    return [
        segment_points["mandi"],
        segment_points["gulika"],
        segment_points["yamakantaka"],
        segment_points["ardhaprahara"],
        segment_points["kala"],
        segment_points["mrityu"],
        solar_points["dhuma"],
        solar_points["vyatipata"],
        solar_points["parivesha"],
        solar_points["indrachapa"],
        solar_points["upaketu"],
    ]


def _segment_upagrahas(
    birth_datetime: datetime,
    ascendant_sign: int,
    segment_longitudes: dict[str, float] | None,
) -> dict[str, Upagraha]:
    rulers = _segment_rulers(birth_datetime)
    segment_size = 30.0 / 8.0
    values: dict[str, Upagraha] = {}
    for segment_index, ruler in enumerate(rulers):
        key = SEGMENT_UPAGRAHAS.get(ruler)
        if not key:
            continue
        longitude = _segment_longitude(
            key,
            segment_longitudes,
            normalize_degrees(ascendant_sign * 30.0 + segment_index * segment_size),
        )
        calculation_basis = (
            "sunrise_sunset_segment_ascendant"
            if segment_longitudes
            else "preliminary_local_day_night_segment"
        )
        values[key] = _upagraha(
            key=key,
            longitude=longitude,
            ascendant_sign=ascendant_sign,
            calculation_basis=calculation_basis,
            factors=[
                "Calculated from weekday day/night segment rulers.",
                _segment_factor(segment_longitudes),
            ],
        )
    gulika = values["gulika"]
    values["mandi"] = Upagraha(
        key="mandi",
        name=UPAGRAHA_NAMES["mandi"],
        longitude=gulika.longitude,
        sign_index=gulika.sign_index,
        house=gulika.house,
        calculation_basis=gulika.calculation_basis,
        factors=[
            "Mandi is currently calculated at the same point as Gulika.",
            *gulika.factors,
        ],
    )
    return values


def _segment_longitude(
    key: str,
    segment_longitudes: dict[str, float] | None,
    fallback_longitude: float,
) -> float:
    if not segment_longitudes:
        return fallback_longitude
    return segment_longitudes[key]


def _segment_factor(segment_longitudes: dict[str, float] | None) -> str:
    if segment_longitudes:
        return "Uses Ascendant at the sunrise/sunset-based segment midpoint."
    return "Uses local civil day/night fallback when sunrise/sunset segment data is absent."


def _solar_upagrahas(sun_longitude: float, ascendant_sign: int) -> dict[str, Upagraha]:
    dhuma = normalize_degrees(sun_longitude + SOLAR_OFFSET)
    vyatipata = normalize_degrees(360.0 - dhuma)
    parivesha = normalize_degrees(vyatipata + 180.0)
    indrachapa = normalize_degrees(360.0 - parivesha)
    upaketu = normalize_degrees(indrachapa + UPAKETU_OFFSET)
    values = {
        "dhuma": dhuma,
        "vyatipata": vyatipata,
        "parivesha": parivesha,
        "indrachapa": indrachapa,
        "upaketu": upaketu,
    }
    return {
        key: _upagraha(
            key=key,
            longitude=longitude,
            ascendant_sign=ascendant_sign,
            calculation_basis="solar_derived_classical_offset",
            factors=["Calculated from the Sun using standard solar upagraha offsets."],
        )
        for key, longitude in values.items()
    }


def _segment_rulers(birth_datetime: datetime) -> list[str]:
    if 6 <= birth_datetime.hour < 18:
        return DAY_SEGMENT_RULERS[birth_datetime.weekday()]
    return NIGHT_SEGMENT_RULERS[birth_datetime.weekday()]


def _upagraha(
    key: str,
    longitude: float,
    ascendant_sign: int,
    calculation_basis: str,
    factors: list[str],
) -> Upagraha:
    body_sign = sign_index(longitude)
    return Upagraha(
        key=key,
        name=UPAGRAHA_NAMES[key],
        longitude=longitude,
        sign_index=body_sign,
        house=whole_sign_house(longitude, ascendant_sign * 30.0),
        calculation_basis=calculation_basis,
        factors=factors,
    )
