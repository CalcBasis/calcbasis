"""mechanical/R-9507 — Wind comfort of a tall concrete building (JGJ 3)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    jgj3,
    statics,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-9507"
LIMITS = {"home": 0.15, "office_hotel": 0.25}


def _formula(v, ctx):
    limit = LIMITS[v["building_use"]]
    along, across = v["along_acceleration"], v["across_acceleration"]
    most = max(along, across or 0.0)
    damping = v["damping"]
    result = {
        "utilization": 100.0 * most / limit,
        "limit": limit,
        "along_utilization": 100.0 * along / limit,
        "share_of_gravity": 100.0 * most / 9.81,
        "check_required": 1.0 if v["height"] >= 150.0 else 0.0,
    }
    if across is not None:
        result["across_utilization"] = 100.0 * across / limit
    if v["period"] is not None:
        result["sway"] = 1000.0 * most * (v["period"] / (2.0 * math.pi)) ** 2
    if most > limit * (1.0 + 1e-9):
        ctx.warn(
            "too_lively", "People would feel the sway too much. Add stiffness, mass or a damper, or change the shape."
        )
    if not 0.01 * (1.0 - 1e-9) <= damping <= 0.02 * (1.0 + 1e-9):
        ctx.warn(
            "damping_range", "The code asks for a damping ratio from 0.01 to 0.02 when the acceleration is worked out."
        )
    if across is None and v["height"] >= 150.0:
        ctx.warn("across_wind_missing", "The clause covers both directions. Give the acceleration across the wind too.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Wind comfort of a tall concrete building (JGJ 3)",
        version="1.0.0",
        summary="Compares the largest acceleration at the top of a tall concrete building under the 10-year wind with the limits for homes and for offices and hotels, along and across the wind, to JGJ 3, 3.7.6.",
        keywords=(
            "wind comfort",
            "top acceleration",
            "tall building",
            "across wind",
            "damping ratio",
            "风振舒适度",
            "顶点最大加速度",
            "横风向",
            "顺风向",
            "高层建筑",
            "JGJ 3",
        ),
        inputs=(
            Param(
                "building_use",
                "home: flats and apartments. office_hotel: offices and hotels.",
                kind="choice",
                choices=("home", "office_hotel"),
            ),
            positive("height", "Height of the building.", "m", "H"),
            not_negative(
                "along_acceleration",
                "Largest acceleration at the top along the wind, for the 10-year wind.",
                "m/s**2",
                "a_x",
            ),
            not_negative(
                "across_acceleration", "Largest acceleration at the top across the wind.", "m/s**2", "a_y", False
            ),
            Param(
                "damping",
                "Damping ratio that was used for these values.",
                unit="1",
                symbol="ζ",
                default=0.02,
                default_reason="upper end of the range of the code",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive(
                "period",
                "Basic period of the building, for the sway that belongs to the acceleration.",
                "s",
                "T_1",
                False,
            ),
        ),
        outputs=(
            Output("utilization", "Larger acceleration against the limit.", "percent", "η"),
            Output("limit", "Limit of the acceleration.", "m/s**2", "a_lim"),
            Output("along_utilization", "Along the wind.", "percent", "η_x"),
            Output("across_utilization", "Across the wind.", "percent", "η_y"),
            Output("share_of_gravity", "Larger acceleration as a part of gravity.", "percent", "a_g"),
            Output("sway", "Sway to one side at the top that goes with it.", "mm", "u"),
            Output("check_required", "1 if the code asks for this check, from 150 m on.", "1", "k"),
        ),
        formulas=(
            "a_x, a_y ≤ a_lim = 0.15 m/s² for homes, 0.25 m/s² for offices and hotels",
            "a_g = max(a_x, a_y)/9.81",
            "u = max(a_x, a_y)·(T_1/2π)²",
        ),
        assumptions=(
            "The accelerations come from the load code or from a wind tunnel test, with the characteristic wind of a 10-year return period.",
            "For the sway the top moves as a sine wave with the basic period.",
        ),
        limitations=(
            SCOPE_WALL,
            "This calculation does not work out the acceleration itself.",
            "Homes have 0.20 m/s² and offices 0.28 m/s² in steel buildings (mechanical/G-8010).",
            "Across the wind, the shape of the plan matters much. Slender towers need a wind tunnel test.",
        ),
        sources=(
            jgj3("3.7.6 with Table 3.7.6", "Limits of the acceleration and range of the damping ratio."),
            statics,
        ),
        related=(
            "mechanical/R-9501",
            "mechanical/R-9502",
        ),
        formula=_formula,
    )
)
