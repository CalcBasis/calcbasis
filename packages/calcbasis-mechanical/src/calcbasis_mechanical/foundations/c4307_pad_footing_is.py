"""mechanical/C-4307 — Pad footing: bending, shear, punching and column joint (IS 456)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._codes import YIELD_STRENGTH, bending_steel, check_range, is456, slab_minimum_steel, slab_shear_strength
from ._gb import positive
from ._pad import CENTRED, FULL_MOMENT, WEIGHT, central_band, pad_inputs, read_pad

CALC_ID = "mechanical/C-4307"
SCOPE = "Follows IS 456:2000, limit state method. Concrete strengths are cube strengths."


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("is456", f, fy, CALC_ID)
    column = v["column_concrete"]
    if column is None:
        column = f
    check_range("is456", column, None, CALC_ID)
    pad = read_pad(v, CALC_ID)
    d, h = pad.d, v["height"]
    along_l, along_b = pad.moment_l(), pad.moment_b()
    first_l = bending_steel("is456", f, fy, along_l, pad.width, d, CALC_ID)
    first_b = bending_steel("is456", f, fy, along_b, pad.length, d, CALC_ID)
    least_l = slab_minimum_steel("is456", f, fy, pad.width, d, h)
    least_b = slab_minimum_steel("is456", f, fy, pad.length, d, h)
    steel_l, steel_b = max(first_l, least_l), max(first_b, least_b)
    tau_l = slab_shear_strength("is456", f, 100.0 * steel_l / (pad.width * d), d, h)[0]
    tau_b = slab_shear_strength("is456", f, 100.0 * steel_b / (pad.length * d), d, h)[0]
    stress, around, force, by_shear, _ = pad.eccentric_shear()
    strength = min(0.5 + min(pad.c1, pad.c2) / max(pad.c1, pad.c2), 1.0) * 0.25 * math.sqrt(f)
    uses = {
        "one_way_utilization_l": 100.0 * pad.shear_l(d) / (pad.width * d * tau_l),
        "one_way_utilization_b": 100.0 * pad.shear_b(d) / (pad.length * d * tau_b),
        "punching_utilization": 100.0 * stress / strength,
    }
    top = max(uses.values())
    if top > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "shear_too_high",
            f"The shear uses {top:.4g} % of the strength without stirrups: make the footing thicker or add bending steel.",
        )
    area = pad.c1 * pad.c2
    reach = min(pad.out_l, pad.out_b, 2.0 * h)
    gain = min(math.sqrt((pad.c1 + 2.0 * reach) * (pad.c2 + 2.0 * reach) / area), 2.0)
    bearing = 0.45 * min(column, gain * f) * area
    rest = max(pad.load - bearing, 0.0)
    if rest > 0.0:
        ctx.warn(
            "dowels_carry_load",
            f"The concrete carries {bearing / 1e3:.4g} kN, so dowels or column bars must carry {rest / 1e3:.4g} kN.",
        )
    if h > 1000.0 * (1.0 + 1e-9):
        ctx.warn(
            "thick_footing",
            "Above 1 m of height each face needs at least 360 mm² of steel per metre in each direction (34.5.2).",
        )
    if h < 150.0 * (1.0 - 1e-9):
        ctx.warn("too_thin", "The edge of a footing on soil must be at least 150 mm thick (34.1.2).")
    band = central_band(pad.length, pad.width)
    return {
        "utilization": top,
        "steel_l": steel_l,
        "steel_b": steel_b,
        "band_steel": band * (steel_b if pad.length >= pad.width else steel_l),
        "band_share": band,
        **uses,
        "dowel_area": max(rest / (0.67 * fy), 0.005 * area),
        "excess_load": rest / 1e3,
        "bearing_capacity": bearing / 1e3,
        "bearing_gain": gain,
        "moment_l": along_l / 1e6,
        "moment_b": along_b / 1e6,
        "steel_by_moment_l": first_l,
        "steel_by_moment_b": first_b,
        "minimum_steel_l": least_l,
        "minimum_steel_b": least_b,
        "one_way_strength_l": tau_l,
        "one_way_strength_b": tau_b,
        "punching_force": force / 1e3,
        "punching_perimeter": around,
        "punching_stress": stress,
        "punching_strength": strength,
        "moment_share": by_shear,
        "effective_depth": d,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pad footing: bending, shear, punching and column joint (IS 456)",
        version="1.0.0",
        summary="Steel in both directions with the central band, one-way shear, punching and the bearing below the column with its dowels, to IS 456:2000, clause 34.",
        keywords=(
            "pad footing",
            "isolated footing",
            "IS 456",
            "two-way shear",
            "dowels",
            "central band",
            "footing reinforcement",
            "印度标准基础",
            "独立基础",
            "双向剪",
            "柱脚传力",
            "基础配筋",
        ),
        inputs=(
            *pad_inputs(),
            positive("concrete_strength", "Characteristic cube strength of the concrete.", "MPa", "f_ck"),
            YIELD_STRENGTH,
            positive(
                "column_concrete",
                "Characteristic cube strength of the column concrete. Without it, the same as the footing.",
                "MPa",
                "f_cc",
                False,
            ),
        ),
        outputs=(
            Output("utilization", "Largest of the shear checks.", "percent", "η"),
            Output("steel_l", "Steel along the length, on the whole width.", "mm**2", "A_s1"),
            Output("steel_b", "Steel along the width, on the whole length.", "mm**2", "A_s2"),
            Output("band_steel", "Part of the short bars that lies in the band below the column.", "mm**2", "A_sb"),
            Output("band_share", "This part over all short bars.", "1", "γ_s"),
            Output("one_way_utilization_l", "One-way shear at d from the column, along the length.", "percent", "η_1"),
            Output("one_way_utilization_b", "The same along the width.", "percent", "η_2"),
            Output("punching_utilization", "Two-way shear at d/2 from the column.", "percent", "η_p"),
            Output("dowel_area", "Dowels or column bars that go on into the footing.", "mm**2", "A_d"),
            Output("excess_load", "Load above the bearing capacity.", "kN", "N_d"),
            Output("bearing_capacity", "Bearing capacity below the column.", "kN", "N_b"),
            Output("bearing_gain", "Gain from the larger footing, at most 2.", "1", "k_b"),
            Output("moment_l", "Moment at the column face, along the length.", "kN*m", "M_1"),
            Output("moment_b", "Moment at the column face, along the width.", "kN*m", "M_2"),
            Output("steel_by_moment_l", "Steel for the moment along the length.", "mm**2", "A_m1"),
            Output("steel_by_moment_b", "Steel for the moment along the width.", "mm**2", "A_m2"),
            Output("minimum_steel_l", "Smallest steel along the length.", "mm**2", "A_min1"),
            Output("minimum_steel_b", "Smallest steel along the width.", "mm**2", "A_min2"),
            Output("one_way_strength_l", "τ_c with the steel along the length.", "MPa", "τ_c1"),
            Output("one_way_strength_b", "τ_c with the steel along the width.", "MPa", "τ_c2"),
            Output("punching_force", "Load that the perimeter carries.", "kN", "V"),
            Output("punching_perimeter", "Perimeter at d/2 from the column.", "mm", "b_0"),
            Output("punching_stress", "Two-way shear stress, with the moment.", "MPa", "τ_v"),
            Output("punching_strength", "Two-way shear strength.", "MPa", "τ_p"),
            Output("moment_share", "Part of the moment that goes over in shear.", "1", "γ_v"),
            Output("effective_depth", "Mean effective depth.", "mm", "d"),
        ),
        formulas=(
            "q = N/(B·L), q_m = 6·M/(B·L²), l_1 = (L − c_1)/2, l_2 = (B − c_2)/2",
            "M_1 = B·l_1²·(q/2 + q_m/L·(c_1/2 + 2·l_1/3)), M_2 = L·q·l_2²/2",
            "M = 0.87·f_yk·A_m·(d − 0.42·x), 0.36·f_ck·b·x = 0.87·f_yk·A_m, A_s = max(A_m, A_min)",
            "A_min = 0.0012·b·h, plain bars 0.0015·b·h, γ_s = 2/(β + 1), A_sb = γ_s·A_s (short)",
            "η_1, η_2 = shear force at d from the column over τ_c1·B·d, τ_c2·L·d",
            "b_0 = 2·(c_1 + c_2 + 2·d), V = N − q·(c_1 + d)·(c_2 + d)",
            "τ_v = V/(b_0·d) + γ_v·M·(c_1 + d)/(2·J), γ_v = 1 − 1/(1 + 2/3·√((c_1 + d)/(c_2 + d)))",
            "τ_p = min(0.5 + c_min/c_max, 1)·0.25·√f_ck",
            "N_b = 0.45·c_1·c_2·min(f_cc, k_b·f_ck), k_b = √(A_1/(c_1·c_2)) ≤ 2",
            "A_d = max((N − N_b)/(0.67·f_yk), 0.005·c_1·c_2)",
        ),
        assumptions=(
            CENTRED,
            WEIGHT,
            FULL_MOMENT,
            "The shear strengths use exactly the steel A_s1 and A_s2.",
            "Dowels carry compression with 0.67·f_yk, as the bars of a column (39.3).",
        ),
        limitations=(
            SCOPE,
            "For a round or eight-sided column enter the square that fits inside it (34.2.2).",
            "The bars need their development length beyond the column face, see mechanical/C-1412.",
            "At least four bars must cross the joint between column and footing (34.4.3).",
        ),
        sources=(is456("26.5.2.1, 31.3.3, 31.6, 34, 38.1, 39.3 and 40.2", "Design of footings."),),
        related=(
            "mechanical/C-1405",
            "mechanical/C-1407",
            "mechanical/C-1409",
            "mechanical/C-4306",
            "mechanical/C-2304",
        ),
        formula=_formula,
    )
)
