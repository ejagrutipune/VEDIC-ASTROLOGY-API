from datetime import datetime
from zoneinfo import ZoneInfo

from app.engine.upagrahas import calculate_upagrahas


def test_upagrahas_include_mandi_gulika_and_solar_points() -> None:
    values = calculate_upagrahas(
        datetime(1990, 1, 1, 12, 30, tzinfo=ZoneInfo("Asia/Kolkata")),
        ascendant_longitude=100,
        sun_longitude=250,
    )

    keys = [value.key for value in values]
    assert keys == [
        "mandi",
        "gulika",
        "yamakantaka",
        "ardhaprahara",
        "kala",
        "mrityu",
        "dhuma",
        "vyatipata",
        "parivesha",
        "indrachapa",
        "upaketu",
    ]
    assert all(0 <= value.longitude < 360 for value in values)
    assert all(1 <= value.house <= 12 for value in values)


def test_dhuma_uses_solar_offset() -> None:
    values = {
        value.key: value
        for value in calculate_upagrahas(
            datetime(1990, 1, 1, 12, 30, tzinfo=ZoneInfo("Asia/Kolkata")),
            ascendant_longitude=0,
            sun_longitude=10,
        )
    }

    assert round(values["dhuma"].longitude, 2) == 143.33
    assert round(values["upaketu"].longitude, 2) == 340.0
