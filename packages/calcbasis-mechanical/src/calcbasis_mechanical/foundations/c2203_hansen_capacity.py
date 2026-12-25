"""mechanical/C-2203 — Ultimate bearing capacity with inclined load, base or ground (Brinch Hansen)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import (
    SAFETY,
    UNIT_WEIGHT,
    WATER_DEPTH,
    capacity_factors,
    refuse_no_strength,
    soil_weights,
    ufc_mechanics,
)
from ._gb import SCOPE_FREE as SCOPE
from ._gb import not_negative, positive, zero

CALC_ID = "mechanical/C-2203"


def _formula(v, ctx):
    c, angle = v["cohesion"], v["friction_angle"]
    refuse_no_strength(c, angle, CALC_ID)
    b, length = v["width"], v["length"]
    if length is not None and length < b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: length must not be below width.",
            hint="width is the shorter side. With an eccentric load compare the effective sides.",
        )
    push, load, stick = v["horizontal_force"], v["vertical_load"], v["base_adhesion"]
    base, ground = math.radians(v["base_angle"]), math.radians(v["ground_angle"])
    if push > 0.0 and load is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a horizontal force also needs vertical_load.",
            hint="For a strip give both forces for one metre of length.",
        )
    if stick > c:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: base_adhesion must not be above cohesion.",
            hint="Concrete cast on the soil sticks at most as well as the soil itself.",
        )
    area = b * (length or 1.0)
    tangent = math.tan(math.radians(angle))
    if push > (load or 0.0) * tangent + area * stick:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the footing slides before the ground fails.",
            hint="The horizontal force must stay below V·tan φ + A·c_a. Make the base larger or reduce the force.",
        )
    ratio = v["depth"] / (v["depth_width"] or b)
    k = ratio if ratio < 1.0 else math.atan(ratio)
    surcharge, below = soil_weights(v["unit_weight"], v["depth"], b, v["water_depth"] if angle > 0.0 else None, CALC_ID)
    nc, nq = capacity_factors(angle)
    result = {"surcharge": surcharge, "n_c": nc, "n_q": nq}
    if angle == 0.0:
        shape = 0.2 * b / length if length is not None and push == 0.0 else 0.0
        incline = 0.5 - 0.5 * math.sqrt(1.0 - push / (area * stick)) if push > 0.0 else 0.0
        sum_c = 1.0 + shape + 0.4 * k - incline - (base + ground) / (math.pi / 2.0 + 1.0)
        ultimate = c * nc * sum_c + surcharge
        result.update(sum_factor=sum_c, mean_unit_weight=below)
        governs = 1.0
    else:
        if ground > math.radians(angle):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: ground steeper than the friction angle does not stand.",
                hint="Check the slope itself first.",
            )
        if ground > 0.0 and c > 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the method has no factor for sloping ground with both cohesion and friction.",
                hint="Leave out the cohesion, on the safe side, or run a slope stability analysis.",
            )
        ng = 1.5 * (nq - 1.0) * tangent
        slope = (1.0 - 0.5 * math.tan(ground)) ** 5
        extra = c / tangent
        lean = push / ((load or 0.0) + area * stick / tangent) if push > 0.0 else 0.0
        iq = (1.0 - 0.5 * lean) ** 5
        ig = (1.0 - (0.7 - base / (2.5 * math.pi)) * lean) ** 5
        dq = 1.0 + 2.0 * k * tangent * (1.0 - math.sin(math.radians(angle))) ** 2
        bq, bg = math.exp(-2.0 * base * tangent), math.exp(-2.7 * base * tangent)
        along = v["force_direction"]

        def side(short: float, long: float | None, own: bool) -> tuple[float, ...]:
            q_i, g_i = (iq, ig) if own else (1.0, 1.0)
            other = 1.0 if own else ig
            part = 0.0 if long is None else short / long
            sq = 1.0 + math.sin(math.radians(angle)) * part * q_i
            sg = max(1.0 - 0.4 * part * g_i / other, 0.6)
            unit = soil_weights(v["unit_weight"], v["depth"], short, v["water_depth"], CALC_ID)[1]
            psi_q, psi_g = sq * dq * q_i * bq * slope, sg * g_i * bg * slope
            total = (surcharge + extra) * nq * psi_q - extra + 0.5 * unit * short * ng * psi_g
            return total, sq, sg, q_i, g_i, unit

        across = side(b, length, along == "width")
        governs, best = 1.0, across
        if length is not None:
            other_way = side(length, b, along == "length")
            if other_way[0] < across[0] * (1.0 - 1e-12):
                governs, best = 2.0, other_way
        elif along == "length" and push > 0.0:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a force along the length also needs length.",
                hint="Give the length of the footing and the forces on the whole footing.",
            )
        ultimate, sq, sg, q_i, g_i, unit = best
        result.update(
            n_gamma=ng,
            shape_q=sq,
            shape_gamma=sg,
            depth_q=dq,
            incline_q=q_i,
            incline_gamma=g_i,
            base_q=bq,
            base_gamma=bg,
            ground_factor=slope,
            mean_unit_weight=unit,
        )
    allowable = ultimate / v["safety_factor"]
    result.update(
        ultimate_capacity=ultimate,
        allowable_capacity=allowable,
        net_allowable_capacity=allowable - surcharge,
        governing_side=governs,
    )
    if load:  # no load, no safety against it
        result["safety"] = ultimate * area / load
    if v["ground_angle"] > 26.6 or (ground > 0.0 and ratio > 1.0):
        ctx.warn(
            "steep_ground",
            "The manual advises care with ground steeper than 1 in 2 and with footings deeper than wide on a slope.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ultimate bearing capacity with inclined load, base or ground (Brinch Hansen)",
        version="1.0.1",
        summary="Ultimate and allowable bearing capacity with the factors of Brinch Hansen (1970) for shape, depth, a horizontal force along either side, an inclined base and sloping ground.",
        keywords=(
            "Brinch Hansen",
            "Hansen",
            "Vesic",
            "inclined load",
            "inclined base",
            "sloping ground",
            "ultimate bearing capacity",
            "horizontal force",
            "汉森公式",
            "魏锡克",
            "极限承载力",
            "倾斜荷载",
            "基底倾斜",
            "地面倾斜",
        ),
        inputs=(
            Param(
                "friction_angle",
                "Friction angle of the soil. Clay under quick loading has 0.",
                unit="deg",
                symbol="φ",
                hard_min=0.0,
                hard_max=50.0,
            ),
            zero(
                "cohesion",
                "Cohesion, or the undrained strength with a friction angle of 0.",
                "kPa",
                "c",
                "sand has none",
            ),
            positive("width", "Shorter side of the base; for an eccentric load the effective one.", "m", "B"),
            positive(
                "length",
                "Longer side of the base; for an eccentric load the effective one. Without it, a long strip. For a circle give width and length as its diameter.",
                "m",
                "L",
                False,
            ),
            not_negative("depth", "Depth of the base below the ground.", "m", "D_f"),
            positive(
                "depth_width",
                "Width for the depth factors. Without it, width. For an eccentric load the full width is on the safe side.",
                "m",
                "B_d",
                False,
            ),
            UNIT_WEIGHT,
            WATER_DEPTH,
            not_negative("vertical_load", "Vertical load at the base. For a strip, on one metre.", "kN", "V", False),
            zero(
                "horizontal_force",
                "Horizontal force at the base. For a strip, on one metre.",
                "kN",
                "H",
                "vertical load",
            ),
            Param(
                "force_direction",
                "Side of the base along which the horizontal force acts.",
                kind="choice",
                choices=("width", "length"),
                default="width",
                default_reason="the weaker direction of a long footing",
            ),
            zero(
                "base_adhesion",
                "Adhesion between base and soil, at most the cohesion.",
                "kPa",
                "c_a",
                "adhesion left out, on the safe side",
            ),
            zero("base_angle", "Angle between the base and the horizontal.", "deg", "η", "level base", hard_max=45.0),
            zero(
                "ground_angle",
                "Slope of the ground, falling away from the footing.",
                "deg",
                "β",
                "level ground",
                hard_max=45.0,
            ),
            SAFETY,
        ),
        outputs=(
            Output("ultimate_capacity", "Vertical pressure at which the ground fails.", "kPa", "q_ult"),
            Output("allowable_capacity", "Ultimate capacity over the safety factor.", "kPa", "q_all"),
            Output(
                "net_allowable_capacity", "Allowable capacity less the soil pressure beside the base.", "kPa", "q_net"
            ),
            Output("safety", "Ultimate capacity over the pressure of the vertical load.", "1", "F"),
            Output("governing_side", "1: failure across the width decides. 2: failure along the length.", "1", "m"),
            Output("surcharge", "Effective soil pressure beside the base.", "kPa", "σ_D"),
            Output("mean_unit_weight", "Mean effective unit weight below the base.", "kN/m**3", "γ_m"),
            Output("n_c", "Bearing capacity factor for cohesion.", "1", "N_c"),
            Output("n_q", "Bearing capacity factor for the soil beside.", "1", "N_q"),
            Output("n_gamma", "Bearing capacity factor for the soil below.", "1", "N_γ"),
            Output("sum_factor", "Sum of the corrections for φ = 0.", "1", "Ψ_c"),
            Output("shape_q", "Shape factor for the soil beside.", "1", "s_q"),
            Output("shape_gamma", "Shape factor for the soil below.", "1", "s_γ"),
            Output("depth_q", "Depth factor.", "1", "d_q"),
            Output("incline_q", "Inclination factor for the soil beside.", "1", "i_q"),
            Output("incline_gamma", "Inclination factor for the soil below.", "1", "i_γ"),
            Output("base_q", "Factor of the inclined base for the soil beside.", "1", "b_q"),
            Output("base_gamma", "Factor of the inclined base for the soil below.", "1", "b_γ"),
            Output("ground_factor", "Factor of the sloping ground.", "1", "g_q"),
        ),
        formulas=(
            "φ > 0: q_ult = (σ_D + c·cot φ)·N_q·s_q·d_q·i_q·b_q·g_q − c·cot φ + 0.5·γ_m·B·N_γ·s_γ·i_γ·b_γ·g_q",
            "N_q = tan²(45° + φ/2)·e^(π·tan φ), N_γ = 1.5·(N_q − 1)·tan φ",
            "s_q = 1 + sin φ·i_q·B/L, s_γ = 1 − 0.4·B/L·i_γB/i_γL ≥ 0.6",
            "d_q = 1 + 2·k·tan φ·(1 − sin φ)²",
            "k = D_f/B_d, from 1 on arctan(D_f/B_d)",
            "i_q = (1 − 0.5·H/(V + A·c_a·cot φ))^5",
            "i_γ = (1 − (0.7 − η/450°)·H/(V + A·c_a·cot φ))^5",
            "b_q = e^(−2·η·tan φ), b_γ = e^(−2.7·η·tan φ), g_q = (1 − 0.5·tan β)^5",
            "φ = 0: q_ult = c·(2 + π)·Ψ_c + σ_D",
            "Ψ_c = 1 + 0.2·B/L + 0.4·k − i_a − (β + η)/(2 + π)·2",
            "i_a = 0.5 − 0.5·√(1 − H/(A·c_a)); with H the part 0.2·B/L is left out",
        ),
        assumptions=(
            "For φ > 0 both directions are checked and the smaller result counts. Along the length B and L change places.",
            "Cohesion with φ > 0 enters through c·cot φ, the form that Brinch Hansen gave himself.",
            "For φ = 0 and a horizontal force the shape factor is left out, on the safe side.",
            "The manual prints N_q with tan²(π + φ/2); its Table 5-6 and its values belong to tan²(π/4 + φ/2), used here.",
            "With φ = 0 the total unit weight counts, wherever the water table lies.",
        ),
        limitations=(
            SCOPE,
            "Holds for general shear failure of firm ground. Loose sand and soft clay fail earlier.",
            "The ground slopes away over a long distance. A footing near the top of a slope needs a slope stability analysis.",
            "For φ = 0 on sloping ground the pull of the soil weight below the base is not part of the factors.",
            "In the inclined example of the manual (Figure 5-12) s_γ is 0.6; its own formula gives 0.86, and 5 % more capacity. Figure 5-13 prints s_q = 1.381 where the formula gives 1.481.",
            "Large footings on sand are limited by settlement long before this capacity.",
        ),
        sources=(
            ufc_mechanics(
                "5-3.2 and 5-3.3.3, equations 5-15 to 5-21, Figure 5-6, Tables 5-7 and 5-8",
                "Bearing capacity after Brinch Hansen (1970). The vertical load of Figure 5-12 is used as a check.",
            ),
        ),
        related=(
            "mechanical/C-2201",
            "mechanical/C-2202",
            "mechanical/C-2007",
            "mechanical/C-2401",
        ),
        formula=_formula,
    )
)
