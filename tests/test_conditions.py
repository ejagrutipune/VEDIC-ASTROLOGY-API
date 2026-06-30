from app.engine.conditions import analyze_planet_condition


def test_condition_detects_exaltation_and_own_sign_priority() -> None:
    condition = analyze_planet_condition("sun", planet_longitude=5, sun_longitude=5)

    assert condition.dignity == "exalted"
    assert condition.is_exalted is True
    assert condition.is_own_sign is False


def test_condition_detects_debilitation() -> None:
    condition = analyze_planet_condition("venus", planet_longitude=155, sun_longitude=0)

    assert condition.dignity == "debilitated"
    assert condition.is_debilitated is True


def test_condition_detects_combustion_by_shortest_distance() -> None:
    condition = analyze_planet_condition("mercury", planet_longitude=358, sun_longitude=2)

    assert condition.is_combust is True
    assert condition.combustion_distance == 4


def test_condition_uses_special_aspects_for_mars() -> None:
    condition = analyze_planet_condition("mars", planet_longitude=0, sun_longitude=180)

    assert condition.aspects == [4, 7, 8]
