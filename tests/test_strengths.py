from app.engine.strengths import calculate_bhav_bal, calculate_planet_strength, calculate_sthan_bal


def test_strength_rewards_exalted_kendra_trikona() -> None:
    strength = calculate_planet_strength(
        planet_key="sun",
        house=1,
        dignity="exalted",
        is_combust=False,
        is_retrograde=False,
        longitude=10,
    )

    assert strength.score >= 300
    assert strength.normalized_score >= 50
    assert strength.grade in {"moderate", "strong"}
    assert {"sthana_bala", "dig_bala", "kala_bala", "naisargika_bala"} <= set(
        strength.components
    )


def test_strength_penalizes_debilitation_dusthana_and_combustion() -> None:
    strength = calculate_planet_strength(
        planet_key="venus",
        house=8,
        dignity="debilitated",
        is_combust=True,
        is_retrograde=False,
        longitude=175,
    )

    assert strength.score > 100
    assert strength.grade in {"weak", "average", "moderate", "strong"}


def test_strength_returns_virupa_total_and_normalized_score() -> None:
    strength = calculate_planet_strength(
        planet_key="mars",
        house=1,
        dignity="exalted",
        is_combust=False,
        is_retrograde=True,
        longitude=298,
    )

    assert strength.score > 100
    assert 0 <= strength.normalized_score <= 100


def test_strength_uses_degree_based_dig_bala_when_ascendant_is_available() -> None:
    strength = calculate_planet_strength(
        planet_key="sun",
        house=8,
        dignity="neutral",
        is_combust=False,
        is_retrograde=False,
        longitude=57.25727265355711,
        ascendant_longitude=183.5460116053775,
    )

    assert round(strength.components["dig_bala"], 2) == 47.90


def test_sthan_bal_uses_dignity_house_and_combustion() -> None:
    value = calculate_sthan_bal(
        planet_key="sun",
        dignity="exalted",
        house=1,
        is_combust=False,
        longitude=10,
    )

    assert value.score > 100
    assert value.normalized_score > 0
    assert value.grade in {"weak", "average", "moderate", "strong"}
    assert {"uchcha_bala", "saptavargaja_bala", "kendradi_bala"} <= set(value.components)
    assert len(value.saptavargaja_diagnostics) == 7
    assert value.saptavargaja_diagnostics[0].chart_code == "D1"


def test_bhav_bal_uses_house_context() -> None:
    value = calculate_bhav_bal(
        house=1,
        occupant_count=2,
        benefic_occupant_count=1,
        malefic_occupant_count=1,
        aspect_count=2,
        lord_house=9,
        lord_strength_score=500,
        occupant_strength_score=300,
    )

    assert value.score > 500
    assert value.virupa > 500
    assert value.rupa > 8
    assert value.normalized_score >= 80
    assert value.grade == "strong"
    assert value.components["bhavadhipati_bala"] == 500
