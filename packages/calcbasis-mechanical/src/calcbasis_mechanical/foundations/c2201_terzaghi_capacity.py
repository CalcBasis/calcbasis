"""mechanical/C-2201 — Ultimate bearing capacity of a footing (Terzaghi formula, FHWA)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE_FREE as SCOPE
from ._gb import fhwa_soils, not_negative, positive, zero

CALC_ID = "mechanical/C-2201"


def _formula(v, ctx):
    b, length = v["width"], v["length"]
    if length is not None and length < b:
        b, length = length, b
    c, angle = v["cohesion"], v["friction_angle"]
    if c == 0.0 and angle == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a soil with neither cohesion nor friction carries nothing.",
            hint="Clay under quick loading has a friction angle of 0 and its undrained strength as cohesion.",
        )
    tangent = math.tan(math.radians(angle))
    if v["shear"] == "local":
        c, tangent = 0.67 * c, 0.67 * tangent
    phi = math.atan(tangent)
    if tangent > 0.0:
        nq = math.exp(math.pi * tangent) * math.tan(math.pi / 4.0 + phi / 2.0) ** 2
        nc = (nq - 1.0) / tangent
    else:
        nq, nc = 1.0, 2.0 + math.pi
    ng = 2.0 * (nq + 1.0) * tangent
    ratio = 0.0 if length is None or length >= 10.0 * b else b / length
    if tangent > 0.0:
        sc, sq, sg = 1.0 + ratio * nq / nc, 1.0 + ratio * tangent, 1.0 - 0.4 * ratio
        bq = (1.0 - 0.017 * v["base_angle"] * tangent) ** 2
        bc = bq - (1.0 - bq) / (nc * tangent)
    else:
        sc, sq, sg = 1.0 + ratio / 5.0, 1.0, 1.0
        bq, bc = 1.0, 1.0 - v["base_angle"] / 147.3
    depth, water = v["depth"], v["water_depth"]
    if water is None or water >= depth + 1.5 * b:
        wq = wg = 1.0
    elif water >= depth:
        wq, wg = 1.0, 0.5 + 0.5 * (water - depth) / (1.5 * b)
    else:
        wq, wg = 0.5 + 0.5 * water / depth, 0.5
    surcharge = v["unit_weight_above"] * depth
    part_q = surcharge * wq * sq * bq * v["depth_factor"]
    part_c, part_g = c * nc * sc * bc, 0.5 * v["unit_weight_below"] * b * ng * wg * sg * bq
    ultimate = part_c + part_q * nq + part_g
    return {
        "ultimate_capacity": ultimate,
        "allowable_capacity": ultimate / v["safety_factor"],
        "net_ultimate_capacity": part_c + part_q * (nq - 1.0) + part_g,
        "cohesion_part": part_c,
        "surcharge_part": part_q * nq,
        "weight_part": part_g,
        "n_c": nc,
        "n_q": nq,
        "n_gamma": ng,
        "shape_c": sc,
        "shape_q": sq,
        "shape_gamma": sg,
        "water_q": wq,
        "water_gamma": wg,
        "base_c": bc,
        "base_q": bq,
        "used_angle": math.degrees(phi),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ultimate bearing capacity of a footing (Terzaghi formula, FHWA)",
        version="1.0.0",
        summary="Ultimate and allowable bearing capacity from cohesion and friction angle, with the factors of the FHWA manual for shape, ground water, depth, an inclined base and local shear.",
        keywords=(
            "Terzaghi",
            "ultimate bearing capacity",
            "bearing capacity factors",
            "Nc Nq Ngamma",
            "shape factor",
            "local shear",
            "极限承载力",
            "太沙基",
            "承载力系数",
            "地基承载力",
            "地下水",
            "FHWA",
        ),
        inputs=(
            Param(
                "friction_angle",
                "Friction angle of the soil. Clay under quick loading has 0.",
                unit="deg",
                symbol="φ",
                hard_min=0.0,
                hard_max=45.0,
            ),
            zero(
                "cohesion",
                "Cohesion, or the undrained strength with a friction angle of 0.",
                "kPa",
                "c",
                "sand has none",
            ),
            positive("width", "Width of the footing; for an eccentric load the effective one.", "m", "B_f"),
            positive("length", "Length of the footing. Without it, a long strip.", "m", "L_f", False),
            not_negative("depth", "Depth of the base below the ground.", "m", "D_f"),
            positive(
                "unit_weight_above", "Total unit weight of the soil above the base.", "kN/m**3", "γ_a", hard_max=30.0
            ),
            positive(
                "unit_weight_below", "Total unit weight of the soil below the base.", "kN/m**3", "γ", hard_max=30.0
            ),
            not_negative(
                "water_depth",
                "Depth of the water table below the ground. Without it, no water near the footing.",
                "m",
                "D_W",
                False,
            ),
            zero("base_angle", "Angle between the base and the horizontal.", "deg", "α", "level base", hard_max=10.0),
            positive(
                "depth_factor",
                "Factor for the strength of good fill above the base, Table 8-6 of the manual.",
                "1",
                "d_q",
                False,
                default=1.0,
                default_reason="strength above the base left out, on the safe side",
                soft_min=1.0,
                soft_max=1.4,
                range_reason="1.15 to 1.40 in the table",
            ),
            Param(
                "shear",
                "general for firm ground; local for loose sand, sensitive or brittle clay, where the strength is cut to 0.67.",
                kind="choice",
                choices=("general", "local"),
                default="general",
                default_reason="firm ground, FHWA NHI-06-089, 8.4.5",
            ),
            positive(
                "safety_factor",
                "Safety factor.",
                "1",
                "F_S",
                False,
                default=3.0,
                default_reason="recommended for most footings, FHWA NHI-06-089, 8.4.6",
                soft_min=2.5,
                range_reason="usual values are 2.5 to 3.5",
            ),
        ),
        outputs=(
            Output("ultimate_capacity", "Pressure at which the ground fails.", "kPa", "q_ult"),
            Output("allowable_capacity", "Ultimate capacity over the safety factor.", "kPa", "q_all"),
            Output("net_ultimate_capacity", "Ultimate pressure above the soil weight at the base.", "kPa", "q_net"),
            Output("cohesion_part", "Part from the cohesion.", "kPa", "q_1"),
            Output("surcharge_part", "Part from the soil beside the footing.", "kPa", "q_2"),
            Output("weight_part", "Part from the soil below the footing.", "kPa", "q_3"),
            Output("n_c", "Bearing capacity factor for cohesion.", "1", "N_c"),
            Output("n_q", "Bearing capacity factor for the soil beside.", "1", "N_q"),
            Output("n_gamma", "Bearing capacity factor for the soil below.", "1", "N_γ"),
            Output("shape_c", "Shape factor for cohesion.", "1", "s_c"),
            Output("shape_q", "Shape factor for the soil beside.", "1", "s_q"),
            Output("shape_gamma", "Shape factor for the soil below.", "1", "s_γ"),
            Output("water_q", "Water factor for the soil beside.", "1", "C_wq"),
            Output("water_gamma", "Water factor for the soil below.", "1", "C_wγ"),
            Output("base_c", "Factor of the inclined base for cohesion.", "1", "b_c"),
            Output("base_q", "Factor of the inclined base for the other two parts.", "1", "b_q"),
            Output("used_angle", "Friction angle after a cut for local shear.", "deg", "φ_u"),
        ),
        formulas=(
            "N_q = e^(π·tan φ)·tan²(45° + φ/2)",
            "N_c = (N_q − 1)/tan φ, 2 + π for φ = 0; N_γ = 2·(N_q + 1)·tan φ",
            "q_1 = c·N_c·s_c·b_c, q_2 = γ_a·D_f·N_q·C_wq·s_q·b_q·d_q",
            "q_3 = 0.5·γ·B_f·N_γ·C_wγ·s_γ·b_q, q_ult = q_1 + q_2 + q_3",
            "s_c = 1 + B_f/L_f·N_q/N_c, s_q = 1 + B_f/L_f·tan φ, s_γ = 1 − 0.4·B_f/L_f",
            "φ = 0: s_c = 1 + B_f/(5·L_f), s_q = s_γ = 1",
            "b_q = (1 − 0.017·α·tan φ)², b_c = b_q − (1 − b_q)/(N_c·tan φ)",
            "φ = 0: b_q = 1, b_c = 1 − α/147.3",
            "local shear: c and tan φ times 0.67",
            "q_all = q_ult/F_S; q_net with N_q − 1 in place of N_q",
        ),
        assumptions=(
            "The ground is level and the same down to about 1.5 widths below the base.",
            "C_wq and C_wγ are 0.5 with the water table at the ground. At the base they are 1.0 and 0.5, and 1.0 from 1.5·B_f below the base; between them the values follow straight lines.",
            "Footings with L_f of 10·B_f and more count as strips.",
        ),
        limitations=(
            SCOPE,
            "The load is vertical. Check the shear force against sliding; do not add inclination factors to the shape factors.",
            "Not for footings on or near a slope, and not for layered ground.",
            "Large footings on sand are limited by settlement long before this capacity.",
            "This is a safety factor on the whole load, not a partial factor method.",
        ),
        sources=(
            fhwa_soils(
                "8.4.2 to 8.4.6, equations 8-1 to 8-15, Tables 8-2 to 8-7",
                "Formula of Terzaghi (1943) with the factors of AASHTO (2004).",
            ),
        ),
        related=(
            "mechanical/C-2007",
            "mechanical/C-1203",
            "mechanical/C-2102",
            "mechanical/C-3102",
        ),
        formula=_formula,
    )
)
