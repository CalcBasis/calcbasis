"""mechanical/C-4301 — Punching and shear of a pad footing (Eurocode 2)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._codes import SCOPE_EN as SCOPE
from ._codes import check_range, en1992, slab_shear_strength
from ._gb import positive
from ._pad import CENTRED, FULL_MOMENT, WEIGHT, en_moment_factor, pad_inputs, read_pad, worst

CALC_ID = "mechanical/C-4301"


def _formula(v, ctx):
    f, ratio = v["concrete_strength"], v["steel_ratio"]
    check_range("en1992", f, None, CALC_ID)
    pad = read_pad(v, CALC_ID)
    d, c1, c2 = pad.d, pad.c1, pad.c2
    strength, depth = slab_shear_strength("en1992", f, ratio, d)
    k = en_moment_factor(c1 / c2)

    def perimeter(a):
        around = 2.0 * (c1 + c2) + 2.0 * math.pi * a
        area = c1 * c2 + 2.0 * a * (c1 + c2) + math.pi * a**2
        modulus = c1**2 / 2.0 + c1 * c2 + 2.0 * c2 * a + 4.0 * a**2 + math.pi * a * c1
        force = max(pad.load - pad.mean * area, 0.0)
        return around, force, modulus

    def stress(a):
        around, force, modulus = perimeter(a)
        return (force / around + k * pad.moment / modulus) / d

    far = min(2.0 * d, pad.out_l, pad.out_b)
    use, place = worst(lambda a: stress(a) / (strength * 2.0 * d / a), far)
    around, force, modulus = perimeter(place)
    basic, _, basic_modulus = perimeter(2.0 * d)
    beta = 1.0 + k * pad.moment / pad.load * basic / basic_modulus
    at_column = beta * pad.load / (2.0 * (c1 + c2) * d)
    most = 0.4 * 0.6 * (1.0 - f / 250.0) * f / 1.5
    one_l = 100.0 * pad.shear_l(d) / (pad.width * d * strength)
    one_b = 100.0 * pad.shear_b(d) / (pad.length * d * strength)
    column = 100.0 * at_column / most
    top = max(100.0 * use, column, one_l, one_b)
    if column > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "column_face",
            "The shear stress at the column face is too high for any footing of this depth. Make the footing thicker.",
        )
    elif top > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "shear_too_high",
            f"The shear uses {top:.4g} % of the strength without stirrups: make the footing thicker or add bending steel.",
        )
    return {
        "utilization": top,
        "punching_utilization": 100.0 * use,
        "column_utilization": column,
        "one_way_utilization_l": one_l,
        "one_way_utilization_b": one_b,
        "critical_distance": place,
        "critical_perimeter": around,
        "reduced_force": force / 1e3,
        "punching_stress": stress(place),
        "punching_strength": strength * 2.0 * d / place,
        "basic_strength": strength,
        "column_stress": at_column,
        "column_strength": most,
        "load_factor": beta,
        "moment_factor": k,
        "depth_factor": depth,
        "effective_depth": d,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Punching and shear of a pad footing (Eurocode 2)",
        version="1.0.0",
        summary="Punching of a pad footing at the column face and on all perimeters within 2d, with the soil pressure taken off, with a column moment, and one-way shear, to EN 1992-1-1, 6.4.",
        keywords=(
            "punching shear",
            "column base",
            "control perimeter",
            "EN 1992-1-1",
            "Eurocode 2",
            "vRd,c",
            "pad footing",
            "欧标冲切",
            "独立基础冲切",
            "控制周长",
            "基底反力",
            "欧标基础抗剪",
        ),
        inputs=(
            *pad_inputs(),
            positive("concrete_strength", "Specified cylinder strength of the footing concrete.", "MPa", "f_ck"),
            Param(
                "steel_ratio",
                "Bending steel over width and effective depth, √(ρ_y·ρ_z) of the two directions. The bars must reach past the perimeter.",
                unit="percent",
                symbol="ρ_l",
                hard_min=0.0,
                hard_max=4.0,
                range_reason="more steel is not allowed outside laps",
            ),
        ),
        outputs=(
            Output("utilization", "Largest of all checks.", "percent", "η"),
            Output("punching_utilization", "Punching on the most critical perimeter.", "percent", "η_p"),
            Output("column_utilization", "Shear stress at the column face over its limit.", "percent", "η_0"),
            Output("one_way_utilization_l", "One-way shear at d from the column, along the length.", "percent", "η_1"),
            Output("one_way_utilization_b", "The same along the width.", "percent", "η_2"),
            Output("critical_distance", "Distance of the most critical perimeter from the column.", "mm", "a"),
            Output("critical_perimeter", "Length of this perimeter.", "mm", "u"),
            Output("reduced_force", "Column load less the soil pressure inside this perimeter.", "kN", "V_red"),
            Output("punching_stress", "Shear stress on this perimeter, with the moment.", "MPa", "v_Ed"),
            Output("punching_strength", "Strength at this distance.", "MPa", "v_Rd"),
            Output("basic_strength", "Strength at 2d and for one-way shear.", "MPa", "v_Rdc"),
            Output("column_stress", "Shear stress at the column face.", "MPa", "v_0"),
            Output("column_strength", "Limit at the column face.", "MPa", "v_max"),
            Output("load_factor", "Factor for the moment on the basic perimeter.", "1", "β"),
            Output("moment_factor", "k of Table 6.1.", "1", "k_1"),
            Output("depth_factor", "Factor for the depth.", "1", "k"),
            Output("effective_depth", "Mean effective depth.", "mm", "d"),
        ),
        formulas=(
            "q = N/(B·L), d = h − a_s, 0 < a ≤ 2·d and inside the footing",
            "u = 2·(c_1 + c_2) + 2·π·a, V_red = N − q·(c_1·c_2 + 2·a·(c_1 + c_2) + π·a²)",
            "v_Ed = V_red/(u·d)·(1 + k_1·M·u/(V_red·W))",
            "W = c_1²/2 + c_1·c_2 + 2·c_2·a + 4·a² + π·a·c_1",
            "v_Rdc = 0.12·k·(100·ρ_l·f_ck)^(1/3) ≥ 0.035·k^1.5·√f_ck, k = 1 + √(200/d) ≤ 2",
            "v_Rd = v_Rdc·2·d/a, η_p = largest v_Ed/v_Rd",
            "v_0 = β·N/(2·(c_1 + c_2)·d), β = 1 + k_1·M/N·u_1/W_1 at a = 2·d",
            "v_max = 0.4·0.6·(1 − f_ck/250)·f_ck/1.5",
            "η_1, η_2 = one-way shear at d from the column over v_Rdc",
        ),
        assumptions=(CENTRED, WEIGHT, FULL_MOMENT, "α_cc = 1.0 and γ_c = 1.5 for the limit at the column face."),
        limitations=(
            SCOPE,
            "The strength is without punching stirrups.",
            "For a round column enter a square column that fits inside the circle, on the safe side.",
            "A perimeter that would leave the footing is not checked: there one-way shear decides.",
            "Moments in both directions at once are not covered.",
        ),
        sources=(
            en1992(
                "6.2.1(8), 6.2.2, 6.4.2, 6.4.3 and 6.4.4, expressions (6.2), (6.3N), (6.38) to (6.41), (6.47) to (6.51) and (6.53)",
                "Punching of column bases and shear.",
            ),
        ),
        related=(
            "mechanical/C-4302",
            "mechanical/C-4303",
            "mechanical/C-1407",
            "mechanical/C-4202",
        ),
        formula=_formula,
    )
)
