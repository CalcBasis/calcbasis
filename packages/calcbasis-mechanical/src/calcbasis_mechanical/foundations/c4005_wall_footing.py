"""mechanical/C-4005 — reinforced strip footing below a wall (GB 50007, 8.2.10 and 8.2.14)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import (
    EFFECTIVE_DEPTH,
    NET,
    SCOPE,
    TENSILE,
    YIELD,
    gb50007,
    gb55003,
    not_negative,
    positive,
    shear_depth_factor,
    zero,
)

CALC_ID = "mechanical/C-4005"


def _formula(v, ctx):
    b, wall, weight = v["width"], v["wall_width"], v["weight_pressure"]
    top = v["maximum_pressure"]
    low = top if v["minimum_pressure"] is None else v["minimum_pressure"]
    h0, h = v["effective_depth"], v["height"]
    if wall >= b or low > top or h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: check wall_width < width, minimum_pressure ≤ maximum_pressure and effective_depth < height.",
            hint="One of these three does not hold.",
        )
    b1 = (b - wall) / 2.0
    a1 = b1
    if v["wall"] == "brick":
        if v["brick_length"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a brick wall needs brick_length.",
                hint="The section lies a quarter of the brick length inside the wall face.",
            )
        a1 += v["brick_length"] / 4000.0
    slope = (top - low) / b
    p_face, p_section = top - slope * b1, top - slope * a1
    shear = b1 * ((top + p_face) / 2.0 - weight)
    moment = a1**2 * (2.0 * top + p_section - 3.0 * weight) / 6.0
    if moment <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pressure is not larger than the weight of the footing and the soil.",
            hint="Give the pressures with the weight, or set weight_pressure to 0 for net pressures.",
        )
    beta = shear_depth_factor(h0)
    capacity = 0.7 * beta * v["tensile_strength"] * h0
    use = 100.0 * shear / capacity
    by_moment = moment * 1e6 / (0.9 * v["steel_strength"] * h0)
    least = 0.0015 * 1000.0 * h
    main = max(by_moment, least)
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("shear_exceeded", f"The shear force uses {use:.4g} % of the capacity: make the footing thicker.")
    if by_moment < least:
        ctx.warn("minimum_steel_governs", "The smallest reinforcement of 0.15 % decides, not the moment.")
    return {
        "shear_utilization": use,
        "shear_force": shear,
        "shear_capacity": capacity,
        "moment": moment,
        "required_steel": main,
        "steel_by_moment": by_moment,
        "minimum_steel": least,
        "distribution_steel": 0.15 * main,
        "overhang": b1,
        "moment_arm": a1,
        "depth_factor": beta,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reinforced strip footing below a wall: shear, moment and steel (GB 50007)",
        version="1.0.0",
        summary=(
            "Shear check, bending moment, main steel and distribution steel for one metre of a reinforced strip footing below "
            "a concrete or brick wall, to GB 50007-2011, 8.2.10 and 8.2.14."
        ),
        keywords=(
            "strip footing reinforcement",
            "wall footing design",
            "wall footing shear",
            "distribution steel",
            "墙下条形基础",
            "条形基础配筋",
            "底板受剪",
            "分布钢筋",
            "GB 50007",
        ),
        inputs=(
            positive("width", "Width of the footing.", "m", "b"),
            positive("wall_width", "Thickness of the wall at the footing.", "m", "b_w"),
            Param(
                "wall",
                "Material of the wall. For brick with a foot of at most a quarter brick the section moves into the wall.",
                kind="choice",
                choices=("concrete", "brick"),
                default="concrete",
                default_reason="section at the face of the wall",
            ),
            positive("brick_length", "Length of a brick, for a brick wall.", "mm", "l_b", False),
            positive("maximum_pressure", "Largest soil pressure, design value.", "kPa", "p_max"),
            not_negative(
                "minimum_pressure",
                "Smallest soil pressure, design value. Without it the load is centred.",
                "kPa",
                "p_min",
                False,
            ),
            zero(
                "weight_pressure",
                "Design weight of the footing and the soil on it, per area.",
                "kPa",
                "g",
                "the pressures are taken as net pressures",
            ),
            positive("height", "Height of the footing at the wall.", "mm", "h"),
            EFFECTIVE_DEPTH,
            TENSILE,
            YIELD,
        ),
        outputs=(
            Output("shear_utilization", "Shear force over shear capacity.", "percent", "η"),
            Output("shear_force", "Shear force at the wall face per metre.", "kN/m", "V_s"),
            Output("shear_capacity", "Shear capacity per metre.", "kN/m", "V_c"),
            Output("moment", "Bending moment per metre.", "kN*m/m", "M"),
            Output("required_steel", "Main steel across the wall per metre.", "mm**2/m", "A_s"),
            Output("steel_by_moment", "Steel for the moment.", "mm**2/m", "A_s1"),
            Output("minimum_steel", "Smallest steel, 0.15 % of the section.", "mm**2/m", "A_smin"),
            Output("distribution_steel", "Distribution steel along the wall per metre.", "mm**2/m", "A_sd"),
            Output("overhang", "Overhang from the wall face.", "m", "b_1"),
            Output("moment_arm", "Overhang up to the section for the moment.", "m", "a_1", intermediate=True),
            Output("depth_factor", "Factor for the height of the section.", "1", "β_hs", intermediate=True),
        ),
        formulas=(
            "b_1 = (b − b_w)/2, a_1 = b_1, for a brick wall a_1 = b_1 + l_b/4",
            "V_s = b_1·(p_m − g), p_m = mean pressure on the overhang",
            "V_c = 0.7·β_hs·f_t·h_0, β_hs = (800/h_0)^(1/4), h_0 between 800 and 2000 mm",
            "M = a_1²·(2·p_max + p − 3·g)/6, p = p_max − (p_max − p_min)·a_1/b",
            "A_s1 = M/(0.9·f_y·h_0), A_smin = 0.0015·h, A_s = max(A_s1, A_smin), A_sd = 0.15·A_s",
        ),
        assumptions=(
            "The shear force uses the mean pressure on the overhang. The code speaks of the mean pressure of the base; for an "
            "eccentric load the value here is larger, on the safe side.",
            "The smallest steel refers to the full height h of the section.",
            NET,
        ),
        limitations=(
            SCOPE,
            "The wall stands in the middle of the footing.",
            "Bar spacing, cover and bar length are checked in mechanical/C-4106.",
        ),
        sources=(
            gb50007("8.2.10 with 8.2.9, expressions (8.2.9-1) and (8.2.9-2)", "Shear at the face of the wall."),
            gb50007("8.2.14, expression (8.2.14)", "Moment and the place of the section."),
            gb50007("8.2.12 and 8.2.1", "Steel for the moment, smallest steel and distribution steel."),
            gb55003("6.2.1 and 6.2.4", "Shear check below walls and the smallest steel are mandatory."),
        ),
        related=("mechanical/C-2008", "mechanical/C-4106", "mechanical/C-4104", "mechanical/C-4001"),
        formula=_formula,
    )
)
