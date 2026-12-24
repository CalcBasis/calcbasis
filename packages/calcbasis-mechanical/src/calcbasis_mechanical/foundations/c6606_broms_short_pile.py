"""mechanical/C-6606 — Short pile under a lateral load, Broms method (FHWA GEC 9)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import ufc_mechanics
from ._gb import gec9, positive, zero
from ._lateral import rankine_passive

CALC_ID = "mechanical/C-6606"
SCOPE = "Follows FHWA GEC 9 (2018) for first designs and simple structures. The p-y method decides for all others."


def _root(f, high):
    """Zero of a rising function between 0 and high."""
    low = 0.0
    while f(high) < 0.0:
        low, high = high, 2.0 * high
    for _ in range(200):
        mid = 0.5 * (low + high)
        if f(mid) < 0.0:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)


def _formula(v, ctx):
    b, length, height = v["pile_width"], v["pile_length"], v["load_height"]
    clay = v["soil"] == "clay"
    if clay != (v.get("undrained_strength") is not None) or clay == (
        v.get("friction_angle") is not None and v.get("unit_weight") is not None
    ):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: clay needs undrained_strength, sand needs friction_angle and unit_weight.",
            hint="Leave out the values of the other soil.",
        )
    factor = v["strength_factor"]
    if clay:
        gap = 1.5 * b
        per_metre = 9.0 * v["undrained_strength"] * factor * b
        rest = length - gap
        if rest <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the pile ends in the top 1.5 widths, where the clay does not count.",
                hint=f"Make it longer than {gap:.4g} m.",
            )

        def zero_shear(p):
            return p / per_metre

        def largest(p):
            return p * (height + gap + 0.5 * zero_shear(p))

        def least(p):
            return gap + zero_shear(p) + math.sqrt(4.0 * largest(p) / per_metre)

        arm = 2.0 * (height + gap) + rest
        by_soil = per_metre * (math.sqrt(arm**2 + rest**2) - arm)
    else:
        gap = 0.0
        angle = math.degrees(math.atan(factor * math.tan(math.radians(v["friction_angle"]))))
        growth = b * v["unit_weight"] * rankine_passive(angle)

        def zero_shear(p):
            return math.sqrt(p / (1.5 * growth))

        def largest(p):
            return p * (height + 2.0 * zero_shear(p) / 3.0)

        def least(p):
            return _root(lambda z: 0.5 * growth * z**3 - p * (z + height), length)

        by_soil = 0.5 * growth * length**3 / (height + length)
    ultimate = by_soil
    result = {}
    if v.get("moment_resistance") is not None:
        result["load_by_pile"] = by_pile = _root(lambda p: largest(p) - v["moment_resistance"], by_soil)
        if by_pile < by_soil:
            ultimate = by_pile
            ctx.warn(
                "pile_yields",
                "The pile breaks in bending before the soil gives way. GEC 9 does not recommend the method of Broms for such long piles; use the p-y method.",
            )
    usable = ultimate / v["safety_factor"]
    result = {
        "ultimate_load": ultimate,
        "usable_load": usable,
        "load_by_soil": by_soil,
        **result,
        "moment_at_failure": largest(by_soil),
        "zero_shear_depth": gap + zero_shear(by_soil),
    }
    if v.get("load") is not None:
        raised = v["load"] * v["safety_factor"]
        result |= {
            "utilization": 100.0 * v["load"] / usable,
            "least_length": least(raised),
            "largest_moment": largest(raised),
        }
        if result["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {result['utilization']:.4g} % of the usable load.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Short pile under a lateral load, Broms method (FHWA GEC 9)",
        version="1.0.0",
        summary="Ultimate lateral load of a pile with a free head in clay or sand, its least length and its largest moment, by the method of Broms in FHWA GEC 9, 6.5.",
        keywords=(
            "标志牌立柱的桩埋多深",
            "桩要埋多深",
            "Broms",
            "lateral load",
            "short pile",
            "ultimate lateral load",
            "sign post foundation",
            "noise wall",
            "drilled shaft",
            "free head",
            "passive pressure",
            "布罗姆斯法",
            "短桩",
            "水平极限承载力",
            "标志牌基础",
            "声屏障基础",
            "侧向承载力",
            "最小入土深度",
            "GEC 9",
        ),
        inputs=(
            Param("soil", "Soil along the whole pile.", kind="choice", choices=("clay", "sand")),
            positive("pile_width", "Diameter or width of the pile.", "m", "B_b"),
            positive("pile_length", "Length of the pile in the ground.", "m", "L"),
            zero(
                "load_height",
                "Height of the load above the ground. For a moment and a load at the ground: moment over load.",
                "m",
                "e",
                "the load acts at the ground",
            ),
            positive("undrained_strength", "Undrained shear strength of the clay.", "kPa", "s_u", False),
            positive("friction_angle", "Angle of friction of the sand.", "deg", "φ", False, hard_max=50.0),
            positive(
                "unit_weight",
                "Effective unit weight of the sand, the buoyant one below the water table.",
                "kN/m**3",
                "γ",
                False,
                hard_max=30.0,
            ),
            positive(
                "strength_factor",
                "Factor on the strength of the soil (on tan φ for sand).",
                "1",
                "k",
                default=1.0,
                hard_max=1.0,
                default_reason="GEC 9 uses the full strength; Broms advises 0.75 (UFC 3-220-20, 6-6.4.1)",
            ),
            positive(
                "safety_factor",
                "Safety factor on the load.",
                "1",
                "F_S",
                default=2.0,
                soft_min=1.5,
                range_reason="usual values are 1.5 to 3",
                default_reason="UFC 3-220-20, 6-6.4.1: 2.0 for live loads, 1.5 for dead loads",
            ),
            positive(
                "moment_resistance",
                "Ultimate moment that the pile can take, to check that the soil gives way first.",
                "kN*m",
                "M_y",
                False,
            ),
            positive("load", "Lateral load without factors, for a check.", "kN", "P", False),
        ),
        outputs=(
            Output("ultimate_load", "Ultimate lateral load.", "kN", "P_u"),
            Output("usable_load", "Ultimate load over the safety factor.", "kN", "P_a"),
            Output("utilization", "Load over the usable load.", "percent", "η"),
            Output("least_length", "Least length for the load times the safety factor.", "m", "L_min"),
            Output("largest_moment", "Largest moment for the load times the safety factor.", "kN*m", "M_max"),
            Output("load_by_soil", "Load at which the soil gives way.", "kN", "P_1"),
            Output("load_by_pile", "Load at which the pile breaks in bending.", "kN", "P_2"),
            Output("moment_at_failure", "Moment in the pile when the soil gives way.", "kN*m", "M_1"),
            Output("zero_shear_depth", "Depth of that moment below the ground.", "m", "z_0"),
        ),
        formulas=(
            "P_a = P_u/F_S, P_u = min(P_1, P_2)",
            "clay: P_1 = 9·k·s_u·B_b·f, g² = 2·f² + 4·f·(e + 1.5·B_b)",
            "clay: g = L − 1.5·B_b − f, z_0 = 1.5·B_b + f",
            "clay: M_1 = P_1·(e + 1.5·B_b + f/2) = 2.25·k·s_u·B_b·g²",
            "sand: P_1 = γ·B_b·K_p·L³/(2·(e + L))",
            "sand: K_p = tan²(45° + φ_1/2), tan(φ_1) = k·tan(φ)",
            "sand: z_0 = f = √(P_1/(1.5·γ·B_b·K_p)), M_1 = P_1·(e + 2·f/3)",
            "P_2: load that gives the moment M_y in the same formulas",
            "L_min and M_max: same formulas with the load F_S·P",
            "η = P/P_a",
        ),
        assumptions=(
            "The clay pushes with 9·s_u on the width of the pile. The top 1.5 widths do not count.",
            "The sand pushes with three times the Rankine passive pressure. A single force at the toe stands for the pressure behind the pile.",
            "The formulas of the manual give the least length for a load. Here they are also solved for the load at a given length.",
        ),
        limitations=(
            SCOPE,
            "One soil along the whole pile, level ground and a free head.",
            "For short stiff piles, such as the shafts of sign posts and noise walls. The method says nothing about the movement.",
            "The method is not calibrated for load and resistance factor design.",
            "Leave out the soil near the ground that frost, scour or digging can take away.",
        ),
        sources=(
            gec9("6.5.1 to 6.5.3, equations 6-8 to 6-17", "Method of Broms for clay and sand."),
            ufc_mechanics("6-6.4.1, equations 6-55 to 6-65", "The same method with the safety factors of Broms."),
        ),
        related=(
            "mechanical/C-6601",
            "mechanical/C-6607",
            "mechanical/C-6301",
            "mechanical/C-6302",
        ),
        formula=_formula,
    )
)
