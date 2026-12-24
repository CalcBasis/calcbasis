"""mechanical/K-6109 — leg and wheel loads of a quay crane."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6109"


def _formula(v, ctx):
    parts = v["parts"]
    weight = sum(p["mass"] for p in parts) * GRAVITY
    across = sum(p["mass"] * p["distance"] for p in parts) * GRAVITY
    along = sum(p["mass"] * p["side"] for p in parts) * GRAVITY
    gauge, base = v["gauge"], v["wheel_base"]
    if gauge <= 0.0 or base <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: gauge and base must be above zero.", hint="Check both lengths.")
    pitch = across + v["cross_wind"] * v["cross_wind_height"]
    roll = along + v["side_wind"] * v["side_wind_height"]
    water, land = 0.25 * weight + pitch / (2.0 * gauge), 0.25 * weight - pitch / (2.0 * gauge)
    lean = roll / (2.0 * base)
    legs = (water + lean, water - lean, land + lean, land - lean)
    if min(legs) < 0.0:
        ctx.warn("leg_uplift", "A leg lifts. It needs a tie-down, or the other legs take other loads than shown here.")
    count = v["wheels"]
    return {
        "weight": weight,
        "center_distance": across / weight,
        "first_leg": legs[0],
        "second_leg": legs[1],
        "third_leg": legs[2],
        "fourth_leg": legs[3],
        "largest_leg": max(legs),
        "smallest_leg": min(legs),
        "largest_wheel": max(legs) / count,
        "uplift": max(0.0, -min(legs)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Quay crane: leg and wheel loads",
        version="1.0.0",
        summary="Loads of the four legs and of the wheels of a ship-to-shore container crane from its parts, trolley, load and wind in both directions, with uplift of a leg.",
        keywords=(
            "ship to shore crane wheel load",
            "container crane leg load corner",
            "STS crane uplift tie down",
            "岸桥 腿压 轮压",
            "岸边集装箱起重机 支腿反力",
            "岸桥 暴风 上拔力",
        ),
        inputs=(
            Param(
                "parts",
                "Parts of the crane, with trolley and load at the place you check.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    positive("mass", "Mass with its factor.", "t", "m_i"),
                    Param(
                        "distance",
                        "Its center from the middle of the gauge, toward the water. Negative: toward the land.",
                        unit="m",
                        symbol="x_i",
                    ),
                    Param(
                        "side",
                        "Its center from the middle of the wheel base, along the rail.",
                        unit="m",
                        symbol="y_i",
                        default=0.0,
                        default_reason="in the middle",
                    ),
                ),
            ),
            positive("gauge", "Distance of the water side rail from the land side rail.", "m", "S"),
            positive("wheel_base", "Distance of the legs along the rail.", "m", "B"),
            Param("wheels", "Wheels below one leg.", symbol="n", hard_min=1.0, hard_max=20.0),
            Param(
                "cross_wind",
                "Wind force across the rails, toward the water. Negative: toward the land.",
                unit="kN",
                symbol="W_x",
                default=0.0,
                default_reason="no wind",
            ),
            optional_zero("cross_wind_height", "Its height above the rail.", "m", "h_x", "at the rail"),
            Param(
                "side_wind",
                "Wind force along the rails, toward legs 1 and 3.",
                unit="kN",
                symbol="W_y",
                default=0.0,
                default_reason="no wind",
            ),
            optional_zero("side_wind_height", "Its height above the rail.", "m", "h_y", "at the rail"),
        ),
        outputs=(
            Output("weight", "Weight of all parts.", "kN", "G"),
            Output("center_distance", "Common center from the middle of the gauge, toward the water.", "m", "x_S"),
            Output("first_leg", "Load of leg 1: water side, on the side of positive y.", "kN", "R_1"),
            Output("second_leg", "Load of leg 2: water side, other side.", "kN", "R_2"),
            Output("third_leg", "Load of leg 3: land side, on the side of positive y.", "kN", "R_3"),
            Output("fourth_leg", "Load of leg 4: land side, other side.", "kN", "R_4"),
            Output("largest_leg", "Largest leg load.", "kN", "R_max"),
            Output("smallest_leg", "Smallest leg load.", "kN", "R_min"),
            Output("largest_wheel", "Largest wheel load.", "kN", "P_max"),
            Output("uplift", "Uplift for the tie-down of a leg.", "kN", "U"),
        ),
        formulas=(
            "G = g·Σ m_i, x_S = Σ m_i·x_i/Σ m_i",
            "M_x = g·Σ m_i·x_i + W_x·h_x, M_y = g·Σ m_i·y_i + W_y·h_y",
            "R_1,2 = G/4 + M_x/(2·S) ± M_y/(2·B)",
            "R_3,4 = G/4 − M_x/(2·S) ± M_y/(2·B)",
            "P_max = R_max/n, U = max(0, −R_min)",
        ),
        assumptions=(
            "The rails are level, and all four legs are equally stiff, so the frame shares the loads evenly in both directions.",
            "Equalizer beams spread the load of a leg evenly over its wheels.",
        ),
        limitations=(
            "Wind at an angle can give a larger leg load. Enter both parts of it together.",
            "Put in the factors of your code for each load case: work, storm, stalled trolley or earthquake.",
            "Uneven rails and a stiff frame move load from one diagonal to the other.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-6102", "mechanical/K-3308", "mechanical/K-3307", "mechanical/K-7106"),
        formula=_formula,
    )
)
