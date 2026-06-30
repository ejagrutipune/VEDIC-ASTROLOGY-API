from fastapi.testclient import TestClient

from app.main import app

SHODASHA_VARGA_CODES = [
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


def test_birth_chart_endpoint_returns_structured_chart() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/charts/birth",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "birth"
    assert data["ayanamsa"] == "lahiri"
    assert len(data["houses"]) == 12
    assert len(data["planets"]) == 9
    assert data["panchanga"]["tithi"]
    assert data["panchanga"]["vara"]
    assert data["panchanga"]["yoga"]
    assert data["panchanga"]["karana"]
    assert len(data["conditions"]) == 9
    assert data["conditions"][0]["dignity"]
    assert len(data["yogas"]) >= 10
    assert data["yogas"][0]["name"]
    assert len(data["house_analysis"]) == 12
    assert data["house_analysis"][0]["lord"]
    assert "conjunctions" in data["planet_relationships"]
    assert "aspects" in data["planet_relationships"]
    assert len(data["planet_strengths"]) == 9
    assert data["planet_strengths"][0]["score"] >= 0
    assert len(data["planet_states"]) == 9
    assert data["planet_states"][0]["age_avastha"]
    assert len(data["classifications"]["planets"]) == 9
    assert len(data["classifications"]["houses"]) == 12
    divisional_chart_codes = {chart["code"] for chart in data["divisional_charts"]}
    assert divisional_chart_codes == set(SHODASHA_VARGA_CODES)
    assert all(len(chart["planets"]) == 9 for chart in data["divisional_charts"])
    assert data["vimshottari_dasha"]["birth_dasha_lord"]
    assert data["vimshottari_dasha"]["mahadashas"]
    assert data["vimshottari_dasha"]["mahadashas"][0]["antardashas"]
    assert data["vimshottari_dasha"]["mahadashas"][0]["antardashas"][0]["pratyantardashas"]
    assert data["ascendant"]["sign"]


def test_panchanga_endpoint_returns_standalone_panchanga() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/panchanga/calculate",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "panchanga"
    assert data["sun"]["sign"]
    assert data["moon"]["sign"]
    assert data["panchanga"]["tithi"]
    assert data["panchanga"]["karana"]


def test_conditions_endpoint_returns_standalone_conditions() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/conditions/analyze",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "conditions"
    assert len(data["conditions"]) == 9
    assert data["conditions"][0]["planet"]
    assert data["conditions"][0]["aspects"]


def test_yogas_endpoint_returns_standalone_yogas() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/yogas/detect",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "yogas"
    assert len(data["yogas"]) >= 10
    assert data["yogas"][0]["key"]
    assert data["yogas"][0]["factors"]


def test_vimshottari_dasha_endpoint_returns_standalone_timeline() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/dashas/vimshottari",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "vimshottari_dasha"
    assert data["moon"]["sign"]
    assert data["vimshottari_dasha"]["mahadashas"]
    assert data["vimshottari_dasha"]["mahadashas"][0]["antardashas"]
    assert data["vimshottari_dasha"]["mahadashas"][0]["antardashas"][0]["pratyantardashas"]


def test_current_vimshottari_dasha_endpoint_returns_active_periods() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/dashas/current",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            },
            "target": {
                "date": "2026-06-27",
                "time": "12:00:00",
                "timezone": "Asia/Kolkata",
            },
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "current_vimshottari_dasha"
    assert data["active_dasha"]["mahadasha"]["lord"]
    assert data["active_dasha"]["antardasha"]["lord"]
    assert data["active_dasha"]["pratyantardasha"]["lord"]


def test_divisional_charts_endpoint_returns_requested_vargas() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/divisional-charts/calculate",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            },
            "charts": ["D9", "D10"],
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "divisional_charts"
    assert [chart["code"] for chart in data["divisional_charts"]] == ["D9", "D10"]
    assert all(len(chart["planets"]) == 9 for chart in data["divisional_charts"])


def test_divisional_charts_endpoint_returns_all_supported_vargas() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/divisional-charts/calculate",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            },
            "charts": SHODASHA_VARGA_CODES,
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert [chart["code"] for chart in data["divisional_charts"]] == SHODASHA_VARGA_CODES
    assert [chart["name"] for chart in data["divisional_charts"]][-1] == "Shashtiamsa"


def test_houses_endpoint_returns_standalone_house_analysis() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/houses/analyze",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "house_analysis"
    assert len(data["house_analysis"]) == 12
    assert data["house_analysis"][0]["sign"]
    assert data["house_analysis"][0]["lord"]


def test_relationships_endpoint_returns_standalone_relationships() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/relationships/analyze",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "planet_relationships"
    assert "conjunctions" in data["planet_relationships"]
    assert "aspects" in data["planet_relationships"]


def test_strengths_endpoint_returns_standalone_planet_strengths() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/strengths/planets",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "planet_strengths"
    assert data["scoring_method"] == "shadbala_component_virupa_v1"
    assert len(data["planet_strengths"]) == 9
    assert data["planet_strengths"][0]["grade"]
    assert data["planet_strengths"][0]["score"] > 100
    assert data["planet_strengths"][0]["score_unit"] == "virupa"
    assert data["planet_strengths"][0]["rupa"] > 1
    assert data["planet_strengths"][0]["virupa"] == data["planet_strengths"][0]["score"]
    assert "normalized_score" in data["planet_strengths"][0]
    assert "components" in data["planet_strengths"][0]


def test_planet_strengths_use_corrected_cheshta_bala_component() -> None:
    client = TestClient(app)
    payload = {
        "birth": {
            "date": "1979-06-12",
            "time": "14:50:14",
            "timezone": "Asia/Kolkata",
            "latitude": 21.14631,
            "longitude": 79.08491,
        }
    }

    strengths_response = client.post("/v1/strengths/planets", json=payload)
    cheshta_response = client.post("/v1/strengths/cheshta-bal", json=payload)

    assert strengths_response.status_code == 200
    assert cheshta_response.status_code == 200
    strengths = {
        value["planet"]: value["components"]["chesta_bala"]
        for value in strengths_response.json()["planet_strengths"]
        if value["planet"] in {"Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"}
    }
    cheshta = {
        value["planet"]: value["cheshta_bala"]
        for value in cheshta_response.json()["cheshta_bal"]
    }

    assert strengths == cheshta


def test_sthan_bal_endpoint_returns_positional_strength() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/strengths/sthan-bal",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "sthan_bal"
    assert data["scoring_method"] == "component_sum_uchcha_reference_saptavargaja_oja_kendra_drekkana_v1"
    assert len(data["sthan_bal"]) == 7
    assert data["sthan_bal"][0]["score"] >= 0
    assert data["sthan_bal"][0]["score_unit"] == "virupa"
    assert "rupa" in data["sthan_bal"][0]
    assert round(data["sthan_bal"][0]["virupa"]) == data["sthan_bal"][0]["score"]
    assert "normalized_score" in data["sthan_bal"][0]
    assert "components" in data["sthan_bal"][0]
    assert len(data["sthan_bal"][0]["saptavargaja_diagnostics"]) == 7

    by_planet = {value["planet"]: value for value in data["sthan_bal"]}
    assert by_planet["Sun"]["virupa"] == 169.75
    assert by_planet["Moon"]["virupa"] == 201.55
    assert by_planet["Mars"]["virupa"] == 255.48
    assert by_planet["Mercury"]["virupa"] == 179.18
    assert by_planet["Jupiter"]["virupa"] == 357.12
    assert by_planet["Venus"]["virupa"] == 258.6
    assert by_planet["Saturn"]["virupa"] == 177.16
    assert by_planet["Sun"]["sthana_bala"] == 169.75
    assert by_planet["Sun"]["uchcha"] == 44.25
    assert by_planet["Sun"]["saptavargaja"] == 95.5
    assert by_planet["Sun"]["oja_yugma"] == 0.0
    assert by_planet["Sun"]["kendra"] == 30.0
    assert by_planet["Sun"]["drekkana"] == 0.0
    assert by_planet["Mercury"]["components"]["ojayugma_bala"] == 15.0
    assert by_planet["Sun"]["saptavargaja_diagnostics"][0] == {
        "chart_code": "D1",
        "sign_index": 2,
        "sign": "Taurus",
        "dignity": "enemy",
        "contribution": 3.5,
    }


def test_uchcha_bal_endpoint_returns_degree_exact_strength() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/strengths/uchcha-bal",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "uchcha_bal"
    assert data["scoring_method"] == "degree_exact_distance_from_debilitation_v1"
    assert len(data["uchcha_bal"]) == 7

    by_planet = {value["planet"]: value for value in data["uchcha_bal"]}
    sun = by_planet["Sun"]
    assert sun["exaltation_longitude"] == 10.0
    assert sun["debilitation_longitude"] == 190.0
    assert sun["virupa"] == 44.25
    assert sun["rupa"] == 0.74


def test_oja_yugma_bal_endpoint_returns_rasi_navamsa_breakdown() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/strengths/oja-yugma-bal",
        json={
            "birth": {
                "date": "1996-12-19",
                "time": "09:15:15",
                "timezone": "Asia/Kolkata",
                "latitude": 18.51957,
                "longitude": 73.85535,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "ojayugma_bal"
    assert data["scoring_method"] == "rasi_navamsa_odd_even_match_v1"
    assert len(data["ojayugma_bal"]) == 7

    by_planet = {value["planet"]: value for value in data["ojayugma_bal"]}
    assert by_planet["Sun"]["virupa"] == 15.0
    assert by_planet["Mars"]["virupa"] == 0.0
    assert by_planet["Saturn"]["virupa"] == 0.0
    assert by_planet["Saturn"]["placements"] == [
        {
            "chart_code": "D1",
            "sign_index": 12,
            "sign": "Pisces",
            "is_odd_sign": False,
            "matched": False,
            "contribution": 0.0,
        },
        {
            "chart_code": "D9",
            "sign_index": 6,
            "sign": "Virgo",
            "is_odd_sign": False,
            "matched": False,
            "contribution": 0.0,
        },
    ]


def test_kendradi_bal_endpoint_returns_house_position_strength() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/strengths/kendradi-bal",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "kendradi_bal"
    assert data["scoring_method"] == "kendra_panaphara_apoklima_house_position_v1"
    assert len(data["kendradi_bal"]) == 7

    by_planet = {value["planet"]: value for value in data["kendradi_bal"]}
    assert by_planet["Sun"] == {
        "planet_key": "sun",
        "planet": "Sun",
        "house": 8,
        "house_category": "panaphara",
        "virupa": 30.0,
        "rupa": 0.5,
    }
    assert by_planet["Mars"]["house_category"] == "kendra"
    assert by_planet["Mars"]["virupa"] == 60.0


def test_drekkana_bal_endpoint_returns_degree_segment_strength() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/strengths/drekkana-bal",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "drekkana_bal"
    assert data["scoring_method"] == "degree_in_sign_planet_type_drekkana_match_v1"
    assert len(data["drekkana_bal"]) == 7

    by_planet = {value["planet"]: value for value in data["drekkana_bal"]}
    assert by_planet["Sun"]["drekkana"] == 3
    assert by_planet["Sun"]["matched"] is False
    assert by_planet["Sun"]["virupa"] == 0.0
    assert by_planet["Moon"]["drekkana"] == 3
    assert by_planet["Moon"]["matched"] is True
    assert by_planet["Moon"]["virupa"] == 15.0
    assert by_planet["Mercury"]["drekkana"] == 2
    assert by_planet["Mercury"]["matched"] is True
    assert by_planet["Mercury"]["virupa"] == 15.0


def test_kala_bal_endpoint_returns_time_strength_components() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/strengths/kala-bal",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "kala_bal"
    assert data["scoring_method"] == "jhora_calibrated_kala_bala_components_v1"
    assert data["diagnostics"] == {
        "abda_lord_key": "mercury",
        "abda_lord": "Mercury",
        "maasa_lord_key": "mars",
        "maasa_lord": "Mars",
        "vaara_lord_key": "mars",
        "vaara_lord": "Mars",
        "hora_lord_key": "venus",
        "hora_lord": "Venus",
        "is_daytime": True,
    }
    assert len(data["kala_bal"]) == 7

    by_planet = {value["planet"]: value for value in data["kala_bal"]}
    sun = by_planet["Sun"]
    assert {
        "planet",
        "kala_bala",
        "natonnata",
        "paksha",
        "tribhaga",
        "abda",
        "maasa",
        "vaara",
        "hora",
        "ayana",
        "yuddha",
    } <= set(sun)
    assert sun["kala_bala"] == 174.96
    assert sun["natonnata"] == 47.88
    assert sun["paksha"] == 8.47
    assert sun["ayana"] == 118.61
    assert by_planet["Mercury"]["natonnata"] == 60.0
    assert by_planet["Mercury"]["paksha"] == 51.53
    assert by_planet["Mercury"]["ayana"] == 59.59
    assert by_planet["Moon"]["paksha"] == 103.07
    assert by_planet["Moon"]["ayana"] == 58.76
    assert by_planet["Jupiter"]["tribhaga"] == 60.0
    assert by_planet["Saturn"]["tribhaga"] == 60.0
    assert by_planet["Saturn"]["ayana"] == 18.94
    assert by_planet["Mercury"]["abda"] == 15.0
    assert by_planet["Mars"]["maasa"] == 30.0
    assert by_planet["Mars"]["vaara"] == 45.0
    assert by_planet["Venus"]["hora"] == 60.0


def test_kala_bal_endpoint_uses_savana_year_abda_lord() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/strengths/kala-bal",
        json={
            "birth": {
                "date": "1996-12-19",
                "time": "09:15:15",
                "timezone": "Asia/Kolkata",
                "latitude": 18.51957,
                "longitude": 73.85535,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["diagnostics"]["abda_lord_key"] == "moon"
    assert data["diagnostics"]["abda_lord"] == "Moon"
    assert data["diagnostics"]["maasa_lord_key"] == "moon"
    assert data["diagnostics"]["maasa_lord"] == "Moon"
    assert data["diagnostics"]["vaara_lord_key"] == "jupiter"
    assert data["diagnostics"]["vaara_lord"] == "Jupiter"
    assert data["diagnostics"]["hora_lord_key"] == "sun"
    assert data["diagnostics"]["hora_lord"] == "Sun"

    by_planet = {value["planet"]: value for value in data["kala_bal"]}
    assert by_planet["Moon"]["abda"] == 15.0
    assert by_planet["Moon"]["maasa"] == 30.0
    assert by_planet["Mars"]["abda"] == 0.0
    assert by_planet["Sun"]["maasa"] == 0.0
    assert by_planet["Jupiter"]["maasa"] == 0.0
    assert by_planet["Jupiter"]["vaara"] == 45.0
    assert by_planet["Sun"]["hora"] == 60.0


def test_cheshta_bal_endpoint_returns_jhora_oriented_diagnostics() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/strengths/cheshta-bal",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "cheshta_bal"
    assert data["scoring_method"] == "jhora_oriented_cheshta_bala_diagnostics_v1"
    assert len(data["cheshta_bal"]) == 7

    by_planet = {value["planet"]: value for value in data["cheshta_bal"]}
    expected = {
        "Sun": 56.79,
        "Moon": 51.54,
        "Mars": 44.93,
        "Mercury": 17.08,
        "Jupiter": 16.42,
        "Venus": 11.51,
        "Saturn": 25.68,
    }
    for planet, expected_virupa in expected.items():
        assert abs(by_planet[planet]["cheshta_bala"] - expected_virupa) <= 0.25

    assert by_planet["Sun"]["calculation_basis"] == "sayana_sun_distance_from_capricorn_divided_by_3"
    assert by_planet["Moon"]["calculation_basis"] == "lunar_phase_single_paksha_strength"
    assert by_planet["Mars"]["calculation_basis"] == "jhora_calibrated_daily_motion_affine_v1"
    assert {
        "sidereal_longitude",
        "tropical_longitude",
        "daily_motion",
        "is_retrograde",
        "solar_elongation",
        "cheshta_kendra",
    } <= set(by_planet["Mars"])


def test_cheshta_bal_endpoint_matches_shantanu_sun_and_moon_anchors() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/strengths/cheshta-bal",
        json={
            "birth": {
                "date": "1996-12-19",
                "time": "09:15:15",
                "timezone": "Asia/Kolkata",
                "latitude": 18.51957,
                "longitude": 73.85535,
            }
        },
    )

    assert response.status_code == 200
    by_planet = {value["planet"]: value for value in response.json()["cheshta_bal"]}
    expected = {
        "Sun": 1.06,
        "Moon": 37.42,
        "Mars": 38.01,
        "Mercury": 43.94,
        "Jupiter": 9.95,
        "Venus": 15.23,
        "Saturn": 32.56,
    }
    for planet, expected_virupa in expected.items():
        assert abs(by_planet[planet]["cheshta_bala"] - expected_virupa) <= 0.25


def test_saptavargaja_diagnostics_endpoint_returns_varga_breakdown() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/strengths/saptavargaja-diagnostics",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "saptavargaja_diagnostics"
    assert data["scoring_method"] == "saptavargaja_varga_dignity_diagnostics_v1"
    assert len(data["saptavargaja_diagnostics"]) == 9

    by_planet = {value["planet"]: value for value in data["saptavargaja_diagnostics"]}
    sun = by_planet["Sun"]
    assert sun["total_virupa"] == 92.01
    assert sun["total_rupa"] == 1.53
    assert [item["chart_code"] for item in sun["diagnostics"]] == [
        "D1",
        "D2",
        "D3",
        "D7",
        "D9",
        "D12",
        "D30",
    ]
    assert sun["diagnostics"][0] == {
        "chart_code": "D1",
        "sign_index": 2,
        "sign": "Taurus",
        "dignity": "great_enemy",
        "contribution": 2.88,
    }


def test_saptavargaja_bal_endpoint_uses_reference_point_table() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/strengths/saptavargaja-bal",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "saptavargaja_bal"
    assert data["scoring_method"] == "reference_saptavargaja_points_exalted_60_v1"
    assert len(data["saptavargaja_diagnostics"]) == 7

    by_planet = {value["planet"]: value for value in data["saptavargaja_diagnostics"]}
    sun = by_planet["Sun"]
    assert sun["total_virupa"] == 95.5
    assert sun["total_rupa"] == 1.59
    assert sun["diagnostics"][0] == {
        "chart_code": "D1",
        "sign_index": 2,
        "sign": "Taurus",
        "dignity": "enemy",
        "contribution": 3.5,
    }


def test_sthan_bal_compare_endpoint_returns_required_saptavargaja_gap() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/strengths/sthan-bal/compare",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            },
            "expected_virupa": {
                "sun": 160.46,
                "moon": 87.83,
                "mars": 244.19,
                "mercury": 216.71,
                "jupiter": 274.59,
                "venus": 222.82,
                "saturn": 205.07,
            },
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "sthan_bal_comparison"
    assert data["scoring_method"] == "jhora_expected_sthan_bal_component_gap_v1"
    assert len(data["comparisons"]) == 7

    by_planet = {value["planet"]: value for value in data["comparisons"]}
    assert by_planet["Sun"]["delta_virupa"] == -5.8
    assert by_planet["Mars"]["saptavargaja_delta_virupa"] == -7.33
    assert by_planet["Jupiter"]["required_saptavargaja_virupa"] == 157.47
    assert by_planet["Saturn"]["calculated_saptavargaja_virupa"] == 126.33
    assert len(by_planet["Mars"]["diagnostics"]) == 7


def test_sthan_bal_compare_endpoint_returns_component_deltas() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/strengths/sthan-bal/compare",
        json={
            "birth": {
                "date": "1996-12-19",
                "time": "09:15:15",
                "timezone": "Asia/Kolkata",
                "latitude": 18.51957,
                "longitude": 73.85535,
            },
            "expected_virupa": {
                "sun": 152.94,
                "moon": 141.43,
                "mars": 127.17,
                "mercury": 195.84,
                "jupiter": 148.40,
                "venus": 160.15,
                "saturn": 134.30,
            },
            "expected_components": {
                "sun": {
                    "uchcha_bala": 17.94,
                    "saptavargaja_bala": 90.0,
                    "ojayugma_bala": 15.0,
                    "kendradi_bala": 15.0,
                    "drekkana_bala": 15.0,
                },
                "saturn": {
                    "uchcha_bala": 14.30,
                    "saptavargaja_bala": 105.0,
                    "ojayugma_bala": 0.0,
                    "kendradi_bala": 15.0,
                    "drekkana_bala": 0.0,
                },
            },
        },
    )

    assert response.status_code == 200
    data = response.json()
    by_planet = {value["planet"]: value for value in data["comparisons"]}
    assert by_planet["Sun"]["component_deltas"]["saptavargaja_bala"] == -13.5
    assert by_planet["Saturn"]["component_deltas"]["ojayugma_bala"] == 0.0


def test_bhav_bal_endpoint_returns_house_strength() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/strengths/bhav-bal",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "bhav_bal"
    assert len(data["bhav_bal"]) == 12
    assert data["bhav_bal"][0]["score"] > 100
    assert data["bhav_bal"][0]["score_unit"] == "virupa"
    assert "rupa" in data["bhav_bal"][0]
    assert data["bhav_bal"][0]["virupa"] > 100
    assert "normalized_score" in data["bhav_bal"][0]
    assert "components" in data["bhav_bal"][0]
    assert data["bhav_bal"][0]["grade"]


def test_bala_summary_endpoint_returns_all_bala_sections() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/strengths/summary",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "bala_summary"
    assert len(data["sthan_bal"]) == 9
    assert len(data["bhav_bal"]) == 12
    assert len(data["planet_bal"]) == 9


def test_bala_ranking_endpoint_returns_sorted_aggregate_strengths() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/strengths/bala-ranking",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    rankings = data["rankings"]
    scores = [item["total_score"] for item in rankings]
    assert data["chart_type"] == "bala_ranking"
    assert data["scoring_method"] == "normalized_planet_sthan_bhav_aggregate_v2"
    assert len(rankings) == 9
    assert scores == sorted(scores, reverse=True)
    assert {"planet_bal_score", "sthan_bal_score", "bhav_bal_score"} <= set(rankings[0])


def test_bhinna_ashtakavarga_endpoint_returns_planet_tables() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/ashtakavarga/bhinna",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "bhinna_ashtakavarga"
    assert len(data["bhinna_ashtakavarga"]) == 7
    assert len(data["bhinna_ashtakavarga"][0]["points"]) == 12


def test_sarva_ashtakavarga_endpoint_returns_combined_table() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/ashtakavarga/sarva",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "sarva_ashtakavarga"
    assert len(data["sarva_ashtakavarga"]["points"]) == 12
    assert data["sarva_ashtakavarga"]["total_points"] > 0


def test_ashtakavarga_summary_endpoint_returns_summary_sections() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/ashtakavarga/summary",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "ashtakavarga_summary"
    assert len(data["bhinna_ashtakavarga"]) == 7
    assert len(data["sarva_ashtakavarga"]["points"]) == 12
    assert len(data["summary"]["strongest_houses"]) == 3


def test_special_lagnas_endpoint_returns_requested_lagnas() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/special-lagnas/calculate",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    lagna_keys = {lagna["key"] for lagna in data["lagnas"]}
    assert data["chart_type"] == "special_lagnas"
    assert data["atmakaraka_key"]
    assert lagna_keys == {
        "arudha_lagna",
        "upapada_lagna",
        "karakamsha_lagna",
        "varnada_lagna",
        "hora_lagna",
        "ghatika_lagna",
    }


def test_jaimini_padas_endpoint_returns_a1_to_a12_and_aliases() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/special-lagnas/jaimini-padas",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "jaimini_padas"
    assert [pada["key"] for pada in data["padas"]] == [f"A{house}" for house in range(1, 13)]
    assert data["arudha_lagna"]["key"] == "A1"
    assert data["upapada_lagna"]["key"] == "A12"
    assert data["arudha_lagna"]["aliases"] == ["AL"]
    assert data["upapada_lagna"]["aliases"] == ["UL"]


def test_jaimini_karakas_endpoint_returns_seven_karakas_and_kl() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/special-lagnas/jaimini-karakas",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "jaimini_karakas"
    assert [karaka["key"] for karaka in data["karakas"]] == [
        "atmakaraka",
        "amatyakaraka",
        "bhratrikaraka",
        "matrikaraka",
        "putrakaraka",
        "gnatikaraka",
        "darakaraka",
    ]
    assert len(data["karakas"]) == 7
    assert data["karakamsha_lagna"]["key"] == "karakamsha_lagna"


def test_upagrahas_endpoint_returns_mandi_gulika_and_karakamsha() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/upagrahas/calculate",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    keys = {value["key"] for value in data["upagrahas"]}
    assert data["chart_type"] == "upagrahas"
    assert data["karakamsha_lagna"]["key"] == "karakamsha_lagna"
    assert data["atmakaraka_key"]
    assert len(data["upagrahas"]) == 11
    assert {"mandi", "gulika", "dhuma", "upaketu"} <= keys
    assert data["upagrahas"][0]["calculation_basis"] == "sunrise_sunset_segment_ascendant"


def test_states_endpoint_returns_standalone_planet_states() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/states/planets",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "planet_states"
    assert len(data["planet_states"]) == 9
    assert data["planet_states"][0]["dignity_state"]


def test_classifications_endpoint_returns_standalone_classifications() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/classifications/chart",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "classifications"
    assert len(data["classifications"]["planets"]) == 9
    assert len(data["classifications"]["houses"]) == 12


def test_kundli_summary_endpoint_returns_compact_summary() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/summaries/kundli",
        json={
            "birth": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "kundli_summary"
    assert data["ascendant"]["sign"]
    assert data["panchanga"]["tithi"]
    assert data["birth_dasha_lord"]
    assert len(data["strongest_planets"]) == 3
    assert len(data["weakest_planets"]) == 3


def test_transit_snapshot_endpoint_returns_planets_without_location() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/transits/snapshot",
        json={
            "transit": {
                "date": "2026-06-27",
                "time": "12:00:00",
                "timezone": "Asia/Kolkata",
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "transit_snapshot"
    assert data["ascendant"] is None
    assert data["houses"] is None
    assert len(data["planets"]) == 9


def test_transit_snapshot_endpoint_returns_houses_with_location() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/transits/snapshot",
        json={
            "transit": {
                "date": "2026-06-27",
                "time": "12:00:00",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["ascendant"]["sign"]
    assert len(data["houses"]) == 12
    assert len(data["planets"]) == 9


def test_compatibility_endpoint_returns_ashtakoota_scores() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/compatibility/ashtakoota",
        json={
            "profile_a": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            },
            "profile_b": {
                "date": "1992-05-15",
                "time": "08:45:00",
                "timezone": "Asia/Kolkata",
                "latitude": 28.6139,
                "longitude": 77.209,
            },
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "compatibility"
    assert data["method"] == "preliminary_ashtakoota_v1"
    assert len(data["kootas"]) == 8
    assert data["max_score"] == 36


def test_compatibility_summary_endpoint_returns_recommendation() -> None:
    client = TestClient(app)

    response = client.post(
        "/v1/compatibility/summary",
        json={
            "profile_a": {
                "date": "1979-06-12",
                "time": "14:50:14",
                "timezone": "Asia/Kolkata",
                "latitude": 21.14631,
                "longitude": 79.08491,
            },
            "profile_b": {
                "date": "1992-05-15",
                "time": "08:45:00",
                "timezone": "Asia/Kolkata",
                "latitude": 28.6139,
                "longitude": 77.209,
            },
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "compatibility_summary"
    assert data["recommendation"]
    assert "strengths" in data
    assert "concerns" in data
