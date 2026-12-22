"""mechanical/M-3101 — basic rating life L10 of a rolling bearing (ISO 281)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._bearing import BEARING_TYPE, EQUIVALENT_LOAD, EXPONENT, heavy_load_warning, iso_281, life_hours, positive

CALC_ID = "mechanical/M-3101"


def _formula(v, ctx):
    rating, load = v["dynamic_load_rating"], v["equivalent_load"]
    life = (rating / load) ** EXPONENT[v["bearing_type"]]
    out = {"basic_life": life, "load_ratio": rating / load}
    if v["speed"] is not None:
        out["basic_life_hours"] = life_hours(life, v["speed"])
    if v["wheel_diameter"] is not None:
        out["basic_life_distance"] = life * math.pi * v["wheel_diameter"] * 1e3
    heavy_load_warning(ctx, load, rating)
    static = v["static_load_rating"]
    if static is not None and load > static and load <= 0.5 * rating:
        ctx.warn(
            "above_static_rating",
            f"The load ({load:g} kN) is above the static load rating ({static:g} kN); the life formula may not "
            "hold. Ask the bearing maker.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rolling bearing basic rating life L10",
        version="1.0.0",
        summary=(
            "Basic rating life L10 of a ball or roller bearing from its dynamic load rating and the equivalent "
            "load, L10 = (C/P)^p, in million revolutions, in operating hours at a constant speed and, for a "
            "wheel bearing, in distance travelled. L10 is the life that 90 % of the bearings reach."
        ),
        keywords=(
            "ISO 281",
            "GB/T 6391",
            "bearing life",
            "L10 life",
            "L10h",
            "rating life",
            "dynamic load rating",
            "rolling bearing",
            "ball bearing life",
            "roller bearing life",
            "轴承寿命",
            "滚动轴承",
            "基本额定寿命",
            "额定动载荷",
            "轴承小时寿命",
        ),
        inputs=(
            BEARING_TYPE,
            positive("dynamic_load_rating", "Basic dynamic load rating C from the bearing catalogue.", "kN", "C", True),
            EQUIVALENT_LOAD,
            positive("speed", "Speed of rotation, needed for the life in hours (optional).", "rpm", "n"),
            positive(
                "wheel_diameter",
                "Rolling diameter of the wheel on the bearing, for the life as a distance (optional).",
                "m",
                "D_w",
            ),
            positive(
                "static_load_rating",
                "Basic static load rating C_0 (optional; only used to flag loads above it).",
                "kN",
                "C_0",
            ),
        ),
        outputs=(
            Output("basic_life_hours", "Basic rating life in hours, when the speed is given.", "h", "L_10h"),
            Output("basic_life", "Basic rating life in million revolutions (1 = 10⁶ revolutions).", "1", "L_10"),
            Output("basic_life_distance", "Basic rating life as distance travelled by the wheel.", "km", "L_10s"),
            Output("load_ratio", "Load rating over equivalent load.", "1", "C/P"),
        ),
        formulas=(
            "L_10 = (C/P)^p, p = 3 (ball), 10/3 (roller)",
            "L_10h = 10⁶·L_10/(60·n)",
            "L_10s = 10⁶·L_10·π·D_w",
        ),
        assumptions=(
            "Constant load and speed; for a load spectrum use mechanical/M-3106 first.",
            "Good lubrication, no contamination, no misalignment, normal temperature.",
        ),
        limitations=(
            "10 % of the bearings are expected to fail before L10; this is not a life for one given bearing.",
            "Lubrication and contamination can change the real life by a factor of ten either way; ISO 281 "
            "covers them with the modified life.",
            "Very light loads let the rolling elements skid; bearing makers give a minimum load.",
        ),
        sources=(
            iso_281(
                "5.3, 6.3, 7.3 and 8.3",
                "L_10 = (C/P)³ for ball bearings and (C/P)^(10/3) for roller bearings, in million revolutions; the "
                "user should consult the maker when P exceeds 0.5·C (or C_0r for radial ball bearings).",
            ),
        ),
        related=("mechanical/M-3106", "mechanical/M-3107"),
        formula=_formula,
    )
)
