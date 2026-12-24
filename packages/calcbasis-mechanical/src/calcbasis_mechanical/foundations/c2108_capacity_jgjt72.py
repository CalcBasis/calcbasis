"""mechanical/C-2108 — Ultimate bearing capacity with a safety factor (JGJ/T 72)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import capacity_factors, refuse_no_strength
from ._gb import jgjt72, not_negative, positive

CALC_ID = "mechanical/C-2108"
SCOPE = "Follows JGJ/T 72-2017, Appendix B. The standard asks to compare the value with plate load tests and local experience."


def _formula(v, ctx):
    phi, c = v["friction_angle"], v["cohesion"]
    refuse_no_strength(c, phi, CALC_ID)
    width, length = v["width"], v["length"]
    shape = v["shape"]
    if shape == "rectangle":
        if length is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a rectangle needs length.",
                hint="Give the longer side, or choose strip, square or circle.",
            )
        if length < width:
            raise CalcError("invalid_value", f"{CALC_ID}: length is below width.", hint="width is the shorter side.")
        ratio = width / length
    else:
        ratio = 0.0 if shape == "strip" else 1.0
    slope = math.tan(math.radians(phi))
    nc, nq = capacity_factors(phi)
    ng = 2.0 * (nq + 1.0) * slope
    shapes = (1.0 - 0.4 * ratio, 1.0 + ratio * slope, 1.0 + ratio * nq / nc)
    used = min(width, 6.0)
    parts = (
        0.5 * ng * shapes[0] * used * v["unit_weight_below"],
        nq * shapes[1] * v["unit_weight_above"] * v["depth"],
        nc * shapes[2] * c,
    )
    if width > 6.0:
        ctx.warn("width_limited", "The width counts with no more than 6 m.")
    return {
        "characteristic_capacity": sum(parts) / v["safety_factor"],
        "ultimate_capacity": sum(parts),
        "weight_part": parts[0],
        "surcharge_part": parts[1],
        "cohesion_part": parts[2],
        "n_gamma": ng,
        "n_q": nq,
        "n_c": nc,
        "shape_gamma": shapes[0],
        "shape_q": shapes[1],
        "shape_c": shapes[2],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ultimate bearing capacity with a safety factor (JGJ/T 72)",
        version="1.0.0",
        summary="Ultimate bearing capacity of the ground below tall buildings and its characteristic value, from the strength of the soil, to JGJ/T 72-2017, Appendix B.",
        keywords=(
            "ultimate bearing capacity",
            "tall building foundation",
            "safety factor bearing capacity",
            "raft bearing capacity",
            "地基极限承载力",
            "承载力系数",
            "安全系数法",
            "高层建筑地基承载力",
            "箱形基础承载力",
            "筏形基础承载力",
            "JGJ/T 72",
            "JGJ 72",
        ),
        inputs=(
            Param(
                "friction_angle",
                "Characteristic friction angle of the bearing layer.",
                unit="deg",
                symbol="φ_k",
                hard_min=0.0,
                hard_max=50.0,
            ),
            not_negative("cohesion", "Characteristic cohesion of the bearing layer.", "kPa", "c_k"),
            Param("shape", "Shape of the base.", kind="choice", choices=("strip", "rectangle", "square", "circle")),
            positive("width", "Shorter side or diameter of the base.", "m", "b"),
            positive("length", "Longer side of a rectangle.", "m", "l", False),
            not_negative(
                "depth",
                "Depth of the base. From the ground outside for box and raft foundations; from the floor inside for footings in a basement.",
                "m",
                "d",
            ),
            positive(
                "unit_weight_above",
                "Mean unit weight of the soil above the base. Below the ground water take off the buoyancy.",
                "kN/m**3",
                "γ_0",
            ),
            positive(
                "unit_weight_below",
                "Mean unit weight of the soil below the base. Below the ground water take off the buoyancy.",
                "kN/m**3",
                "γ",
            ),
            Param(
                "safety_factor",
                "Safety factor. The standard gives 2 to 3 by the class of the building and the quality of the soil data.",
                unit="1",
                symbol="K",
                default=3.0,
                default_reason="the upper end of the range, on the safe side",
                hard_min=2.0,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("characteristic_capacity", "Characteristic bearing capacity.", "kPa", "f_ak"),
            Output("ultimate_capacity", "Ultimate bearing capacity.", "kPa", "f_u"),
            Output("weight_part", "Part from the soil below the base.", "kPa", "f_1"),
            Output("surcharge_part", "Part from the soil beside the base.", "kPa", "f_2"),
            Output("cohesion_part", "Part from the cohesion.", "kPa", "f_3"),
            Output("n_gamma", "Factor for the soil below.", "1", "N_γ"),
            Output("n_q", "Factor for the soil beside.", "1", "N_q"),
            Output("n_c", "Factor for the cohesion.", "1", "N_c"),
            Output("shape_gamma", "Shape factor for the soil below.", "1", "ζ_γ"),
            Output("shape_q", "Shape factor for the soil beside.", "1", "ζ_q"),
            Output("shape_c", "Shape factor for the cohesion.", "1", "ζ_c"),
        ),
        formulas=(
            "f_u = f_1 + f_2 + f_3, f_ak = f_u/K",
            "f_1 = 0.5·N_γ·ζ_γ·b·γ, b ≤ 6 m",
            "f_2 = N_q·ζ_q·γ_0·d, f_3 = N_c·ζ_c·c_k",
            "N_q = e^(π·tan φ_k)·tan²(45° + φ_k/2)",
            "N_c = (N_q − 1)·cot φ_k, N_γ = 2·(N_q + 1)·tan φ_k; φ_k = 0: N_c = 5.14",
            "ζ_γ = 1 − 0.4·b/l, ζ_q = 1 + b/l·tan φ_k, ζ_c = 1 + b/l·N_q/N_c",
        ),
        assumptions=(
            "The load acts in the middle and is vertical.",
            "The ground is even below the base, down to about its width.",
        ),
        limitations=(
            SCOPE,
            "f_ak from here already holds the depth and the width. Do not correct it again by GB 50007, 5.2.4.",
            "If the soil outside is lighter than the soil dug out (a basement beside the tower), take a smaller depth (B.0.2).",
            "Settlement often decides for rafts, see mechanical/C-3007.",
        ),
        sources=(jgjt72("Appendix B and 8.2.7", "Formula, factors, shapes and safety factor."),),
        related=(
            "mechanical/C-2101",
            "mechanical/C-2102",
            "mechanical/C-2202",
            "mechanical/C-2104",
        ),
        formula=_formula,
    )
)
