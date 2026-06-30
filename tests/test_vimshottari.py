from datetime import datetime

from app.engine.vimshottari import active_vimshottari_period, calculate_vimshottari


def test_vimshottari_starts_from_nakshatra_lord_with_full_balance_at_start() -> None:
    birth = datetime(2000, 1, 1, 12, 0, 0)

    timeline = calculate_vimshottari(0, birth)

    assert timeline.moon_nakshatra == "Ashwini"
    assert timeline.birth_dasha_lord_key == "ketu"
    assert timeline.balance_years == 7
    assert timeline.mahadashas[0].lord_key == "ketu"
    assert timeline.mahadashas[1].lord_key == "venus"
    assert len(timeline.mahadashas[0].antardashas) == 9
    assert timeline.mahadashas[0].antardashas[0].lord_key == "ketu"
    assert timeline.mahadashas[0].antardashas[1].lord_key == "venus"
    assert timeline.mahadashas[0].antardashas[0].pratyantardashas
    assert timeline.mahadashas[0].antardashas[0].pratyantardashas[0].lord_key == "ketu"


def test_vimshottari_balance_reduces_by_elapsed_nakshatra_fraction() -> None:
    birth = datetime(2000, 1, 1, 12, 0, 0)

    timeline = calculate_vimshottari(20, birth)

    assert timeline.moon_nakshatra == "Bharani"
    assert timeline.birth_dasha_lord_key == "venus"
    assert round(timeline.balance_years, 2) == 10.0


def test_vimshottari_antardasha_duration_is_proportional_to_mahadasha() -> None:
    birth = datetime(2000, 1, 1, 12, 0, 0)

    timeline = calculate_vimshottari(0, birth)
    ketu_mahadasha = timeline.mahadashas[0]

    assert round(ketu_mahadasha.antardashas[0].duration_years, 4) == round(7 * 7 / 120, 4)
    assert round(ketu_mahadasha.antardashas[1].duration_years, 4) == round(7 * 20 / 120, 4)
    assert ketu_mahadasha.antardashas[0].start == ketu_mahadasha.start


def test_vimshottari_pratyantardasha_duration_is_proportional_to_antardasha() -> None:
    birth = datetime(2000, 1, 1, 12, 0, 0)

    timeline = calculate_vimshottari(0, birth)
    ketu_antardasha = timeline.mahadashas[0].antardashas[0]

    assert ketu_antardasha.pratyantardashas is not None
    assert round(ketu_antardasha.pratyantardashas[0].duration_years, 5) == round(
        (7 * 7 / 120) * 7 / 120,
        5,
    )
    assert ketu_antardasha.pratyantardashas[0].start == ketu_antardasha.start


def test_active_vimshottari_period_finds_nested_periods() -> None:
    birth = datetime(2000, 1, 1, 12, 0, 0)
    timeline = calculate_vimshottari(0, birth)

    active = active_vimshottari_period(timeline, birth)

    assert active.mahadasha.lord_key == "ketu"
    assert active.antardasha.lord_key == "ketu"
    assert active.pratyantardasha.lord_key == "ketu"
