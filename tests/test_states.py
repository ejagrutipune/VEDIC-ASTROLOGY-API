from app.engine.states import calculate_planet_state


def test_state_calculates_age_avastha_for_odd_signs() -> None:
    state = calculate_planet_state("sun", longitude=14, dignity="neutral")

    assert state.age_avastha == "yuva"
    assert state.dignity_state == "shanta"


def test_state_reverses_age_avastha_for_even_signs() -> None:
    state = calculate_planet_state("moon", longitude=34, dignity="exalted")

    assert state.age_avastha == "mrita"
    assert state.dignity_state == "deepta"


def test_state_maps_own_sign_to_svastha() -> None:
    state = calculate_planet_state("mars", longitude=210, dignity="own_sign")

    assert state.dignity_state == "svastha"
