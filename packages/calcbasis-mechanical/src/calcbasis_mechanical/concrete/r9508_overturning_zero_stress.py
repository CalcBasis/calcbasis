"""mechanical/R-9508 — Overturning of a tall building: zone without pressure under its base (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    jgj3,
    statics,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-9508"


def _formula(v, ctx):
    width, along, weight = v["base_width"], v["base_length"], v["weight"]
    moment = v["moment"] + v["base_shear"] * v["base_depth"]
    off = moment / weight + v["weight_offset"]
    if off >= width / 2.0 * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the building tips over: the weight acts {off:.4g} m from the middle, outside the base.",
            hint="Make the base wider, or hold it down with piles or anchors.",
        )
    slender = v["building_height"] / v["building_width"]
    even = weight / (width * along)
    if off <= width / 6.0 * (1.0 + 1e-9):
        touch, most, small = width, even * (1.0 + 6.0 * off / width), max(even * (1.0 - 6.0 * off / width), 0.0)
    else:
        touch = 3.0 * (width / 2.0 - off)
        most, small = 2.0 * weight / (along * touch), 0.0
    open_part = 100.0 * (1.0 - touch / width)
    limit = 0.0 if slender > 4.0 * (1.0 + 1e-9) else 15.0
    farthest = width / 6.0 if limit == 0.0 else width * (0.5 - 0.85 / 3.0)
    if open_part > limit + 1e-7:
        ctx.warn("zero_stress", "Too much of the base has no pressure. Make the base wider or heavier.")
    result = {
        "zero_stress_share": open_part,
        "zero_stress_limit": limit,
        "utilization": 100.0 * off / farthest,
        "eccentricity": off,
        "eccentricity_limit": farthest,
        "largest_pressure": most,
        "smallest_pressure": small,
        "contact_width": touch,
        "height_ratio": slender,
        "base_moment": moment,
    }
    if moment > 0.0:
        result["tipping_safety"] = weight * (width / 2.0 - v["weight_offset"]) / moment
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Overturning of a tall building: zone without pressure under its base (JGJ 3)",
        version="1.0.0",
        summary="Pressure under the base of a tall building from its weight and the side loads, the part of the base without pressure and its limit, and the safety against tipping over, to JGJ 3, 12.1.7.",
        keywords=(
            "overturning",
            "zero stress zone",
            "base pressure",
            "tall building",
            "height to width ratio",
            "JGJ 3",
            "整体倾覆",
            "零应力区",
            "高宽比",
            "基底",
        ),
        inputs=(
            positive(
                "weight",
                "Weight on the base with foundation and soil on it: dead and live load, or the weight that counts in an earthquake.",
                "kN",
                "N",
            ),
            not_negative(
                "moment",
                "Moment of the side loads at the top of the foundation, characteristic wind or frequent earthquake.",
                "kN*m",
                "M",
            ),
            positive("base_width", "Width of the base in the direction of the side loads.", "m", "B"),
            positive("base_length", "Length of the base across it.", "m", "L"),
            positive("building_height", "Height of the building.", "m", "H"),
            positive("building_width", "Width of the building in the direction of the side loads.", "m", "B_b"),
            zero(
                "base_shear", "Shear force at the top of the foundation.", "kN", "V", "its moment is already in moment"
            ),
            zero("base_depth", "Depth from there to the underside of the base.", "m", "d", "no extra arm"),
            zero(
                "weight_offset",
                "Distance of the weight from the middle of the base, to the side to which the side loads push.",
                "m",
                "e_0",
                "weight in the middle",
            ),
        ),
        outputs=(
            Output("zero_stress_share", "Part of the base without pressure.", "percent", "ζ"),
            Output("zero_stress_limit", "Its limit.", "percent", "ζ_l"),
            Output("utilization", "Eccentricity against the largest one allowed.", "percent", "η"),
            Output("eccentricity", "Distance of the force from the middle of the base.", "m", "e"),
            Output("eccentricity_limit", "Largest distance allowed.", "m", "e_l"),
            Output("largest_pressure", "Largest pressure at the edge.", "kPa", "p_max"),
            Output("smallest_pressure", "Smallest pressure at the other edge.", "kPa", "p_min"),
            Output("contact_width", "Width of the base with pressure.", "m", "B_c"),
            Output("height_ratio", "Height over width of the building.", "1", "λ"),
            Output(
                "tipping_safety",
                "Moment that holds the building over the moment that tips it, about the edge of the base.",
                "1",
                "S",
            ),
            Output("base_moment", "Moment of the side loads at the underside of the base.", "kN*m", "M_o"),
        ),
        formulas=(
            "M_o = M + V·d, e = M_o/N + e_0",
            "e ≤ B/6: p = N/(B·L)·(1 ± 6·e/B), B_c = B",
            "e > B/6: B_c = 3·(B/2 − e), p_max = 2·N/(L·B_c)",
            "ζ = 1 − B_c/B ≤ ζ_l",
            "λ = H/B_b > 4: ζ_l = 0, e_l = B/6; otherwise ζ_l = 15 %, e_l = 0.217·B",
            "S = N·(B/2 − e_0)/M_o",
        ),
        assumptions=("The base is a stiff rectangle, and the pressure below it changes along a straight line.",),
        limitations=(
            SCOPE_WALL,
            "A podium with a heavy weight on one side may be checked apart from the tower.",
            "The strength of the soil is a separate check.",
            "A base on piles needs a check of the piles in tension instead.",
            "Buoyancy must be taken off the weight if ground water stands above the base.",
        ),
        sources=(
            jgj3("12.1.7", "Limit of the zone without pressure."),
            statics,
        ),
        related=(
            "mechanical/R-9502",
            "mechanical/R-5306",
        ),
        formula=_formula,
    )
)
