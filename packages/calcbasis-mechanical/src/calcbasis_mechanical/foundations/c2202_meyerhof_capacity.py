"""mechanical/C-2202 — Ultimate bearing capacity of a footing (Meyerhof)."""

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

CALC_ID = "mechanical/C-2202"


def _formula(v, ctx):
    c, angle, tilt = v["cohesion"], v["friction_angle"], v["load_angle"]
    refuse_no_strength(c, angle, CALC_ID)
    b, length = v["width"], v["length"]
    if length is not None and length < b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: length must not be below width.",
            hint="width is the shorter side. With an eccentric load compare the effective sides.",
        )
    if 0.0 < angle <= tilt:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load leans {tilt:g}° and the soil has a friction angle of {angle:g}°.",
            hint="The rule holds for a load angle below the friction angle. Reduce the horizontal force.",
        )
    nc, nq = capacity_factors(angle)
    ng = (nq - 1.0) * math.tan(math.radians(1.4 * angle))
    kp = math.tan(math.pi / 4.0 + math.radians(angle) / 2.0) ** 2
    ratio = 0.0 if length is None or tilt > 0.0 else b / length
    k = v["depth"] / (v["depth_width"] or b)
    frictional = angle > 10.0
    sc = 1.0 + 0.2 * ratio * kp
    dc = 1.0 + 0.2 * k * math.sqrt(kp)
    sq = 1.0 + 0.1 * ratio * kp if frictional else 1.0
    dq = 1.0 + 0.1 * k * math.sqrt(kp) if frictional else 1.0
    ic = (1.0 - tilt / 90.0) ** 2
    ig = (1.0 - tilt / angle) ** 2 if angle > 0.0 else 1.0
    surcharge, below = soil_weights(v["unit_weight"], v["depth"], b, v["water_depth"] if angle > 0.0 else None, CALC_ID)
    part_c = c * nc * sc * dc * ic
    part_q = surcharge * nq * sq * dq * ic
    part_g = 0.5 * below * b * ng * sq * dq * ig
    ultimate = part_c + part_q + part_g
    allowable = ultimate / v["safety_factor"]
    if k > 1.0:
        ctx.warn(
            "deep_footing",
            "The footing is deeper than wide. The depth factors come from shallow footings; use them with care.",
        )
    return {
        "ultimate_capacity": ultimate,
        "allowable_capacity": allowable,
        "net_allowable_capacity": allowable - surcharge,
        "cohesion_part": part_c,
        "surcharge_part": part_q,
        "weight_part": part_g,
        "surcharge": surcharge,
        "mean_unit_weight": below,
        "n_c": nc,
        "n_q": nq,
        "n_gamma": ng,
        "shape_c": sc,
        "shape_q": sq,
        "depth_c": dc,
        "depth_q": dq,
        "incline_c": ic,
        "incline_gamma": ig,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ultimate bearing capacity of a footing (Meyerhof)",
        version="1.0.0",
        summary="Ultimate and allowable bearing capacity from cohesion and friction angle with the shape, depth and load inclination factors of Meyerhof (1963), and with ground water.",
        keywords=(
            "Meyerhof",
            "ultimate bearing capacity",
            "inclined load",
            "depth factor",
            "bearing capacity factors",
            "梅耶霍夫",
            "极限承载力",
            "倾斜荷载",
            "深度系数",
            "地基承载力",
            "承载力系数",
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
            zero("load_angle", "Angle between the load and the vertical.", "deg", "θ", "vertical load", hard_max=45.0),
            SAFETY,
        ),
        outputs=(
            Output("ultimate_capacity", "Pressure at which the ground fails.", "kPa", "q_ult"),
            Output("allowable_capacity", "Ultimate capacity over the safety factor.", "kPa", "q_all"),
            Output(
                "net_allowable_capacity", "Allowable capacity less the soil pressure beside the base.", "kPa", "q_net"
            ),
            Output("cohesion_part", "Part from the cohesion.", "kPa", "q_1"),
            Output("surcharge_part", "Part from the soil beside the footing.", "kPa", "q_2"),
            Output("weight_part", "Part from the soil below the footing.", "kPa", "q_3"),
            Output("surcharge", "Effective soil pressure beside the base.", "kPa", "σ_D"),
            Output("mean_unit_weight", "Mean effective unit weight below the base.", "kN/m**3", "γ_m"),
            Output("n_c", "Bearing capacity factor for cohesion.", "1", "N_c"),
            Output("n_q", "Bearing capacity factor for the soil beside.", "1", "N_q"),
            Output("n_gamma", "Bearing capacity factor for the soil below.", "1", "N_γ"),
            Output("shape_c", "Shape factor for cohesion.", "1", "s_c"),
            Output("shape_q", "Shape factor for the other two parts.", "1", "s_q"),
            Output("depth_c", "Depth factor for cohesion.", "1", "d_c"),
            Output("depth_q", "Depth factor for the other two parts.", "1", "d_q"),
            Output("incline_c", "Inclination factor for cohesion and the soil beside.", "1", "i_c"),
            Output("incline_gamma", "Inclination factor for the soil below.", "1", "i_γ"),
        ),
        formulas=(
            "q_1 = c·N_c·s_c·d_c·i_c, q_2 = σ_D·N_q·s_q·d_q·i_c",
            "q_3 = 0.5·γ_m·B·N_γ·s_q·d_q·i_γ, q_ult = q_1 + q_2 + q_3",
            "N_q = K_p·e^(π·tan φ), K_p = tan²(45° + φ/2)",
            "N_c = (N_q − 1)/tan φ, 2 + π for φ = 0; N_γ = (N_q − 1)·tan(1.4·φ)",
            "s_c = 1 + 0.2·K_p·B/L, d_c = 1 + 0.2·√K_p·D_f/B_d",
            "φ > 10°: s_q = 1 + 0.1·K_p·B/L, d_q = 1 + 0.1·√K_p·D_f/B_d; else 1",
            "i_c = (1 − θ/90°)², i_γ = (1 − θ/φ)²",
            "σ_D = γ·D_f, less 9.81 kN/m³ below the water table",
            "γ_m = γ − γ_w·(D_f + B − D_w)/B between base and D_f + B",
            "q_all = q_ult/F_S, q_net = q_all − σ_D",
        ),
        assumptions=(
            "The ground is level and the same down to about one width below the base.",
            "With an inclined load the shape factors are 1, as the manual advises.",
            "The table gives factors for φ = 0 and for φ above 10°. Between them s_q and d_q are taken as 1, on the safe side.",
            "With φ = 0 the total unit weight counts, wherever the water table lies.",
        ),
        limitations=(
            SCOPE,
            "Holds for general shear failure of firm ground. Loose sand and soft clay fail earlier.",
            "Check a horizontal force against sliding as well.",
            "Not for an inclined base, sloping ground or layered soil.",
            "Large footings on sand are limited by settlement long before this capacity.",
        ),
        sources=(
            ufc_mechanics(
                "5-3.2 and 5-3.3.2, equation 5-15, Figure 5-6, Table 5-6",
                "Bearing capacity after Meyerhof (1963). The examples of Figures 5-11 and 5-13 are used as checks.",
            ),
        ),
        related=(
            "mechanical/C-2201",
            "mechanical/C-2203",
            "mechanical/C-2007",
            "mechanical/C-2401",
        ),
        formula=_formula,
    )
)
