from datetime import datetime
from zoneinfo import ZoneInfo

from app.engine.special_lagnas import (
    calculate_arudha_lagna,
    calculate_arudha_padas,
    calculate_ghatika_lagna,
    calculate_hora_lagna,
    calculate_jaimini_karakas,
    calculate_karakamsha_lagna,
    calculate_upapada_lagna,
)


def test_arudha_lagna_uses_tenth_exception_for_same_or_seventh() -> None:
    value = calculate_arudha_lagna(
        ascendant_sign=0,
        planet_signs={"mars": 0},
    )

    assert value.sign_index == 9
    assert value.house == 10


def test_upapada_lagna_applies_seventh_exception() -> None:
    value = calculate_upapada_lagna(
        ascendant_sign=0,
        planet_signs={"jupiter": 2},
    )

    assert value.sign_index == 11
    assert value.house == 12


def test_arudha_padas_return_a1_to_a12_with_al_and_ul_aliases() -> None:
    padas = calculate_arudha_padas(
        ascendant_sign=0,
        planet_signs={
            "sun": 4,
            "moon": 3,
            "mars": 0,
            "mercury": 5,
            "jupiter": 8,
            "venus": 6,
            "saturn": 10,
        },
    )

    assert [pada.key for pada in padas] == [f"A{house}" for house in range(1, 13)]
    assert padas[0].aliases == ["AL"]
    assert padas[11].aliases == ["UL"]
    assert all(1 <= pada.house <= 12 for pada in padas)


def test_karakamsha_uses_highest_degree_planet_navamsa() -> None:
    value, atmakaraka = calculate_karakamsha_lagna(
        ascendant_sign=0,
        planet_longitudes={
            "sun": 10,
            "moon": 41,
            "mars": 72,
            "mercury": 103,
            "jupiter": 134,
            "venus": 165,
            "saturn": 179,
        },
    )

    assert atmakaraka == "saturn"
    assert 0 <= value.sign_index <= 11


def test_jaimini_karakas_rank_planets_by_degree_in_sign() -> None:
    values = calculate_jaimini_karakas(
        {
            "sun": 10,
            "moon": 41,
            "mars": 72,
            "mercury": 103,
            "jupiter": 134,
            "venus": 165,
            "saturn": 179,
        }
    )

    assert [value.key for value in values] == [
        "atmakaraka",
        "amatyakaraka",
        "bhratrikaraka",
        "matrikaraka",
        "putrakaraka",
        "gnatikaraka",
        "darakaraka",
    ]
    assert values[0].planet_key == "saturn"
    assert values[-1].planet_key == "sun"


def test_hora_and_ghatika_lagna_are_normalized() -> None:
    birth_dt = datetime(1990, 1, 1, 12, 30, tzinfo=ZoneInfo("Asia/Kolkata"))

    hora = calculate_hora_lagna(birth_dt, 350)
    ghatika = calculate_ghatika_lagna(birth_dt, 350)

    assert 0 <= hora.longitude < 360
    assert 0 <= ghatika.longitude < 360
