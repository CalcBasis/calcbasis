"""mechanical/C-4203 — Bending steel of a pad footing and its bands (ACI 318-95)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._codes import SCOPE_CODES as SCOPE
from ._codes import YIELD_STRENGTH, aci318, bending_steel, check_range, slab_minimum_steel
from ._gb import positive
from ._pad import CENTRED, WEIGHT, central_band, pad_inputs, read_pad

CALC_ID = "mechanical/C-4203"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("aci318_95", f, fy, CALC_ID)
    pad = read_pad(v, CALC_ID)
    d, h = pad.d, v["height"]
    along_l, along_b = pad.moment_l(), pad.moment_b()
    first_l = bending_steel("aci318_95", f, fy, along_l, pad.width, d, CALC_ID)
    first_b = bending_steel("aci318_95", f, fy, along_b, pad.length, d, CALC_ID)
    least_l = slab_minimum_steel("aci318_95", f, fy, pad.width, d, h)
    least_b = slab_minimum_steel("aci318_95", f, fy, pad.length, d, h)
    steel_l, steel_b = max(first_l, least_l), max(first_b, least_b)
    band = central_band(pad.length, pad.width)
    if first_l < least_l and first_b < least_b:
        ctx.warn("minimum_steel_governs", "The smallest reinforcement decides in both directions, not the moment.")
    return {
        "steel_l": steel_l,
        "steel_b": steel_b,
        "band_steel": band * (steel_b if pad.length >= pad.width else steel_l),
        "band_share": band,
        "band_width": min(pad.length, pad.width) / 1e3,
        "moment_l": along_l / 1e6,
        "moment_b": along_b / 1e6,
        "steel_by_moment_l": first_l,
        "steel_by_moment_b": first_b,
        "minimum_steel_l": least_l,
        "minimum_steel_b": least_b,
        "largest_spacing": min(3.0 * h, 457.2),
        "effective_depth": d,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bending steel of a pad footing and its bands (ACI 318-95)",
        version="1.0.0",
        summary="Moments at the column face, steel in both directions and the part of the short bars that belongs in the band below the column, to ACI 318-95, 15.4.",
        keywords=(
            "pad footing reinforcement",
            "footing moment",
            "band width",
            "short direction bars",
            "ACI 318",
            "独立基础配筋",
            "短边布筋",
            "集中带",
            "基础弯矩",
            "美标基础配筋",
        ),
        inputs=(
            *pad_inputs(),
            positive("concrete_strength", "Specified cylinder strength of the footing concrete.", "MPa", "f_ck"),
            YIELD_STRENGTH,
        ),
        outputs=(
            Output("steel_l", "Steel along the length, on the whole width.", "mm**2", "A_s1"),
            Output("steel_b", "Steel along the width, on the whole length.", "mm**2", "A_s2"),
            Output("band_steel", "Part of the short bars that lies in the band below the column.", "mm**2", "A_sb"),
            Output("band_share", "This part over all short bars.", "1", "γ_s"),
            Output("band_width", "Width of the band, with the column in its middle.", "m", "b_s"),
            Output("moment_l", "Moment at the column face, along the length.", "kN*m", "M_1"),
            Output("moment_b", "Moment at the column face, along the width.", "kN*m", "M_2"),
            Output("steel_by_moment_l", "Steel for the moment along the length.", "mm**2", "A_m1"),
            Output("steel_by_moment_b", "Steel for the moment along the width.", "mm**2", "A_m2"),
            Output("minimum_steel_l", "Smallest steel along the length.", "mm**2", "A_min1"),
            Output("minimum_steel_b", "Smallest steel along the width.", "mm**2", "A_min2"),
            Output("largest_spacing", "Largest spacing of the bars.", "mm", "s_max"),
            Output("effective_depth", "Effective depth.", "mm", "d"),
        ),
        formulas=(
            "q = N/(B·L), q_m = 6·M/(B·L²), l_1 = (L − c_1)/2, l_2 = (B − c_2)/2",
            "M_1 = B·l_1²·(q/2 + q_m/L·(c_1/2 + 2·l_1/3)), M_2 = L·q·l_2²/2",
            "A_m from M = 0.9·A_m·f_yk·(d − x_a/2), x_a = A_m·f_yk/(0.85·f_ck·b), d = h − a_s",
            "A_min = 0.0018·b·h for bars of 414 MPa, 0.0020·b·h for weaker ones",
            "A_s = max(A_m, A_min), s_max = min(3·h, 457 mm)",
            "γ_s = 2/(β + 1), β = long side over short side, A_sb = γ_s·A_s (short bars), b_s = short side",
        ),
        assumptions=(
            CENTRED,
            WEIGHT,
            "The effective depth is the mean of the two layers of bars.",
            "Without compression steel, at most 75 % of the balanced steel.",
        ),
        limitations=(
            SCOPE,
            "The rest of the short bars lies outside the band, half on each side. The long bars are spread evenly.",
            "The bars must reach far enough past the column face, see mechanical/C-4205.",
        ),
        sources=(aci318("7.12.2, 9.3.2, 10.2, 10.3.3, 10.5.4 and 15.4", "Moment and steel in footings."),),
        related=(
            "mechanical/C-4202",
            "mechanical/C-4205",
            "mechanical/C-4201",
            "mechanical/C-1404",
        ),
        formula=_formula,
    )
)
