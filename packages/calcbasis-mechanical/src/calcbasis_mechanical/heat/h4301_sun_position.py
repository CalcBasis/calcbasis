"""mechanical/H-4301 — position of the sun."""

from __future__ import annotations

import math
from datetime import date

from calcbasis import Calculation, Output, Param, Source, register

from ._common import own, positive, scope_error

CALC_ID = "mechanical/H-4301"


NOAA = Source(
    title="General solar position calculations",
    publisher="NOAA Global Monitoring Division",
    license_status="public_domain",
    section="Whole paper",
    url="https://gml.noaa.gov/grad/solcalc/solareqns.PDF",
    note="Read for the series of the declination and the equation of time and for the rules for sunrise and sunset.",
)
SPHERE = own(
    "Direction of the sun from two angles on the sphere",
    "Derived as the direction in the plane of the horizon; it gives the quadrant without a case distinction.",
)


def _formula(v, ctx):
    try:
        day = date(int(v["year"]), int(v["month"]), int(v["day"]))
    except ValueError:
        raise scope_error(CALC_ID, "this day does not exist.", "Check month and day.") from None
    first = date(day.year, 1, 1)
    days = (date(day.year + 1, 1, 1) - first).days
    clock = v["clock_time"]
    g = 2.0 * math.pi / days * ((day - first).days + (clock - 12.0) / 24.0)
    late = 229.18 * (
        0.000075
        + 0.001868 * math.cos(g)
        - 0.032077 * math.sin(g)
        - 0.014615 * math.cos(2 * g)
        - 0.040849 * math.sin(2 * g)
    )
    tilt = (
        0.006918
        - 0.399912 * math.cos(g)
        + 0.070257 * math.sin(g)
        - 0.006758 * math.cos(2 * g)
        + 0.000907 * math.sin(2 * g)
        - 0.002697 * math.cos(3 * g)
        + 0.00148 * math.sin(3 * g)
    )
    place = math.radians(v["latitude"])
    noon = 12.0 - late / 60.0 - v["longitude"] / 15.0 + v["time_zone"]
    angle = (15.0 * (clock - noon) + 180.0) % 360.0 - 180.0
    turn = math.radians(angle)
    sine = math.sin(place) * math.sin(tilt) + math.cos(place) * math.cos(tilt) * math.cos(turn)
    height = math.asin(min(max(sine, -1.0), 1.0))
    east = -math.cos(tilt) * math.sin(turn)
    north = math.cos(place) * math.sin(tilt) - math.sin(place) * math.cos(tilt) * math.cos(turn)
    out = {
        "elevation": math.degrees(height),
        "azimuth": math.degrees(math.atan2(east, north)) % 360.0,
        "declination": math.degrees(tilt),
        "equation_of_time": late,
        "hour_angle": angle,
        "solar_time": (angle + 180.0) / 15.0,
        "solar_noon": noon,
    }
    edge = math.cos(place) * math.cos(tilt)
    low = math.cos(math.radians(90.833)) - math.sin(place) * math.sin(tilt)
    if abs(low) < edge:
        half = math.degrees(math.acos(low / edge)) / 15.0
        out.update(sunrise=noon - half, sunset=noon + half, day_length=2.0 * half)
    else:
        ctx.warn("no_sunrise", "The sun stays " + ("up" if low < 0.0 else "down") + " all day.")
    if height <= 0.0:
        ctx.warn("sun_down", "The sun is below the horizon.")
    if v["object_height"] is not None and height > 0.0:
        out["shadow_length"] = v["object_height"] / math.tan(height)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Position of the sun: elevation, azimuth, sunrise and sunset",
        version="1.0.0",
        summary=(
            "Height of the sun above the horizon and its compass direction for any place, day and clock time, "
            "with sunrise, solar noon, sunset, length of the day and the length of a shadow."
        ),
        keywords=(
            "solar position calculation",
            "sun elevation and azimuth",
            "solar altitude angle",
            "sunrise sunset time",
            "equation of time",
            "solar declination",
            "太阳高度角",
            "太阳方位角",
            "日出日落时间",
            "太阳赤纬",
            "时差 真太阳时",
            "影子长度计算",
        ),
        inputs=(
            Param("year", "Year.", unit="1", symbol="Y", whole=True, hard_min=1950.0, hard_max=2100.0),
            Param("month", "Month.", unit="1", symbol="M", whole=True, hard_min=1.0, hard_max=12.0),
            Param("day", "Day of the month.", unit="1", symbol="d", whole=True, hard_min=1.0, hard_max=31.0),
            Param(
                "clock_time",
                "Clock time, minutes as a part of the hour: 14.5 h is 14:30.",
                unit="h",
                symbol="τ",
                hard_min=0.0,
                hard_max=24.0,
            ),
            Param(
                "time_zone",
                "Hours the clock is ahead of UTC, summer time included; 8 h for China, negative in America.",
                unit="h",
                symbol="z",
                hard_min=-12.0,
                hard_max=14.0,
            ),
            Param("latitude", "Latitude, north positive.", unit="deg", symbol="φ", hard_min=-90.0, hard_max=90.0),
            Param("longitude", "Longitude, east positive.", unit="deg", symbol="λ", hard_min=-180.0, hard_max=180.0),
            positive(
                "object_height",
                "Height of an object, for the length of its shadow on level ground.",
                "m",
                "H",
                required=False,
            ),
        ),
        outputs=(
            Output(
                "elevation",
                "Height of the centre of the sun above the horizon, without the bending of light in the air.",
                "deg",
                "α_s",
            ),
            Output("azimuth", "Compass direction of the sun, clockwise from north; south is 180°.", "deg", "a_s"),
            Output("declination", "Declination of the sun.", "deg", "δ"),
            Output("equation_of_time", "Solar time less mean time.", "min", "E_t"),
            Output("hour_angle", "Hour angle, 0 at solar noon, 15° per hour.", "deg", "ω"),
            Output("solar_time", "True solar time.", "h", "τ_s"),
            Output("solar_noon", "Clock time of solar noon.", "h", "τ_n"),
            Output("sunrise", "Clock time of sunrise.", "h", "τ_r"),
            Output("sunset", "Clock time of sunset.", "h", "τ_u"),
            Output("day_length", "Time from sunrise to sunset.", "h", "τ_d"),
            Output("shadow_length", "Length of the shadow.", "m", "L"),
        ),
        formulas=(
            "γ = 2·π/n·[N − 1 + (τ − 12)/24], n = 365 or 366",
            "E_t = 229.18·(0.000075 + 0.001868·cos γ − 0.032077·sin γ − 0.014615·cos 2·γ − 0.040849·sin 2·γ)",
            (
                "δ = 0.006918 − 0.399912·cos γ + 0.070257·sin γ − 0.006758·cos 2·γ + 0.000907·sin 2·γ − 0.002697·cos "
                "3·γ + 0.00148·sin 3·γ"
            ),
            "τ_s = τ + E_t/60 + λ/15 − z, ω = 15·τ_s − 180",
            "sin α_s = sin φ·sin δ + cos φ·cos δ·cos ω",
            "tan a_s = −cos δ·sin ω/(cos φ·sin δ − sin φ·cos δ·cos ω)",
            "cos ω_0 = cos 90.833°/(cos φ·cos δ) − tan φ·tan δ",
            "τ_n = 12 − E_t/60 − λ/15 + z, τ_r = τ_n − ω_0/15, τ_u = τ_n + ω_0/15, τ_d = 2·ω_0/15",
            "L = H/tan α_s",
        ),
        assumptions=(
            (
                "Sunrise and sunset are the moments when the upper rim of the sun touches a free horizon at sea "
                "level: its centre is 0.833° below, with the usual bending of light."
            ),
            "Declination and equation of time are those of the clock time put in, also for sunrise and sunset.",
        ),
        limitations=(
            (
                "Compared with the exact algorithm of the U.S. renewable energy laboratory for the years 2024 to "
                "2031, the elevation is off by up to 0.6° (0.2° on average) and the equation of time by up to 0.9 "
                "min. For tracking concentrators use a finer algorithm."
            ),
            (
                "Near the poles there are days without sunrise or sunset; then these are left out and a warning is "
                "given."
            ),
            "Hills, buildings and the height of the place are not included.",
        ),
        sources=(
            NOAA,
            SPHERE,
        ),
        related=(
            "mechanical/H-4302",
            "mechanical/H-7204",
            "mechanical/D-4308",
        ),
        formula=_formula,
    )
)
