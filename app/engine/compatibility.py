from dataclasses import dataclass

from app.core.constants import PLANETARY_RULERSHIPS, PLANETS

KOOTA_MAX_SCORES = {
    "varna": 1.0,
    "vashya": 2.0,
    "tara": 3.0,
    "yoni": 4.0,
    "graha_maitri": 5.0,
    "gana": 6.0,
    "bhakoot": 7.0,
    "nadi": 8.0,
}

SIGN_ELEMENTS = {
    0: "fire",
    1: "earth",
    2: "air",
    3: "water",
    4: "fire",
    5: "earth",
    6: "air",
    7: "water",
    8: "fire",
    9: "earth",
    10: "air",
    11: "water",
}

VARNA_BY_ELEMENT = {
    "water": "brahmin",
    "fire": "kshatriya",
    "earth": "vaishya",
    "air": "shudra",
}

GRAHA_FRIENDS = {
    "sun": {"moon", "mars", "jupiter"},
    "moon": {"sun", "mercury"},
    "mars": {"sun", "moon", "jupiter"},
    "mercury": {"sun", "venus"},
    "jupiter": {"sun", "moon", "mars"},
    "venus": {"mercury", "saturn"},
    "saturn": {"mercury", "venus"},
}

GANA_SEQUENCE = ["deva", "manushya", "rakshasa"]
NADI_SEQUENCE = ["adi", "madhya", "antya"]
YONI_SEQUENCE = [
    "ashwa",
    "gaja",
    "mesha",
    "sarpa",
    "shwan",
    "marjara",
    "mushaka",
    "gau",
    "mahisha",
    "vyaghra",
    "mriga",
    "vanara",
    "nakula",
    "simha",
]


@dataclass(frozen=True)
class CompatibilityProfile:
    moon_longitude: float
    moon_sign_index: int
    moon_nakshatra_index: int
    moon_sign: str
    moon_nakshatra: str


@dataclass(frozen=True)
class KootaScore:
    key: str
    name: str
    score: float
    max_score: float
    factors: list[str]


@dataclass(frozen=True)
class CompatibilityResult:
    profile_a: CompatibilityProfile
    profile_b: CompatibilityProfile
    total_score: float
    max_score: float
    verdict: str
    kootas: list[KootaScore]


def calculate_ashtakoota(
    profile_a: CompatibilityProfile,
    profile_b: CompatibilityProfile,
) -> CompatibilityResult:
    kootas = [
        _varna(profile_a, profile_b),
        _vashya(profile_a, profile_b),
        _tara(profile_a, profile_b),
        _yoni(profile_a, profile_b),
        _graha_maitri(profile_a, profile_b),
        _gana(profile_a, profile_b),
        _bhakoot(profile_a, profile_b),
        _nadi(profile_a, profile_b),
    ]
    total_score = sum(koota.score for koota in kootas)
    max_score = sum(KOOTA_MAX_SCORES.values())
    return CompatibilityResult(
        profile_a=profile_a,
        profile_b=profile_b,
        total_score=total_score,
        max_score=max_score,
        verdict=_verdict(total_score),
        kootas=kootas,
    )


def _varna(profile_a: CompatibilityProfile, profile_b: CompatibilityProfile) -> KootaScore:
    varna_a = VARNA_BY_ELEMENT[SIGN_ELEMENTS[profile_a.moon_sign_index]]
    varna_b = VARNA_BY_ELEMENT[SIGN_ELEMENTS[profile_b.moon_sign_index]]
    score = 1.0 if varna_a == varna_b else 0.0
    return _score("varna", "Varna", score, [f"Varna A: {varna_a}; Varna B: {varna_b}."])


def _vashya(profile_a: CompatibilityProfile, profile_b: CompatibilityProfile) -> KootaScore:
    element_a = SIGN_ELEMENTS[profile_a.moon_sign_index]
    element_b = SIGN_ELEMENTS[profile_b.moon_sign_index]
    score = 2.0 if element_a == element_b else 1.0 if {element_a, element_b} != {"fire", "water"} else 0.0
    return _score("vashya", "Vashya", score, [f"Element A: {element_a}; Element B: {element_b}."])


def _tara(profile_a: CompatibilityProfile, profile_b: CompatibilityProfile) -> KootaScore:
    distance_ab = _nakshatra_distance(profile_a.moon_nakshatra_index, profile_b.moon_nakshatra_index)
    distance_ba = _nakshatra_distance(profile_b.moon_nakshatra_index, profile_a.moon_nakshatra_index)
    auspicious = {1, 3, 5, 7}
    ab_good = distance_ab % 9 in auspicious
    ba_good = distance_ba % 9 in auspicious
    score = 3.0 if ab_good and ba_good else 1.5 if ab_good or ba_good else 0.0
    return _score("tara", "Tara", score, [f"Nakshatra distances are {distance_ab} and {distance_ba}."])


def _yoni(profile_a: CompatibilityProfile, profile_b: CompatibilityProfile) -> KootaScore:
    yoni_a = YONI_SEQUENCE[profile_a.moon_nakshatra_index % len(YONI_SEQUENCE)]
    yoni_b = YONI_SEQUENCE[profile_b.moon_nakshatra_index % len(YONI_SEQUENCE)]
    score = 4.0 if yoni_a == yoni_b else 2.0
    return _score("yoni", "Yoni", score, [f"Yoni A: {yoni_a}; Yoni B: {yoni_b}."])


def _graha_maitri(profile_a: CompatibilityProfile, profile_b: CompatibilityProfile) -> KootaScore:
    lord_a = _sign_lord(profile_a.moon_sign_index)
    lord_b = _sign_lord(profile_b.moon_sign_index)
    if lord_a == lord_b:
        score = 5.0
    elif lord_b in GRAHA_FRIENDS.get(lord_a, set()) and lord_a in GRAHA_FRIENDS.get(lord_b, set()):
        score = 4.0
    elif lord_b in GRAHA_FRIENDS.get(lord_a, set()) or lord_a in GRAHA_FRIENDS.get(lord_b, set()):
        score = 3.0
    else:
        score = 1.0
    return _score(
        "graha_maitri",
        "Graha Maitri",
        score,
        [f"Moon sign lords are {PLANETS[lord_a]} and {PLANETS[lord_b]}."],
    )


def _gana(profile_a: CompatibilityProfile, profile_b: CompatibilityProfile) -> KootaScore:
    gana_a = GANA_SEQUENCE[profile_a.moon_nakshatra_index % 3]
    gana_b = GANA_SEQUENCE[profile_b.moon_nakshatra_index % 3]
    if gana_a == gana_b:
        score = 6.0
    elif {gana_a, gana_b} == {"deva", "manushya"}:
        score = 5.0
    elif {gana_a, gana_b} == {"manushya", "rakshasa"}:
        score = 3.0
    else:
        score = 1.0
    return _score("gana", "Gana", score, [f"Gana A: {gana_a}; Gana B: {gana_b}."])


def _bhakoot(profile_a: CompatibilityProfile, profile_b: CompatibilityProfile) -> KootaScore:
    distance = ((profile_b.moon_sign_index - profile_a.moon_sign_index) % 12) + 1
    score = 0.0 if distance in {2, 6, 8, 12} else 7.0
    return _score("bhakoot", "Bhakoot", score, [f"Moon sign distance is {distance}."])


def _nadi(profile_a: CompatibilityProfile, profile_b: CompatibilityProfile) -> KootaScore:
    nadi_a = NADI_SEQUENCE[profile_a.moon_nakshatra_index % 3]
    nadi_b = NADI_SEQUENCE[profile_b.moon_nakshatra_index % 3]
    score = 0.0 if nadi_a == nadi_b else 8.0
    return _score("nadi", "Nadi", score, [f"Nadi A: {nadi_a}; Nadi B: {nadi_b}."])


def _score(key: str, name: str, score: float, factors: list[str]) -> KootaScore:
    return KootaScore(
        key=key,
        name=name,
        score=score,
        max_score=KOOTA_MAX_SCORES[key],
        factors=factors,
    )


def _nakshatra_distance(start: int, end: int) -> int:
    return ((end - start) % 27) + 1


def _sign_lord(sign_index: int) -> str:
    return next(
        planet_key
        for planet_key, signs in PLANETARY_RULERSHIPS.items()
        if sign_index in signs
    )


def _verdict(total_score: float) -> str:
    if total_score >= 28:
        return "strong"
    if total_score >= 18:
        return "acceptable"
    return "challenging"
