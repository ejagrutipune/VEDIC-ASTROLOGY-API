from app.engine.houses import analyze_houses


def test_house_analysis_finds_lord_placement_and_occupants() -> None:
    houses = analyze_houses(
        house_signs={house: house - 1 for house in range(1, 13)},
        planet_houses={
            "sun": 5,
            "moon": 4,
            "mars": 1,
            "mercury": 3,
            "jupiter": 9,
            "venus": 2,
            "saturn": 10,
            "rahu": 11,
            "ketu": 5,
        },
        planet_signs={
            "sun": 4,
            "moon": 3,
            "mars": 0,
            "mercury": 2,
            "jupiter": 8,
            "venus": 1,
            "saturn": 9,
            "rahu": 10,
            "ketu": 4,
        },
    )

    first_house = houses[0]

    assert first_house.sign == "Aries"
    assert first_house.lord_key == "mars"
    assert first_house.lord_house == 1
    assert first_house.occupants == ["Mars"]


def test_house_analysis_finds_aspects_received() -> None:
    houses = analyze_houses(
        house_signs={house: house - 1 for house in range(1, 13)},
        planet_houses={
            "sun": 1,
            "moon": 2,
            "mars": 1,
            "mercury": 3,
            "jupiter": 4,
            "venus": 5,
            "saturn": 6,
            "rahu": 7,
            "ketu": 1,
        },
        planet_signs={
            "sun": 0,
            "moon": 1,
            "mars": 0,
            "mercury": 2,
            "jupiter": 3,
            "venus": 4,
            "saturn": 5,
            "rahu": 6,
            "ketu": 0,
        },
    )

    fourth_house = houses[3]
    seventh_house = houses[6]

    assert "Mars" in fourth_house.aspected_by
    assert "Sun" in seventh_house.aspected_by
    assert "Ketu" in seventh_house.aspected_by
