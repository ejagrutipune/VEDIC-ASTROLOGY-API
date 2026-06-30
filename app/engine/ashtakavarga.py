from dataclasses import dataclass


ASHTAKAVARGA_PLANETS = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn")
CONTRIBUTORS = (*ASHTAKAVARGA_PLANETS, "ascendant")

CLASSICAL_TOTAL_POINTS = {
    "sun": 48,
    "moon": 49,
    "mars": 39,
    "mercury": 54,
    "jupiter": 56,
    "venus": 52,
    "saturn": 39,
}

SARVA_TOTAL_POINTS = sum(CLASSICAL_TOTAL_POINTS.values())

BINDU_OFFSETS = {
    "sun": {
        "sun": {1, 2, 4, 7, 8, 9},
        "moon": {3, 6, 7, 10, 11, 12},
        "mars": {1, 2, 4, 7, 8, 10},
        "mercury": {1, 2, 4, 6, 8, 11},
        "jupiter": {1, 2, 5, 7, 9, 11},
        "venus": {1, 2, 3, 4, 8, 11},
        "saturn": {3, 5, 6, 10, 11, 12},
        "ascendant": {1, 4, 7, 9, 10, 11},
    },
    "moon": {
        "sun": {1, 2, 4, 7, 8, 9, 11},
        "moon": {1, 3, 6, 7, 10, 11},
        "mars": {1, 2, 4, 7, 8, 10},
        "mercury": {1, 2, 4, 6, 8, 11},
        "jupiter": {1, 2, 5, 7, 9, 11},
        "venus": {1, 2, 3, 4, 8, 11},
        "saturn": {3, 5, 6, 10, 11, 12},
        "ascendant": {1, 4, 7, 9, 10, 11},
    },
    "mars": {
        "sun": {1, 2, 4, 7, 8},
        "moon": {3, 6, 7, 10, 11},
        "mars": {1, 2, 4, 7, 10},
        "mercury": {1, 2, 4, 6, 11},
        "jupiter": {1, 2, 5, 9, 11},
        "venus": {1, 2, 3, 8, 11},
        "saturn": {3, 5, 10, 11},
        "ascendant": {1, 4, 7, 10, 11},
    },
    "mercury": {
        "sun": {1, 2, 4, 7, 8, 9, 11},
        "moon": {1, 3, 6, 7, 10, 11, 12},
        "mars": {1, 2, 4, 7, 8, 10, 11},
        "mercury": {1, 2, 4, 6, 8, 10, 11},
        "jupiter": {1, 2, 5, 7, 9, 11, 12},
        "venus": {1, 2, 3, 4, 8, 11},
        "saturn": {3, 5, 6, 10, 11, 12},
        "ascendant": {1, 4, 7, 9, 10, 11, 12},
    },
    "jupiter": {
        "sun": {1, 2, 4, 7, 8, 9, 11},
        "moon": {1, 3, 6, 7, 10, 11, 12},
        "mars": {1, 2, 4, 7, 8, 10, 11},
        "mercury": {1, 2, 4, 6, 8, 10, 11},
        "jupiter": {1, 2, 4, 5, 7, 9, 11},
        "venus": {1, 2, 3, 4, 8, 9, 11},
        "saturn": {3, 5, 6, 10, 11, 12, 1},
        "ascendant": {1, 4, 5, 7, 9, 10, 11},
    },
    "venus": {
        "sun": {1, 2, 4, 7, 8, 9, 11},
        "moon": {1, 3, 6, 7, 10, 11, 12},
        "mars": {1, 2, 4, 7, 8, 10, 11},
        "mercury": {1, 2, 4, 6, 8, 10, 11},
        "jupiter": {1, 2, 5, 7, 9, 11},
        "venus": {1, 2, 3, 4, 8, 11},
        "saturn": {3, 5, 6, 10, 11, 12},
        "ascendant": {1, 4, 7, 9, 10, 11},
    },
    "saturn": {
        "sun": {1, 2, 4, 7, 8},
        "moon": {3, 6, 7, 10, 11},
        "mars": {1, 2, 4, 7, 10},
        "mercury": {1, 2, 4, 6, 11},
        "jupiter": {1, 2, 5, 9, 11},
        "venus": {1, 2, 3, 8, 11},
        "saturn": {3, 5, 10, 11},
        "ascendant": {1, 4, 7, 10, 11},
    },
}


@dataclass(frozen=True)
class BhinnaAshtakavarga:
    planet_key: str
    points: list[int]
    total_points: int
    expected_total_points: int
    factors: list[str]


@dataclass(frozen=True)
class SarvaAshtakavarga:
    points: list[int]
    total_points: int
    expected_total_points: int


@dataclass(frozen=True)
class AshtakavargaSummary:
    strongest_houses: list[int]
    weakest_houses: list[int]
    transit_supportive_houses: list[int]
    transit_sensitive_houses: list[int]
    factors: list[str]


def calculate_bhinna_ashtakavarga(
    planet_key: str,
    contributor_signs: dict[str, int],
) -> BhinnaAshtakavarga:
    points = [0] * 12
    contributor_offsets = BINDU_OFFSETS[planet_key]

    for contributor_key in CONTRIBUTORS:
        contributor_sign = contributor_signs[contributor_key]
        for offset in contributor_offsets[contributor_key]:
            sign = (contributor_sign + offset - 1) % 12
            points[sign] += 1

    total_points = sum(points)
    expected_total_points = CLASSICAL_TOTAL_POINTS[planet_key]
    if total_points != expected_total_points:
        raise ValueError(
            f"{planet_key} Bhinna Ashtakavarga total {total_points} "
            f"does not match expected {expected_total_points}."
        )

    return BhinnaAshtakavarga(
        planet_key=planet_key,
        points=points,
        total_points=total_points,
        expected_total_points=expected_total_points,
        factors=[
            "Preliminary Bhinna Ashtakavarga uses planet-specific contributor offsets.",
            "The table is validated against the traditional total bindu count.",
        ],
    )


def calculate_sarva_ashtakavarga(
    bhinna: list[BhinnaAshtakavarga],
) -> SarvaAshtakavarga:
    points = [sum(value.points[index] for value in bhinna) for index in range(12)]
    total_points = sum(points)
    if total_points != SARVA_TOTAL_POINTS:
        raise ValueError(
            f"Sarva Ashtakavarga total {total_points} does not match "
            f"expected {SARVA_TOTAL_POINTS}."
        )
    return SarvaAshtakavarga(
        points=points,
        total_points=total_points,
        expected_total_points=SARVA_TOTAL_POINTS,
    )


def summarize_ashtakavarga(points: list[int]) -> AshtakavargaSummary:
    strongest = _ranked_houses(points, reverse=True)[:3]
    weakest = _ranked_houses(points, reverse=False)[:3]
    supportive = [index + 1 for index, value in enumerate(points) if value >= 30]
    sensitive = [index + 1 for index, value in enumerate(points) if value <= 22]

    return AshtakavargaSummary(
        strongest_houses=strongest,
        weakest_houses=weakest,
        transit_supportive_houses=supportive,
        transit_sensitive_houses=sensitive,
        factors=[
            "Houses with higher Sarvashtakavarga points are treated as more supportive.",
            "Houses with lower Sarvashtakavarga points are treated as more sensitive.",
        ],
    )


def _ranked_houses(points: list[int], reverse: bool) -> list[int]:
    return [
        index + 1
        for index, _ in sorted(
            enumerate(points),
            key=lambda item: (item[1], -item[0]) if reverse else (item[1], item[0]),
            reverse=reverse,
        )
    ]
