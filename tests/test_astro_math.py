from app.engine.astro_math import (
    degrees_in_sign,
    nakshatra_name,
    nakshatra_pada,
    sign_name,
    whole_sign_house,
)


def test_zodiac_position_helpers() -> None:
    assert sign_name(0) == "Aries"
    assert sign_name(30) == "Taurus"
    assert degrees_in_sign(391) == 1
    assert nakshatra_name(0) == "Ashwini"
    assert nakshatra_pada(0) == 1


def test_whole_sign_house_wraps_from_ascendant() -> None:
    assert whole_sign_house(longitude=10, ascendant_longitude=5) == 1
    assert whole_sign_house(longitude=35, ascendant_longitude=5) == 2
    assert whole_sign_house(longitude=350, ascendant_longitude=5) == 12
