"""mechanical/C-2205 — Bearing capacity of a footing on two layers."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import SAFETY, capacity_factors, is6403, ufc_mechanics
from ._gb import not_negative, positive

CALC_ID = "mechanical/C-2205"
SCOPE = "Methods of soil mechanics that are not tied to one code. Regional codes may set other limits."


def _circles(depth, ratio):
    """Smallest N_c of slip circles through the edge of a strip of width 2, lower layer at `depth`."""

    def factor(x, z):
        r = math.hypot(x, z)
        whole = 2.0 * math.acos(z / r)
        low = 2.0 * math.acos((z + depth) / r) if z + depth < r else 0.0
        return r * r * (whole + (ratio - 1.0) * low) / (2.0 * (x - 1.0))

    best = (math.inf, 0.0, 0.0)
    for i in range(1, 121):
        for j in range(121):
            x, z = 1.0 + 0.05 * i, 0.05 * j
            best = min(best, (factor(x, z), x, z))
    step = 0.05
    while step > 1e-7:
        _, x, z = best
        near = [
            (factor(a, b), a, b)
            for a in (x - step, x, x + step)
            for b in (z - step, z, z + step)
            if a > 1.0 + 1e-6 and b >= 0.0
        ]
        found = min(near)
        if found[0] < best[0] * (1.0 - 1e-13):
            best = found
        else:
            step /= 2.0
    return best[0]


def _formula(v, ctx):
    b, length, depth, height, gamma = v["width"], v["length"], v["depth"], v["layer_thickness"], v["unit_weight"]
    if length is not None and length < b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the length is smaller than the width.",
            hint="width is the short side of the footing. Leave length out for a long strip.",
        )
    ratio = 0.0 if length is None else b / length
    lower, surcharge = v["lower_strength"], gamma * depth
    if v["method"] == "sand_over_clay":
        angle, punch = v["friction_angle"], v["punching_coefficient"]
        if angle is None or punch is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: sand over clay needs friction_angle and punching_coefficient.",
                hint="Read K_s from Figure 5-22 of UFC 3-220-20: about 4 at 34° with δ/φ' = 0.7.",
            )
        if ratio > 0.1 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the formula for sand over clay is for a long strip.",
                hint="Leave length out. The result for a strip is on the safe side for a shorter footing.",
            )
        tangent = math.tan(math.radians(angle))
        _, nq = capacity_factors(angle)
        ng = (nq - 1.0) * math.tan(math.radians(1.4 * angle))
        through = 5.14 * lower + gamma * height**2 * (1.0 + 2.0 * depth / height) * punch * tangent / b + surcharge
        within = surcharge * nq + 0.5 * gamma * b * ng
        ultimate = min(through, within)
        result = {
            "through_capacity": through,
            "upper_capacity": within,
            "governs_lower": 1.0 if through < within else 0.0,
        }
        nc = None
    else:
        upper = v["upper_strength"]
        if upper is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: clay over clay needs upper_strength.",
                hint="Use the undrained strength of the layer below the base.",
            )
        share, place = lower / upper, height / b
        if v["method"] == "slip_circles":
            if ratio > 0.0:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: IS 6403 gives the slip circles for a strip only.",
                    hint="Leave length out, or use method brown_meyerhof.",
                )
            if share > 2.0 * (1.0 + 1e-9):
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the chart of IS 6403 ends where the lower clay is twice as strong as the upper one.",
                    hint="Enter twice the upper strength for the lower layer; this is on the safe side.",
                )
            nc = _circles(2.0 * place, share)
        else:
            strip = min(1.5 * place + 5.14 * share, 5.14)
            circle = min(3.0 * place + 6.05 * share, 6.05)
            if 0.7 < share < 1.0:
                strip, circle = 0.9 * strip, 0.9 * circle
                if place > 3.0:
                    strip, circle = 5.14, 6.05
            nc = circle * ratio + strip * (1.0 - ratio)
            if share > 1.0 and place < 0.7:
                ctx.warn("gain_left_out", "The stiffer clay below raises the capacity a little. This gain is left out.")
        ultimate = nc * upper + surcharge
        result = {"strength_ratio": share}
    net = ultimate - surcharge
    result = {
        "ultimate_capacity": ultimate,
        "net_ultimate_capacity": net,
        "allowable_net": net / v["safety_factor"],
        "allowable_capacity": ultimate / v["safety_factor"],
        **result,
    }
    if nc is not None:
        result["n_c"] = nc
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bearing capacity of a footing on two layers",
        version="1.0.0",
        summary="Ultimate bearing capacity of a footing on clay over clay, or on sand over softer clay, from UFC 3-220-20 (Brown and Meyerhof, Meyerhof) or IS 6403 (slip circles).",
        keywords=(
            "footing punches through stiff clay into soft clay",
            "硬土层下面是软土",
            "基础冲破硬土层",
            "硬土层下面软土基础冲破",
            "layered soil",
            "two-layer clay",
            "stiff clay over soft clay",
            "soft clay over stiff clay",
            "sand over clay",
            "punching through",
            "Brown and Meyerhof",
            "Button",
            "双层地基",
            "软弱下卧层",
            "硬层下卧软层",
            "软层下卧硬层",
            "砂土下卧软黏土",
            "地基极限承载力",
            "IS 6403",
        ),
        inputs=(
            Param(
                "method",
                "brown_meyerhof and slip_circles are for clay over clay, sand_over_clay for sand on softer clay.",
                kind="choice",
                choices=("brown_meyerhof", "slip_circles", "sand_over_clay"),
                default="brown_meyerhof",
                default_reason="clay over clay by UFC 3-220-20",
            ),
            positive("width", "Width of the footing, the short side.", "m", "B"),
            positive("length", "Length of the footing. Without it, a long strip.", "m", "L", False),
            not_negative("depth", "Depth of the base below the ground.", "m", "D"),
            positive("layer_thickness", "Thickness of the upper layer below the base.", "m", "H_1"),
            positive(
                "unit_weight",
                "Total unit weight of the soil beside the footing and of the upper layer.",
                "kN/m**3",
                "γ",
                hard_max=30.0,
            ),
            positive("upper_strength", "Undrained shear strength of the upper clay.", "kPa", "s_u1", False),
            positive("lower_strength", "Undrained shear strength of the lower clay.", "kPa", "s_u2"),
            Param(
                "friction_angle",
                "Effective friction angle of the upper sand.",
                unit="deg",
                symbol="φ",
                hard_min=20.0,
                hard_max=50.0,
                required=False,
            ),
            positive(
                "punching_coefficient",
                "Punching shear coefficient of the sand, from Figure 5-22 of UFC 3-220-20.",
                "1",
                "K_s",
                False,
            ),
            SAFETY,
        ),
        outputs=(
            Output("ultimate_capacity", "Ultimate bearing capacity.", "kPa", "q_ult"),
            Output(
                "net_ultimate_capacity", "Ultimate capacity above the soil pressure beside the base.", "kPa", "q_net"
            ),
            Output("allowable_net", "Allowable net pressure.", "kPa", "q_an"),
            Output("allowable_capacity", "Ultimate capacity over the safety factor.", "kPa", "q_a"),
            Output("n_c", "Bearing capacity factor of the two clays.", "1", "N_cm"),
            Output("strength_ratio", "Lower strength over upper strength.", "1", "r_s"),
            Output("through_capacity", "Capacity when the footing punches through the sand.", "kPa", "q_1"),
            Output("upper_capacity", "Capacity when the sand fails by itself.", "kPa", "q_2"),
            Output("governs_lower", "1 when the clay below governs, 0 when the sand does.", "1", "G_1"),
        ),
        formulas=(
            "clay: q_ult = N_cm·s_u1 + γ·D, r_s = s_u2/s_u1",
            "strip: N_cs = 1.5·H_1/B + 5.14·r_s ≤ 5.14",
            "circle: N_cc = 3·H_1/B + 6.05·r_s ≤ 6.05",
            "N_cm = N_cc·B/L + N_cs·(1 − B/L); ×0.9 for 0.7 < r_s < 1",
            "slip circles: N_cm = min R²·(θ_1 + r_s·θ_2)/(B·(x − B/2))",
            "sand: q_1 = 5.14·s_u2 + γ·H_1²·(1 + 2·D/H_1)·K_s·tan φ/B + γ·D",
            "q_2 = γ·D·N_q + 0.5·γ·B·N_γ, q_ult = min(q_1, q_2)",
        ),
        assumptions=(
            "Clay fails under quick loading, with its undrained strength and no friction.",
            "The water table lies below the slip surface when sand carries the load.",
            "The slip circles run through the edge of the footing; x is the distance of their centre from this edge.",
            "N_γ = (N_q − 1)·tan(1.4·φ) after Meyerhof.",
        ),
        limitations=(
            SCOPE,
            "Vertical load in the centre. The factors must not be combined with factors for an inclined load.",
            "The horizontal axis of Figure 3 of IS 6403 is printed as c1/c2. The curves fit only c2/c1, which is used here.",
            "A stiff clay below a thin sand layer (squeezing) is not covered.",
        ),
        sources=(
            ufc_mechanics(
                "5-3.6.2 and 5-3.6.4, Figures 5-18, 5-19, 5-22 and 5-23",
                "Factors for two clays, sand over clay, and worked examples.",
            ),
            is6403(
                "5.3.2, Figure 3",
                "Bearing capacity factors for two clays, computed here from the slip circles behind the chart.",
            ),
        ),
        related=(
            "mechanical/C-2201",
            "mechanical/C-2202",
            "mechanical/C-2102",
            "mechanical/C-2203",
        ),
        formula=_formula,
    )
)
