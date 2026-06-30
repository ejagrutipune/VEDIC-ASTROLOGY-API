from dataclasses import dataclass

from app.core.constants import PLANETARY_RULERSHIPS

BENEFICS = {"jupiter", "venus", "mercury"}
NODES = {"rahu", "ketu"}


@dataclass(frozen=True)
class YogaResult:
    key: str
    name: str
    is_present: bool
    strength: str
    factors: list[str]


def detect_yogas(
    planet_signs: dict[str, int],
    planet_houses: dict[str, int],
    house_signs: dict[int, int],
) -> list[YogaResult]:
    return [
        _budha_aditya(planet_signs),
        _chandra_mangala(planet_signs),
        _gaja_kesari(planet_signs),
        _kemadruma(planet_signs),
        _amala(planet_houses),
        _vesi(planet_signs),
        _vasi(planet_signs),
        _ubhayachari(planet_signs),
        _dhana(planet_signs, house_signs),
        _raja(planet_signs, house_signs),
        _vipreet_raja(planet_houses, house_signs),
    ]


def _budha_aditya(planet_signs: dict[str, int]) -> YogaResult:
    present = planet_signs["sun"] == planet_signs["mercury"]
    return _result(
        "budha_aditya",
        "Budha Aditya Yoga",
        present,
        "Sun and Mercury are in the same sign.",
    )


def _chandra_mangala(planet_signs: dict[str, int]) -> YogaResult:
    present = planet_signs["moon"] == planet_signs["mars"]
    return _result(
        "chandra_mangala",
        "Chandra Mangala Yoga",
        present,
        "Moon and Mars are in the same sign.",
    )


def _gaja_kesari(planet_signs: dict[str, int]) -> YogaResult:
    moon_to_jupiter = _relative_house(planet_signs["moon"], planet_signs["jupiter"])
    present = moon_to_jupiter in {1, 4, 7, 10}
    return _result(
        "gaja_kesari",
        "Gaja Kesari Yoga",
        present,
        "Jupiter is in a kendra from the Moon.",
    )


def _kemadruma(planet_signs: dict[str, int]) -> YogaResult:
    moon_sign = planet_signs["moon"]
    adjacent_signs = {(moon_sign - 1) % 12, (moon_sign + 1) % 12}
    supporting_planets = [
        key
        for key, sign in planet_signs.items()
        if key not in {"sun", "moon", *NODES} and sign in adjacent_signs
    ]
    present = not supporting_planets
    return _result(
        "kemadruma",
        "Kemadruma Yoga",
        present,
        "No non-luminary classical planet occupies the 2nd or 12th sign from the Moon.",
        absent_factor="A non-luminary classical planet supports the Moon from the 2nd or 12th sign.",
    )


def _amala(planet_houses: dict[str, int]) -> YogaResult:
    planets_in_tenth = [key for key in BENEFICS if planet_houses[key] == 10]
    present = bool(planets_in_tenth)
    return YogaResult(
        key="amala",
        name="Amala Yoga",
        is_present=present,
        strength="medium" if present else "none",
        factors=(
            [
                f"{_planet_label(key)} occupies the 10th house from the ascendant."
                for key in planets_in_tenth
            ]
        )
        if present
        else ["No benefic planet occupies the 10th house from the ascendant."],
    )


def _vesi(planet_signs: dict[str, int]) -> YogaResult:
    return _sun_adjacent_yoga(
        "vesi",
        "Vesi Yoga",
        planet_signs,
        offset=1,
        present_factor="A classical planet other than Moon occupies the 2nd sign from the Sun.",
        absent_factor="No classical planet other than Moon occupies the 2nd sign from the Sun.",
    )


def _vasi(planet_signs: dict[str, int]) -> YogaResult:
    return _sun_adjacent_yoga(
        "vasi",
        "Vasi Yoga",
        planet_signs,
        offset=-1,
        present_factor="A classical planet other than Moon occupies the 12th sign from the Sun.",
        absent_factor="No classical planet other than Moon occupies the 12th sign from the Sun.",
    )


def _ubhayachari(planet_signs: dict[str, int]) -> YogaResult:
    second = _planets_in_sign_from_sun(planet_signs, 1)
    twelfth = _planets_in_sign_from_sun(planet_signs, -1)
    present = bool(second and twelfth)
    return YogaResult(
        key="ubhayachari",
        name="Ubhayachari Yoga",
        is_present=present,
        strength="strong" if present else "none",
        factors=(
            [
                "Classical planets other than Moon occupy both the 2nd and 12th signs "
                "from the Sun."
            ]
            if present
            else [
                "Classical planets other than Moon do not occupy both the 2nd and 12th "
                "signs from the Sun."
            ]
        ),
    )


def _dhana(planet_signs: dict[str, int], house_signs: dict[int, int]) -> YogaResult:
    second_lord = _lord_of_sign(house_signs[2])
    eleventh_lord = _lord_of_sign(house_signs[11])
    present = second_lord is not None and eleventh_lord is not None
    if present:
        present = planet_signs[second_lord] == planet_signs[eleventh_lord]
    return _result(
        "dhana",
        "Dhana Yoga",
        present,
        "The 2nd lord and 11th lord are in the same sign.",
        absent_factor="The 2nd lord and 11th lord are not in the same sign.",
    )


def _raja(planet_signs: dict[str, int], house_signs: dict[int, int]) -> YogaResult:
    kendra_lords = {_lord_of_sign(house_signs[house]) for house in (1, 4, 7, 10)}
    trikona_lords = {_lord_of_sign(house_signs[house]) for house in (1, 5, 9)}
    kendra_lords.discard(None)
    trikona_lords.discard(None)
    present = any(
        planet_signs[kendra_lord] == planet_signs[trikona_lord]
        for kendra_lord in kendra_lords
        for trikona_lord in trikona_lords
        if kendra_lord != trikona_lord
    )
    return _result(
        "raja",
        "Raja Yoga",
        present,
        "A kendra lord and trikona lord are in the same sign.",
        absent_factor="No kendra lord and trikona lord conjunction was found.",
    )


def _vipreet_raja(planet_houses: dict[str, int], house_signs: dict[int, int]) -> YogaResult:
    dusthana_lords = {
        house: _lord_of_sign(house_signs[house])
        for house in (6, 8, 12)
        if _lord_of_sign(house_signs[house]) is not None
    }
    present = any(
        planet_houses[lord] in {6, 8, 12}
        for lord in dusthana_lords.values()
    )
    return _result(
        "vipreet_raja",
        "Vipreet Raja Yoga",
        present,
        "A 6th, 8th, or 12th lord occupies a dusthana house.",
        absent_factor="No 6th, 8th, or 12th lord occupies a dusthana house.",
    )


def _sun_adjacent_yoga(
    key: str,
    name: str,
    planet_signs: dict[str, int],
    offset: int,
    present_factor: str,
    absent_factor: str,
) -> YogaResult:
    present = bool(_planets_in_sign_from_sun(planet_signs, offset))
    return _result(key, name, present, present_factor, absent_factor=absent_factor)


def _planets_in_sign_from_sun(planet_signs: dict[str, int], offset: int) -> list[str]:
    target_sign = (planet_signs["sun"] + offset) % 12
    return [
        key
        for key, sign in planet_signs.items()
        if key not in {"sun", "moon", *NODES} and sign == target_sign
    ]


def _relative_house(from_sign: int, to_sign: int) -> int:
    return ((to_sign - from_sign) % 12) + 1


def _lord_of_sign(sign: int) -> str | None:
    for planet_key, signs in PLANETARY_RULERSHIPS.items():
        if sign in signs:
            return planet_key
    return None


def _result(
    key: str,
    name: str,
    present: bool,
    present_factor: str,
    absent_factor: str | None = None,
) -> YogaResult:
    return YogaResult(
        key=key,
        name=name,
        is_present=present,
        strength="medium" if present else "none",
        factors=[present_factor if present else absent_factor or f"{name} rule is not satisfied."],
    )


def _planet_label(planet_key: str) -> str:
    return planet_key.replace("_", " ").title()
