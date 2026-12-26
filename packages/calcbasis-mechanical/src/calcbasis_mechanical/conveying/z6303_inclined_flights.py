"""mechanical/Z-6303 — filling and flow of an inclined flight conveyor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FLIGHT_WEDGE, G

CALC_ID = "mechanical/Z-6303"


def _formula(v, ctx):
    high, pitch, level = v["flight_height"], v["flight_pitch"], v["level_filling"]
    slope = math.radians(v["slope"])
    fall = math.tan(max(0.0, slope - math.radians(v["moving_repose"])))
    out = {}
    if fall * pitch <= high:
        room = 1.0 - pitch * fall / (2.0 * high)
        out["wedge_length"] = pitch
    else:
        room = high / (2.0 * pitch * fall)
        out["wedge_length"] = high / fall
        ctx.warn("gap_between_flights", "The material no longer reaches the next flight: a shorter pitch carries more.")
    if fall > 1e-9:
        out["useful_pitch"] = high / fall
    filling = min(level, room)
    line = v["trough_width"] * high * v["bulk_density"] * filling / 1e6
    # slope at which the wedge holds just the filling of the level
    if level >= 0.5:
        edge = math.atan(2.0 * high * (1.0 - level) / pitch)
    else:
        edge = math.atan(high / (2.0 * pitch * level))
    return out | {
        "filling": filling,
        "slope_factor": filling / level,
        "mass_flow": 3.6 * line * v["speed"],
        "line_load": line,
        "full_slope": v["moving_repose"] + math.degrees(edge),
        "flight_push": line * pitch / 1000.0 * G * math.sin(slope),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Filling and flow of an inclined flight conveyor",
        version="1.0.0",
        summary="Section of material in front of each flight of an inclined scraper conveyor, its share of the level filling, the flow, and the slope from which the flights are no longer filled over their whole pitch.",
        keywords=(
            "inclined scraper conveyor",
            "flight conveyor",
            "filling factor",
            "flight pitch",
            "slope",
            "倾斜刮板机",
            "刮板输送机",
            "充满系数",
            "倾角折减",
            "刮板间距",
        ),
        inputs=(
            Param("trough_width", "Width of the trough.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "flight_height", "Height of the flights.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "flight_pitch", "Distance of the flights.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("speed", "Speed of the chain.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param("slope", "Slope of the conveyor.", unit="deg", symbol="δ", hard_min=0.0, hard_max=80.0),
            Param(
                "moving_repose",
                "Angle at which the surface stands while the conveyor runs.",
                unit="deg",
                symbol="β_d",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "level_filling",
                "Share of the space between the flights that is filled on the level.",
                symbol="φ_0",
                required=False,
                default=1.0,
                default_reason="full to the top of the flights",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("filling", "Share of the space between the flights.", "1", "φ"),
            Output("slope_factor", "Filling over that on the level.", "1", "k_δ"),
            Output("mass_flow", "Flow.", "t/h", "Q"),
            Output("line_load", "Material per length.", "kg/m", "q"),
            Output("wedge_length", "Length of the material in front of a flight.", "mm", "x_w"),
            Output("full_slope", "Slope up to which the filling of the level stays.", "deg", "δ_1"),
            Output("useful_pitch", "Pitch above which nothing is gained.", "mm", "t_1"),
            Output("flight_push", "Weight along the slope that rests on one flight.", "N", "F_1"),
        ),
        formulas=(
            "φ = min(φ_0, 1 − t·tan(δ − β_d)/(2·h)) if t·tan(δ − β_d) ≤ h",
            "φ = min(φ_0, h/(2·t·tan(δ − β_d))) otherwise",
            "Q = 3.6·10⁻⁶·b·h·v·ρ·φ, q = Q/(3.6·v)",
            "t_1 = h/tan(δ − β_d), F_1 = q·t·g·sin δ/1000",
        ),
        assumptions=(
            "The material lies in front of the flight as a wedge, highest at the flight, and nothing passes the flight.",
            "Friction between the flights carries no material by itself.",
        ),
        limitations=(
            "Conveyors for fine material that move a whole bed carry more than this: see mechanical/Z-6301 for the level.",
            "Shaking of the chain lowers the angle at which the surface stands. Take a value well below the angle of repose at rest.",
        ),
        sources=(FLIGHT_WEDGE,),
        related=(
            "mechanical/Z-6301",
            "mechanical/Z-6304",
            "mechanical/Z-2108",
        ),
        formula=_formula,
    )
)
