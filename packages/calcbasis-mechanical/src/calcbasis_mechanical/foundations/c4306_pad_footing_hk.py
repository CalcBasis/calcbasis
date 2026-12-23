"""mechanical/C-4306 — Pad footing: bending, shear and punching (Hong Kong code)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._codes import YIELD_STRENGTH, bending_steel, check_range, hk_concrete, slab_minimum_steel, slab_shear_strength
from ._gb import positive
from ._pad import CENTRED, WEIGHT, pad_inputs, read_pad, worst

CALC_ID = "mechanical/C-4306"
SCOPE = "Follows the Hong Kong code of 2013 (2020 edition). Concrete strengths are cube strengths."


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("hk2013", f, fy, CALC_ID)
    pad = read_pad(v, CALC_ID)
    d, h = pad.d, v["height"]
    along_l, along_b = pad.moment_l(), pad.moment_b()
    first_l = bending_steel("hk2013", f, fy, along_l, pad.width, d, CALC_ID)
    first_b = bending_steel("hk2013", f, fy, along_b, pad.length, d, CALC_ID)
    least_l = slab_minimum_steel("hk2013", f, fy, pad.width, d, h)
    least_b = slab_minimum_steel("hk2013", f, fy, pad.length, d, h)
    steel_l, steel_b = max(first_l, least_l), max(first_b, least_b)
    vc_l = slab_shear_strength("hk2013", f, 100.0 * steel_l / (pad.width * d), d)[0]
    vc_b = slab_shear_strength("hk2013", f, 100.0 * steel_b / (pad.length * d), d)[0]
    use_l, place_l = worst(lambda a: pad.shear_l(a) / (pad.width * d * vc_l * max(2.0 * d / a, 1.0)), pad.out_l)
    use_b, place_b = worst(lambda a: pad.shear_b(a) / (pad.length * d * vc_b * max(2.0 * d / a, 1.0)), pad.out_b)
    away = min(1.5 * d, pad.out_l, pad.out_b)
    force = pad.inside(away)
    around = 2.0 * (pad.c1 + pad.c2) + 8.0 * away
    effective = force + 1.5 * pad.moment / (pad.c2 + 2.0 * away)
    stress = effective / (around * d)
    strength = (vc_l + vc_b) / 2.0 * 1.5 * d / away
    face = (pad.load + 1.5 * pad.moment / pad.c2) / (2.0 * (pad.c1 + pad.c2) * d)
    most = min(0.8 * math.sqrt(f), 7.0)
    uses = {
        "one_way_utilization_l": 100.0 * use_l,
        "one_way_utilization_b": 100.0 * use_b,
        "punching_utilization": 100.0 * stress / strength,
        "column_utilization": 100.0 * face / most,
    }
    top = max(uses.values())
    if top > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "shear_too_high",
            f"The shear uses {top:.4g} % of the strength without stirrups: make the footing thicker or add bending steel.",
        )
    band_l = pad.width / 2.0 > 0.75 * pad.c2 + 2.25 * d
    band_b = pad.length / 2.0 > 0.75 * pad.c1 + 2.25 * d
    if band_l or band_b:
        ctx.warn(
            "concentrate_bars", "Put two thirds of the bars marked with band 1 within 1.5·d of the column on each side."
        )
    return {
        "utilization": top,
        "steel_l": steel_l,
        "steel_b": steel_b,
        **uses,
        "band_l": 1.0 if band_l else 0.0,
        "band_b": 1.0 if band_b else 0.0,
        "moment_l": along_l / 1e6,
        "moment_b": along_b / 1e6,
        "steel_by_moment_l": first_l,
        "steel_by_moment_b": first_b,
        "minimum_steel_l": least_l,
        "minimum_steel_b": least_b,
        "one_way_strength_l": vc_l,
        "one_way_strength_b": vc_b,
        "one_way_place_l": place_l,
        "one_way_place_b": place_b,
        "effective_force": effective / 1e3,
        "punching_perimeter": around,
        "punching_stress": stress,
        "punching_strength": strength,
        "column_stress": face,
        "column_strength": most,
        "effective_depth": d,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pad footing: bending, shear and punching (Hong Kong code)",
        version="1.0.0",
        summary="Steel in both directions, its spread below the column, one-way shear and punching of a pad footing without stirrups, to the Hong Kong concrete code of 2013, 6.7.2.",
        keywords=(
            "pad footing",
            "isolated footing",
            "Hong Kong concrete code",
            "punching shear",
            "footing reinforcement",
            "香港混凝土守则",
            "独立基础",
            "香港基础",
            "冲切",
            "基础配筋",
        ),
        inputs=(
            *pad_inputs(),
            positive("concrete_strength", "Characteristic cube strength of the concrete.", "MPa", "f_ck"),
            YIELD_STRENGTH,
        ),
        outputs=(
            Output("utilization", "Largest of the shear checks.", "percent", "η"),
            Output("steel_l", "Steel along the length, on the whole width.", "mm**2", "A_s1"),
            Output("steel_b", "Steel along the width, on the whole length.", "mm**2", "A_s2"),
            Output("one_way_utilization_l", "One-way shear along the length, at its worst place.", "percent", "η_1"),
            Output("one_way_utilization_b", "The same along the width.", "percent", "η_2"),
            Output("punching_utilization", "Punching on the perimeter at 1.5d.", "percent", "η_p"),
            Output("column_utilization", "Shear stress at the column face over its limit.", "percent", "η_0"),
            Output(
                "band_l",
                "1: two thirds of the bars along the length belong near the column. 0: spread evenly.",
                "1",
                "m_1",
            ),
            Output("band_b", "The same for the bars along the width.", "1", "m_2"),
            Output("moment_l", "Moment at the column face, along the length.", "kN*m", "M_1"),
            Output("moment_b", "Moment at the column face, along the width.", "kN*m", "M_2"),
            Output("steel_by_moment_l", "Steel for the moment along the length.", "mm**2", "A_m1"),
            Output("steel_by_moment_b", "Steel for the moment along the width.", "mm**2", "A_m2"),
            Output("minimum_steel_l", "Smallest steel along the length.", "mm**2", "A_min1"),
            Output("minimum_steel_b", "Smallest steel along the width.", "mm**2", "A_min2"),
            Output("one_way_strength_l", "v_c with the steel along the length.", "MPa", "v_c1"),
            Output("one_way_strength_b", "v_c with the steel along the width.", "MPa", "v_c2"),
            Output("one_way_place_l", "Worst section, from the column face, along the length.", "mm", "a_1"),
            Output("one_way_place_b", "The same along the width.", "mm", "a_2"),
            Output("effective_force", "Punching force with the allowance for the moment.", "kN", "V_eff"),
            Output("punching_perimeter", "Length of the perimeter.", "mm", "u"),
            Output("punching_stress", "Shear stress on the perimeter.", "MPa", "v"),
            Output("punching_strength", "Strength on the perimeter.", "MPa", "v_c"),
            Output("column_stress", "Shear stress at the column face.", "MPa", "v_0"),
            Output("column_strength", "Limit at the column face.", "MPa", "v_max"),
            Output("effective_depth", "Mean effective depth.", "mm", "d"),
        ),
        formulas=(
            "q = N/(B·L), q_m = 6·M/(B·L²), l_1 = (L − c_1)/2, l_2 = (B − c_2)/2",
            "M_1 = B·l_1²·(q/2 + q_m/L·(c_1/2 + 2·l_1/3)), M_2 = L·q·l_2²/2",
            "A_m = M/(0.87·f_yk·z), z ≤ 0.95·d, A_s = max(A_m, A_min)",
            "v_c1, v_c2 = 0.79·(100·A_s/(b·d))^(1/3)·(400/d)^(1/4)/1.25·(f_ck/25)^(1/3)",
            "η_1 = largest V(a)/(B·d·v_c1), v_c1 times 2·d/a for a < 2·d",
            "u = 2·(c_1 + c_2) + 12·d, V = N − q·(c_1 + 3·d)·(c_2 + 3·d)",
            "V_eff = V + 1.5·M/(c_2 + 3·d), v = V_eff/(u·d), v_c = (v_c1 + v_c2)/2",
            "v_0 = (N + 1.5·M/c_2)/(2·(c_1 + c_2)·d), v_max = min(0.8·√f_ck, 7)",
            "m = 1 if half the footing is above 3·c/4 + 9·d/4",
        ),
        assumptions=(
            CENTRED,
            WEIGHT,
            "The shear strengths use exactly the steel A_s1 and A_s2.",
            "The effective depth is the mean of the two layers of bars.",
        ),
        limitations=(
            SCOPE,
            "If the footing ends before 1.5·d, the perimeter lies at its nearest edge and v_c rises by 1.5·d/a.",
            "Bars need their full anchorage beyond the section, see mechanical/C-1412.",
            "For a round column enter a square of the same area for bending. The perimeter for punching stays rectangular.",
        ),
        sources=(
            hk_concrete(
                "6.1.2.5(g), 6.1.3.5, 6.1.5.6, 6.1.5.7, 6.7.1, 6.7.2 and 9.3.1.1, Tables 6.3 and 9.1",
                "Design of pad footings.",
            ),
        ),
        related=(
            "mechanical/C-1405",
            "mechanical/C-1407",
            "mechanical/C-4301",
            "mechanical/C-4307",
        ),
        formula=_formula,
    )
)
