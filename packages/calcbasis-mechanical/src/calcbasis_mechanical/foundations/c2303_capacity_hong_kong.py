"""mechanical/C-2303 — Bearing capacity of soil below a shallow footing (Hong Kong)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import capacity_factors, refuse_no_strength
from ._gb import hk_foundations, not_negative, positive, zero

CALC_ID = "mechanical/C-2303"
SCOPE = "Follows the Code of Practice for Foundations 2017 of Hong Kong."


def _formula(v, ctx):
    c, phi, tilt, ground = (
        v["cohesion"],
        v["friction_angle"],
        math.radians(v["base_tilt"]),
        math.radians(v["slope_angle"]),
    )
    refuse_no_strength(c, phi, CALC_ID)
    if v["length"] < v["width"]:
        raise CalcError("invalid_value", f"{CALC_ID}: length is below width.", hint="width is the shorter side.")
    if phi > 0.0 and v["slope_angle"] >= phi and c == 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a slope as steep as the friction angle does not stand without cohesion.",
            hint="Make the slope flatter, or check it by a slope analysis.",
        )
    b, length = v["width"] - 2.0 * v["width_eccentricity"], v["length"] - 2.0 * v["length_eccentricity"]
    if b <= 0.0 or length <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the load lies outside the base.",
            hint="Each eccentricity must be below half the side.",
        )
    load, push = v["vertical_load"], v["horizontal_load"]
    ratio = b / length
    area, slope = b * length, math.tan(math.radians(phi))
    power = (
        (2.0 + ratio) / (1.0 + ratio) if v["push_direction"] == "width" else (2.0 + 1.0 / ratio) / (1.0 + 1.0 / ratio)
    )
    nc, nq = capacity_factors(phi)
    ng = 2.0 * (nq + 1.0) * slope
    if phi > 0.0:
        rest = 1.0 - push / (load + area * c / slope)
        if rest <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the horizontal load is above the strength of the base.",
                hint="The footing slides. See mechanical/C-2401.",
            )
        sc, sg, sq = 1.0 + ratio * nq / nc, 1.0 - 0.4 * ratio, 1.0 + ratio * slope
        iq, ig = rest**power, rest ** (power + 1.0)
        ic = iq - (1.0 - iq) / (nc * slope)
        tq = (1.0 - tilt * slope) ** 2
        tc = tq - (1.0 - tq) / (nc * slope)
        gq = (1.0 - math.tan(ground)) ** 2 if v["slope_angle"] <= 45.0 else 0.0
        gc, gg = math.exp(-2.0 * ground * slope), gq
    else:
        if push > c * area * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the horizontal load is above the strength of the base.",
                hint="The footing slides. See mechanical/C-2401.",
            )
        sc, sg, sq = 1.0 + 0.2 * ratio, 1.0, 1.0
        ic, ig, iq = 0.5 + 0.5 * math.sqrt(max(1.0 - push / (c * area), 0.0)), 1.0, 1.0
        tc, tq = 1.0 - 2.0 * tilt / (math.pi + 2.0), 1.0
        gc, gg, gq = 1.0 - 2.0 * ground / (math.pi + 2.0), 1.0, 1.0
    gamma, depth = v["unit_weight"], v["depth"]
    beside = gamma * min(depth, 3.0, v["width"])
    parts = (c * nc * sc * ic * tc, 0.5 * b * gamma * ng * sg * ig * tq, beside * nq * sq * iq * tq)
    level = sum(parts)
    edge = parts[0] * gc + parts[1] * gg + parts[2] * gq
    ultimate = level
    if ground > 0.0:
        start = depth / math.tan(ground)
        far = 4.0 * v["width"]
        place = v["crest_distance"]
        if place is None:
            place = -start
        if place < -start * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the front of the base sticks out of the slope.",
                hint=f"crest_distance must not be below {-start:.4g} m.",
            )
        ultimate = edge + (level - edge) * min(max(place + start, 0.0) / (far + start), 1.0)
    capped = min(ultimate, 3000.0)
    if ultimate > 3000.0:
        ctx.warn("capacity_capped", "The code limits the ultimate capacity to 3000 kPa.")
    over = gamma * depth
    allowed = (capped - over) / v["safety_factor"] + over if capped > over else capped / v["safety_factor"]
    pressure = load / area
    if pressure > allowed * (1.0 + 1e-9):
        ctx.warn("pressure_too_high", "The pressure on the effective area is above the allowable pressure.")
    return {
        "allowable_pressure": allowed,
        "ultimate_capacity": capped,
        "pressure": pressure,
        "utilization": 100.0 * pressure / allowed,
        "level_ground_capacity": level,
        "slope_edge_capacity": edge,
        "effective_width": b,
        "effective_length": length,
        "surcharge": beside,
        "n_c": nc,
        "n_q": nq,
        "n_gamma": ng,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bearing capacity of soil below a shallow footing (Hong Kong)",
        version="1.0.0",
        summary="Ultimate and allowable bearing pressure by the equation of the Hong Kong Code of Practice for Foundations 2017, with load inclination, tilted base and a slope in front.",
        keywords=(
            "Hong Kong bearing capacity",
            "footing near slope",
            "bearing capacity equation",
            "sloping ground factor",
            "tilted base",
            "crest of slope",
            "香港地基守则",
            "香港承载力公式",
            "斜坡附近基础承载力",
            "坡顶基础",
            "地基承载力公式",
        ),
        inputs=(
            not_negative(
                "cohesion", "Effective cohesion; with a friction angle of 0 the undrained strength.", "kPa", "c'"
            ),
            Param(
                "friction_angle",
                "Effective friction angle; 0 for the undrained case.",
                unit="deg",
                symbol="φ'",
                hard_min=0.0,
                hard_max=50.0,
            ),
            positive(
                "unit_weight",
                "Effective unit weight of the soil: total weight when dry, less the buoyancy when submerged.",
                "kN/m**3",
                "γ_s",
            ),
            positive("width", "Shorter side of the base.", "m", "B_f"),
            positive("length", "Longer side of the base.", "m", "L_f"),
            not_negative("depth", "Depth of the base below the ground.", "m", "D_f"),
            positive("vertical_load", "Vertical load on the base.", "kN", "P"),
            zero("horizontal_load", "Horizontal load on the base.", "kN", "H", "vertical load only"),
            Param(
                "push_direction",
                "Side along which the horizontal load acts.",
                kind="choice",
                choices=("width", "length"),
                default="width",
                default_reason="the usual and the weaker direction",
            ),
            zero(
                "width_eccentricity",
                "Distance of the load from the middle along the width.",
                "m",
                "e_B",
                "load in the middle",
            ),
            zero(
                "length_eccentricity",
                "Distance of the load from the middle along the length.",
                "m",
                "e_L",
                "load in the middle",
            ),
            Param(
                "base_tilt",
                "Tilt of the base to the horizontal.",
                unit="deg",
                symbol="α_f",
                default=0.0,
                default_reason="a level base",
                hard_min=0.0,
                hard_max=44.9,
            ),
            Param(
                "slope_angle",
                "Angle of the ground that falls away in front of the footing.",
                unit="deg",
                symbol="ω",
                default=0.0,
                default_reason="level ground",
                hard_min=0.0,
                hard_max=89.0,
            ),
            Param(
                "crest_distance",
                "Distance from the crest of the slope to the front of the base; negative on the slope. Without it the footing sits at the face of the slope, the worst place.",
                unit="m",
                symbol="x_b",
                required=False,
            ),
            Param(
                "safety_factor",
                "Safety factor.",
                unit="1",
                symbol="F",
                default=3.0,
                default_reason="the least that the code allows",
                hard_min=3.0,
                hard_max=10.0,
            ),
        ),
        outputs=(
            Output("allowable_pressure", "Allowable bearing pressure.", "kPa", "q_a"),
            Output("ultimate_capacity", "Ultimate bearing capacity, at most 3000 kPa.", "kPa", "q_u"),
            Output("pressure", "Vertical load over the effective area.", "kPa", "p"),
            Output("utilization", "Pressure over the allowable pressure.", "percent", "η"),
            Output("level_ground_capacity", "Ultimate capacity on level ground.", "kPa", "q_1"),
            Output("slope_edge_capacity", "Ultimate capacity at the face of the slope.", "kPa", "q_2"),
            Output("effective_width", "Effective width.", "m", "B_e"),
            Output("effective_length", "Effective length.", "m", "L_e"),
            Output("surcharge", "Pressure beside the base that counts.", "kPa", "q"),
            Output("n_c", "Bearing capacity factor for cohesion.", "1", "N_c"),
            Output("n_q", "Bearing capacity factor for the soil beside.", "1", "N_q"),
            Output("n_gamma", "Bearing capacity factor for the soil below.", "1", "N_γ"),
        ),
        formulas=(
            "q_a = (q_u − q_o)/F + q_o, q_o = γ_s·D_f, q_u ≤ 3000 kPa",
            "q_u = c'·N_c·ζ_c + 0.5·B_e·γ_s·N_γ·ζ_γ + q·N_q·ζ_q",
            "B_e = B_f − 2·e_B, L_e = L_f − 2·e_L, q = γ_s·min(D_f, 3 m, B_f)",
            "N_q = e^(π·tan φ')·tan²(45° + φ'/2), N_c = (N_q − 1)·cot φ', N_γ = 2·(N_q + 1)·tan φ'",
            "each ζ: shape, inclination, tilt and slope factors of Table 2.3 multiplied",
            "slope: ζ_qg = ζ_γg = (1 − tan ω)², ζ_cg = e^(−2·ω·tan φ'); φ' = 0: ζ_cg = 1 − 2·ω/(π + 2)",
            "q_u = q_2 + (q_1 − q_2)·(x_b + D_f·cot ω)/(4·B_f + D_f·cot ω), at most q_1",
        ),
        assumptions=(
            "The soil is uniform below the footing.",
            "The soil beside the base stays there for the life of the building.",
            "Between the face of the slope and a distance of four widths the capacity grows in a straight line, as in Figure 2.3.",
        ),
        limitations=(
            SCOPE,
            "The code uses the equation for granular soil; it also gives factors for the undrained case, which are included.",
            "The stability of the whole slope with the footing on it needs its own check.",
            "Settlement needs its own check (2.3 of the code).",
            "For slopes above 45° the factors for the soil beside and below are 0.",
        ),
        sources=(
            hk_foundations(
                "2.2.4, Table 2.3, Figures 2.2 and 2.3", "Equation, factors, safety factor and the rule near a slope."
            ),
        ),
        related=(
            "mechanical/C-2202",
            "mechanical/C-2209",
            "mechanical/C-2405",
            "mechanical/C-2401",
        ),
        formula=_formula,
    )
)
