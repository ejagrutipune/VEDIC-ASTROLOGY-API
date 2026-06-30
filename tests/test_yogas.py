from app.engine.yogas import detect_yogas


def test_detects_budha_aditya_and_gaja_kesari() -> None:
    yogas = _by_key(
        detect_yogas(
            planet_signs={
                "sun": 0,
                "moon": 3,
                "mars": 5,
                "mercury": 0,
                "jupiter": 6,
                "venus": 8,
                "saturn": 10,
                "rahu": 1,
                "ketu": 7,
            },
            planet_houses={
                "sun": 1,
                "moon": 4,
                "mars": 6,
                "mercury": 1,
                "jupiter": 7,
                "venus": 9,
                "saturn": 11,
                "rahu": 2,
                "ketu": 8,
            },
            house_signs={house: house - 1 for house in range(1, 13)},
        )
    )

    assert yogas["budha_aditya"].is_present is True
    assert yogas["gaja_kesari"].is_present is True


def test_detects_amala_when_benefic_is_in_tenth_house() -> None:
    yogas = _by_key(
        detect_yogas(
            planet_signs={
                "sun": 0,
                "moon": 2,
                "mars": 4,
                "mercury": 9,
                "jupiter": 6,
                "venus": 8,
                "saturn": 10,
                "rahu": 1,
                "ketu": 7,
            },
            planet_houses={
                "sun": 1,
                "moon": 3,
                "mars": 5,
                "mercury": 10,
                "jupiter": 7,
                "venus": 9,
                "saturn": 11,
                "rahu": 2,
                "ketu": 8,
            },
            house_signs={house: house - 1 for house in range(1, 13)},
        )
    )

    assert yogas["amala"].is_present is True
    assert "Mercury" in yogas["amala"].factors[0]


def test_detects_kemadruma_when_moon_has_no_adjacent_classical_support() -> None:
    yogas = _by_key(
        detect_yogas(
            planet_signs={
                "sun": 0,
                "moon": 4,
                "mars": 7,
                "mercury": 8,
                "jupiter": 9,
                "venus": 10,
                "saturn": 11,
                "rahu": 3,
                "ketu": 5,
            },
            planet_houses={
                "sun": 1,
                "moon": 5,
                "mars": 8,
                "mercury": 9,
                "jupiter": 10,
                "venus": 11,
                "saturn": 12,
                "rahu": 4,
                "ketu": 6,
            },
            house_signs={house: house - 1 for house in range(1, 13)},
        )
    )

    assert yogas["kemadruma"].is_present is True


def _by_key(yogas):
    return {yoga.key: yoga for yoga in yogas}
