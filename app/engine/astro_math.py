from app.core.constants import NAKSHATRAS, SIGNS

FULL_CIRCLE = 360.0
SIGN_SIZE = 30.0
NAKSHATRA_SIZE = FULL_CIRCLE / 27.0
PADA_SIZE = NAKSHATRA_SIZE / 4.0


def normalize_degrees(value: float) -> float:
    return value % FULL_CIRCLE


def sign_index(longitude: float) -> int:
    return int(normalize_degrees(longitude) // SIGN_SIZE)


def sign_name(longitude: float) -> str:
    return SIGNS[sign_index(longitude)]


def degrees_in_sign(longitude: float) -> float:
    return normalize_degrees(longitude) % SIGN_SIZE


def nakshatra_name(longitude: float) -> str:
    return NAKSHATRAS[int(normalize_degrees(longitude) // NAKSHATRA_SIZE)]


def nakshatra_pada(longitude: float) -> int:
    return int((normalize_degrees(longitude) % NAKSHATRA_SIZE) // PADA_SIZE) + 1


def whole_sign_house(longitude: float, ascendant_longitude: float) -> int:
    asc_sign = sign_index(ascendant_longitude)
    body_sign = sign_index(longitude)
    return ((body_sign - asc_sign) % 12) + 1
