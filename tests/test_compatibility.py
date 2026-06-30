from app.engine.compatibility import CompatibilityProfile, calculate_ashtakoota


def test_ashtakoota_returns_all_eight_kootas() -> None:
    result = calculate_ashtakoota(
        CompatibilityProfile(
            moon_longitude=0,
            moon_sign_index=0,
            moon_nakshatra_index=0,
            moon_sign="Aries",
            moon_nakshatra="Ashwini",
        ),
        CompatibilityProfile(
            moon_longitude=120,
            moon_sign_index=4,
            moon_nakshatra_index=9,
            moon_sign="Leo",
            moon_nakshatra="Magha",
        ),
    )

    assert result.max_score == 36
    assert len(result.kootas) == 8
    assert result.verdict in {"strong", "acceptable", "challenging"}


def test_nadi_scores_zero_for_same_nadi() -> None:
    result = calculate_ashtakoota(
        CompatibilityProfile(0, 0, 0, "Aries", "Ashwini"),
        CompatibilityProfile(40, 1, 3, "Taurus", "Rohini"),
    )
    nadi = next(koota for koota in result.kootas if koota.key == "nadi")

    assert nadi.score == 0
