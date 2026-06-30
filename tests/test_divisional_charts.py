from app.engine.divisional_charts import divisional_sign_name, navamsa_sign_name, supported_chart_codes


def test_supported_chart_codes_include_shodasha_varga_set() -> None:
    assert supported_chart_codes() == [
        "D1",
        "D2",
        "D3",
        "D4",
        "D7",
        "D9",
        "D10",
        "D12",
        "D16",
        "D20",
        "D24",
        "D27",
        "D30",
        "D40",
        "D45",
        "D60",
    ]


def test_rashi_returns_source_sign() -> None:
    assert divisional_sign_name(33, "D1") == "Taurus"


def test_hora_maps_odd_and_even_halves_to_solar_lunar_signs() -> None:
    assert divisional_sign_name(10, "D2") == "Leo"
    assert divisional_sign_name(20, "D2") == "Cancer"
    assert divisional_sign_name(40, "D2") == "Cancer"
    assert divisional_sign_name(50, "D2") == "Leo"


def test_drekkana_uses_first_fifth_and_ninth_signs() -> None:
    assert divisional_sign_name(1, "D3") == "Aries"
    assert divisional_sign_name(11, "D3") == "Leo"
    assert divisional_sign_name(21, "D3") == "Sagittarius"


def test_chaturthamsa_uses_kendra_progression() -> None:
    assert divisional_sign_name(1, "D4") == "Aries"
    assert divisional_sign_name(8, "D4") == "Cancer"
    assert divisional_sign_name(16, "D4") == "Libra"
    assert divisional_sign_name(24, "D4") == "Capricorn"


def test_navamsa_starts_from_same_sign_for_movable_signs() -> None:
    assert navamsa_sign_name(0) == "Aries"
    assert navamsa_sign_name(3.3) == "Aries"
    assert navamsa_sign_name(3.4) == "Taurus"


def test_navamsa_starts_from_ninth_sign_for_fixed_signs() -> None:
    assert navamsa_sign_name(30) == "Capricorn"
    assert navamsa_sign_name(33.5) == "Aquarius"


def test_navamsa_starts_from_fifth_sign_for_dual_signs() -> None:
    assert navamsa_sign_name(60) == "Libra"
    assert navamsa_sign_name(63.5) == "Scorpio"


def test_saptamsa_starts_from_same_sign_for_odd_signs_and_seventh_for_even_signs() -> None:
    assert divisional_sign_name(0, "D7") == "Aries"
    assert divisional_sign_name(30, "D7") == "Scorpio"


def test_dashamsa_starts_from_same_sign_for_odd_signs_and_ninth_for_even_signs() -> None:
    assert divisional_sign_name(0, "D10") == "Aries"
    assert divisional_sign_name(30, "D10") == "Capricorn"


def test_dwadashamsa_starts_from_same_sign() -> None:
    assert divisional_sign_name(0, "D12") == "Aries"
    assert divisional_sign_name(2.6, "D12") == "Taurus"


def test_shodashamsa_uses_quality_based_starts() -> None:
    assert divisional_sign_name(0, "D16") == "Aries"
    assert divisional_sign_name(30, "D16") == "Leo"
    assert divisional_sign_name(60, "D16") == "Sagittarius"


def test_vimshamsa_uses_quality_based_starts() -> None:
    assert divisional_sign_name(0, "D20") == "Aries"
    assert divisional_sign_name(30, "D20") == "Sagittarius"
    assert divisional_sign_name(60, "D20") == "Leo"


def test_chaturvimshamsa_uses_leo_and_cancer_starts() -> None:
    assert divisional_sign_name(0, "D24") == "Leo"
    assert divisional_sign_name(30, "D24") == "Cancer"


def test_bhamsa_uses_element_based_starts() -> None:
    assert divisional_sign_name(0, "D27") == "Aries"
    assert divisional_sign_name(30, "D27") == "Cancer"
    assert divisional_sign_name(60, "D27") == "Libra"
    assert divisional_sign_name(90, "D27") == "Capricorn"


def test_trimshamsa_uses_odd_and_even_segment_rulers() -> None:
    assert divisional_sign_name(1, "D30") == "Aries"
    assert divisional_sign_name(6, "D30") == "Aquarius"
    assert divisional_sign_name(31, "D30") == "Taurus"
    assert divisional_sign_name(43, "D30") == "Pisces"


def test_higher_divisions_are_supported() -> None:
    assert divisional_sign_name(0, "D40") == "Aries"
    assert divisional_sign_name(30, "D40") == "Libra"
    assert divisional_sign_name(0, "D45") == "Aries"
    assert divisional_sign_name(30, "D45") == "Leo"
    assert divisional_sign_name(0, "D60") == "Aries"
    assert divisional_sign_name(0.6, "D60") == "Taurus"
