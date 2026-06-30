from app.engine.classifications import classify_chart


def test_classification_marks_trikona_lord_as_functional_benefic() -> None:
    classification = classify_chart({house: house - 1 for house in range(1, 13)})
    planets = {planet.planet_key: planet for planet in classification.planets}

    assert planets["sun"].ruled_houses == [5]
    assert planets["sun"].functional_nature == "functional_benefic"


def test_classification_marks_dusthana_lord_as_functional_malefic() -> None:
    classification = classify_chart({house: house - 1 for house in range(1, 13)})
    planets = {planet.planet_key: planet for planet in classification.planets}

    assert 6 in planets["mercury"].ruled_houses
    assert planets["mercury"].functional_nature == "functional_malefic"


def test_classification_adds_house_categories() -> None:
    classification = classify_chart({house: house - 1 for house in range(1, 13)})
    houses = {house.house: house for house in classification.houses}

    assert houses[1].categories == ["kendra", "trikona"]
    assert houses[8].categories == ["dusthana"]
