from app.engine.relationships import analyze_relationships


def test_relationships_detect_conjunctions() -> None:
    relationships = analyze_relationships(
        planet_houses={
            "sun": 1,
            "moon": 1,
            "mars": 4,
            "mercury": 5,
            "jupiter": 7,
            "venus": 8,
            "saturn": 10,
            "rahu": 11,
            "ketu": 5,
        },
        planet_signs={
            "sun": 0,
            "moon": 0,
            "mars": 3,
            "mercury": 4,
            "jupiter": 6,
            "venus": 7,
            "saturn": 9,
            "rahu": 10,
            "ketu": 4,
        },
    )

    assert relationships.conjunctions[0].house == 1
    assert relationships.conjunctions[0].planets == ["Sun", "Moon"]


def test_relationships_detect_directed_aspects() -> None:
    relationships = analyze_relationships(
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

    aspect_pairs = {
        (aspect.source_key, aspect.target_key, aspect.aspect)
        for aspect in relationships.aspects
    }

    assert ("sun", "rahu", "7th") in aspect_pairs
    assert ("mars", "jupiter", "4th") in aspect_pairs
    assert ("ketu", "rahu", "7th") in aspect_pairs
