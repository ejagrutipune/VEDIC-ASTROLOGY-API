from dataclasses import dataclass
from datetime import datetime, timezone

import swisseph as swe


AYANAMSA_MODES = {
    "lahiri": swe.SIDM_LAHIRI,
    "raman": swe.SIDM_RAMAN,
    "krishnamurti": swe.SIDM_KRISHNAMURTI,
    "yukteshwar": swe.SIDM_SURYASIDDHANTA,
}

SWISS_PLANETS = {
    "sun": swe.SUN,
    "moon": swe.MOON,
    "mars": swe.MARS,
    "mercury": swe.MERCURY,
    "jupiter": swe.JUPITER,
    "venus": swe.VENUS,
    "saturn": swe.SATURN,
    "rahu": swe.MEAN_NODE,
}


@dataclass(frozen=True)
class BodyPosition:
    longitude: float
    latitude: float
    speed_longitude: float
    is_retrograde: bool


class SwissEphemeris:
    def set_ayanamsa(self, ayanamsa: str) -> None:
        swe.set_sid_mode(AYANAMSA_MODES[ayanamsa])

    def julian_day(self, birth_datetime: datetime) -> float:
        utc_dt = birth_datetime.astimezone(timezone.utc)
        hour = (
            utc_dt.hour
            + utc_dt.minute / 60.0
            + utc_dt.second / 3600.0
            + utc_dt.microsecond / 3_600_000_000.0
        )
        return swe.julday(utc_dt.year, utc_dt.month, utc_dt.day, hour)

    def body_position(self, julian_day: float, planet_key: str) -> BodyPosition:
        flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED
        values, _ = swe.calc_ut(julian_day, SWISS_PLANETS[planet_key], flags)
        longitude, latitude, _, speed_longitude = values[:4]
        return BodyPosition(
            longitude=longitude % 360.0,
            latitude=latitude,
            speed_longitude=speed_longitude,
            is_retrograde=speed_longitude < 0,
        )

    def tropical_body_position(self, julian_day: float, planet_key: str) -> BodyPosition:
        flags = swe.FLG_SWIEPH | swe.FLG_SPEED
        values, _ = swe.calc_ut(julian_day, SWISS_PLANETS[planet_key], flags)
        longitude, latitude, _, speed_longitude = values[:4]
        return BodyPosition(
            longitude=longitude % 360.0,
            latitude=latitude,
            speed_longitude=speed_longitude,
            is_retrograde=speed_longitude < 0,
        )

    def declination(self, julian_day: float, planet_key: str) -> float:
        flags = swe.FLG_SWIEPH | swe.FLG_EQUATORIAL
        values, _ = swe.calc_ut(julian_day, SWISS_PLANETS[planet_key], flags)
        return values[1]

    def ascendant(self, julian_day: float, latitude: float, longitude: float) -> float:
        houses, ascmc = swe.houses_ex(
            julian_day,
            latitude,
            longitude,
            b"W",
            swe.FLG_SIDEREAL,
        )
        return ascmc[0] % 360.0

    def sun_event(self, julian_day: float, latitude: float, longitude: float, event: str) -> float:
        event_flag = swe.CALC_RISE if event == "rise" else swe.CALC_SET
        _, values = swe.rise_trans(
            julian_day,
            swe.SUN,
            event_flag,
            (longitude, latitude, 0),
            flags=swe.FLG_SWIEPH,
        )
        return values[0]
