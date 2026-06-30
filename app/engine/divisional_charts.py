from app.core.constants import SIGNS
from app.engine.astro_math import SIGN_SIZE, degrees_in_sign, normalize_degrees, sign_index

MOVABLE_SIGNS = {0, 3, 6, 9}
FIXED_SIGNS = {1, 4, 7, 10}
SUPPORTED_DIVISIONAL_CHARTS = {
    "D1": "Rashi",
    "D2": "Hora",
    "D3": "Drekkana",
    "D4": "Chaturthamsa",
    "D7": "Saptamsa",
    "D9": "Navamsa",
    "D10": "Dashamsa",
    "D12": "Dwadashamsa",
    "D16": "Shodashamsa",
    "D20": "Vimshamsa",
    "D24": "Chaturvimshamsa",
    "D27": "Bhamsa",
    "D30": "Trimshamsa",
    "D40": "Khavedamsa",
    "D45": "Akshavedamsa",
    "D60": "Shashtiamsa",
}


def divisional_sign_index(longitude: float, chart_code: str) -> int:
    normalized_code = chart_code.upper()
    if normalized_code == "D1":
        return sign_index(longitude)
    if normalized_code == "D2":
        return _hora_sign_index(longitude)
    if normalized_code == "D3":
        return _drekkana_sign_index(longitude)
    if normalized_code == "D4":
        return _chaturthamsa_sign_index(longitude)
    if normalized_code == "D7":
        return _saptamsa_sign_index(longitude)
    if normalized_code == "D9":
        return _navamsa_sign_index(longitude)
    if normalized_code == "D10":
        return _dashamsa_sign_index(longitude)
    if normalized_code == "D12":
        return _dwadashamsa_sign_index(longitude)
    if normalized_code == "D16":
        return _shodashamsa_sign_index(longitude)
    if normalized_code == "D20":
        return _vimshamsa_sign_index(longitude)
    if normalized_code == "D24":
        return _chaturvimshamsa_sign_index(longitude)
    if normalized_code == "D27":
        return _bhamsa_sign_index(longitude)
    if normalized_code == "D30":
        return _trimshamsa_sign_index(longitude)
    if normalized_code == "D40":
        return _khavedamsa_sign_index(longitude)
    if normalized_code == "D45":
        return _akshavedamsa_sign_index(longitude)
    if normalized_code == "D60":
        return _shashtiamsa_sign_index(longitude)
    raise ValueError(f"Unsupported divisional chart: {chart_code}")


def divisional_longitude(longitude: float, chart_code: str) -> float:
    divisions = _division_count(chart_code)
    division_size = SIGN_SIZE / divisions
    division_sign_index = divisional_sign_index(longitude, chart_code)
    degrees_within_division = (degrees_in_sign(longitude) % division_size) * divisions
    return normalize_degrees(division_sign_index * SIGN_SIZE + degrees_within_division)


def divisional_sign_name(longitude: float, chart_code: str) -> str:
    return SIGNS[divisional_sign_index(longitude, chart_code)]


def navamsa_sign_name(longitude: float) -> str:
    return divisional_sign_name(longitude, "D9")


def navamsa_longitude(longitude: float) -> float:
    return divisional_longitude(longitude, "D9")


def chart_name(chart_code: str) -> str:
    return SUPPORTED_DIVISIONAL_CHARTS[chart_code.upper()]


def supported_chart_codes() -> list[str]:
    return list(SUPPORTED_DIVISIONAL_CHARTS)


def _hora_sign_index(longitude: float) -> int:
    rasi_index = sign_index(longitude)
    first_half = degrees_in_sign(longitude) < 15
    if rasi_index % 2 == 0:
        return 4 if first_half else 3
    return 3 if first_half else 4


def _drekkana_sign_index(longitude: float) -> int:
    rasi_index = sign_index(longitude)
    part = _division_part(longitude, 3)
    return (rasi_index + part * 4) % 12


def _chaturthamsa_sign_index(longitude: float) -> int:
    rasi_index = sign_index(longitude)
    part = _division_part(longitude, 4)
    return (rasi_index + part * 3) % 12


def _saptamsa_sign_index(longitude: float) -> int:
    rasi_index = sign_index(longitude)
    part = _division_part(longitude, 7)
    start_index = rasi_index if rasi_index % 2 == 0 else rasi_index + 6
    return (start_index + part) % 12


def _navamsa_sign_index(longitude: float) -> int:
    rasi_index = sign_index(longitude)
    part = _division_part(longitude, 9)

    if rasi_index in MOVABLE_SIGNS:
        start_index = rasi_index
    elif rasi_index in FIXED_SIGNS:
        start_index = rasi_index + 8
    else:
        start_index = rasi_index + 4

    return (start_index + part) % 12


def _dashamsa_sign_index(longitude: float) -> int:
    rasi_index = sign_index(longitude)
    part = _division_part(longitude, 10)
    start_index = rasi_index if rasi_index % 2 == 0 else rasi_index + 8
    return (start_index + part) % 12


def _dwadashamsa_sign_index(longitude: float) -> int:
    rasi_index = sign_index(longitude)
    part = _division_part(longitude, 12)
    return (rasi_index + part) % 12


def _shodashamsa_sign_index(longitude: float) -> int:
    return _cyclic_from_quality(longitude, movable_start=0, fixed_start=4, dual_start=8, divisions=16)


def _vimshamsa_sign_index(longitude: float) -> int:
    return _cyclic_from_quality(longitude, movable_start=0, fixed_start=8, dual_start=4, divisions=20)


def _chaturvimshamsa_sign_index(longitude: float) -> int:
    rasi_index = sign_index(longitude)
    part = _division_part(longitude, 24)
    start_index = 4 if rasi_index % 2 == 0 else 3
    return (start_index + part) % 12


def _bhamsa_sign_index(longitude: float) -> int:
    rasi_index = sign_index(longitude)
    part = _division_part(longitude, 27)
    if rasi_index in {0, 4, 8}:
        start_index = 0
    elif rasi_index in {1, 5, 9}:
        start_index = 3
    elif rasi_index in {2, 6, 10}:
        start_index = 6
    else:
        start_index = 9
    return (start_index + part) % 12


def _trimshamsa_sign_index(longitude: float) -> int:
    degree = degrees_in_sign(longitude)
    if sign_index(longitude) % 2 == 0:
        if degree < 5:
            return 0
        if degree < 10:
            return 10
        if degree < 18:
            return 8
        if degree < 25:
            return 2
        return 6
    if degree < 5:
        return 1
    if degree < 12:
        return 5
    if degree < 20:
        return 11
    if degree < 25:
        return 9
    return 7


def _khavedamsa_sign_index(longitude: float) -> int:
    rasi_index = sign_index(longitude)
    part = _division_part(longitude, 40)
    start_index = 0 if rasi_index % 2 == 0 else 6
    return (start_index + part) % 12


def _akshavedamsa_sign_index(longitude: float) -> int:
    return _cyclic_from_quality(longitude, movable_start=0, fixed_start=4, dual_start=8, divisions=45)


def _shashtiamsa_sign_index(longitude: float) -> int:
    rasi_index = sign_index(longitude)
    part = _division_part(longitude, 60)
    return (rasi_index + part) % 12


def _cyclic_from_quality(
    longitude: float,
    movable_start: int,
    fixed_start: int,
    dual_start: int,
    divisions: int,
) -> int:
    rasi_index = sign_index(longitude)
    part = _division_part(longitude, divisions)
    if rasi_index in MOVABLE_SIGNS:
        start_index = movable_start
    elif rasi_index in FIXED_SIGNS:
        start_index = fixed_start
    else:
        start_index = dual_start
    return (start_index + part) % 12


def _division_part(longitude: float, divisions: int) -> int:
    return int(degrees_in_sign(longitude) // (SIGN_SIZE / divisions))


def _division_count(chart_code: str) -> int:
    return int(chart_code.upper().removeprefix("D"))
