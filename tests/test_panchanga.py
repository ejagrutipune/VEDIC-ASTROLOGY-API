from datetime import datetime

from app.engine.panchanga import calculate_panchanga


def test_panchanga_calculates_shukla_pratipada_at_new_moon_start() -> None:
    panchanga = calculate_panchanga(
        sun_longitude=10,
        moon_longitude=10,
        birth_datetime=datetime(2024, 1, 7, 12, 0, 0),
    )

    assert panchanga.tithi == "Pratipada"
    assert panchanga.paksha == "Shukla"
    assert panchanga.vara == "Ravivara"
    assert panchanga.karana == "Kimstughna"


def test_panchanga_calculates_movable_karana() -> None:
    panchanga = calculate_panchanga(
        sun_longitude=0,
        moon_longitude=10,
        birth_datetime=datetime(2024, 1, 8, 12, 0, 0),
    )

    assert panchanga.tithi == "Pratipada"
    assert panchanga.paksha == "Shukla"
    assert panchanga.vara == "Somavara"
    assert panchanga.karana == "Bava"


def test_panchanga_calculates_krishna_paksha_and_fixed_final_karanas() -> None:
    panchanga = calculate_panchanga(
        sun_longitude=0,
        moon_longitude=355,
        birth_datetime=datetime(2024, 1, 13, 12, 0, 0),
    )

    assert panchanga.tithi == "Amavasya"
    assert panchanga.paksha == "Krishna"
    assert panchanga.vara == "Shanivara"
    assert panchanga.karana == "Naga"
