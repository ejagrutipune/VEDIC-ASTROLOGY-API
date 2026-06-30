from app.engine.ashtakavarga import (
    CLASSICAL_TOTAL_POINTS,
    SARVA_TOTAL_POINTS,
    calculate_bhinna_ashtakavarga,
    calculate_sarva_ashtakavarga,
    summarize_ashtakavarga,
)


def test_bhinna_ashtakavarga_returns_twelve_sign_points() -> None:
    contributor_signs = {
        "sun": 0,
        "moon": 1,
        "mars": 2,
        "mercury": 3,
        "jupiter": 4,
        "venus": 5,
        "saturn": 6,
        "ascendant": 7,
    }

    value = calculate_bhinna_ashtakavarga("sun", contributor_signs)

    assert len(value.points) == 12
    assert value.total_points == sum(value.points)
    assert value.total_points == CLASSICAL_TOTAL_POINTS["sun"]
    assert value.expected_total_points == CLASSICAL_TOTAL_POINTS["sun"]


def test_sarva_ashtakavarga_sums_bhinna_tables() -> None:
    contributor_signs = {
        "sun": 0,
        "moon": 1,
        "mars": 2,
        "mercury": 3,
        "jupiter": 4,
        "venus": 5,
        "saturn": 6,
        "ascendant": 7,
    }
    bhinna = [
        calculate_bhinna_ashtakavarga(planet_key, contributor_signs)
        for planet_key in ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn")
    ]

    value = calculate_sarva_ashtakavarga(bhinna)

    assert len(value.points) == 12
    assert value.total_points == sum(item.total_points for item in bhinna)
    assert value.total_points == SARVA_TOTAL_POINTS
    assert value.expected_total_points == SARVA_TOTAL_POINTS


def test_ashtakavarga_summary_identifies_strong_and_sensitive_houses() -> None:
    summary = summarize_ashtakavarga([20, 24, 31, 18, 29, 35, 22, 27, 30, 21, 26, 33])

    assert summary.strongest_houses == [6, 12, 3]
    assert summary.weakest_houses == [4, 1, 10]
    assert summary.transit_supportive_houses == [3, 6, 9, 12]
    assert summary.transit_sensitive_houses == [1, 4, 7, 10]
