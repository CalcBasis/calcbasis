"""mechanical/R-2803 — Bars and dense stirrups at the ends of a frame beam (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    GRADES,
    SCOPE,
    STEEL,
    STIRRUP_STEEL,
    gb50010,
    gb55008,
    stirrup_strength,
    stress_block,
)

CALC_ID = "mechanical/R-2803"
# least steel in percent and factor of f_t/f_y at the supports, times the height, bar diameters, spacing, diameter, factor of f_t/f_yv, distance of the legs
RULES = {
    "one": (0.40, 80.0, 2.0, 6.0, 100.0, 10.0, 0.30, 200.0),
    "two": (0.30, 65.0, 1.5, 8.0, 100.0, 8.0, 0.28, 250.0),
    "three": (0.25, 55.0, 1.5, 8.0, 150.0, 8.0, 0.26, 250.0),
    "four": (0.25, 55.0, 1.5, 8.0, 150.0, 6.0, 0.26, 300.0),
}
DEPTH = {"one": 0.25, "two": 0.35, "three": 0.35}
BOTTOM = {"one": 0.5, "two": 0.3, "three": 0.3}


def _formula(v, ctx):
    if v["effective_depth"] >= v["height"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    grade, b, h, h0 = v["seismic_grade"], v["width"], v["height"], v["effective_depth"]
    fc, ft, _ = CONCRETE[v["concrete"]]
    fy, fyv = STEEL[v["steel"]][1], stirrup_strength(v["stirrup_steel"])
    top, bottom, thin, d = v["top_steel"], v["bottom_steel"], v["bar_diameter"], v["stirrup_diameter"]
    percent, times, long, bars, close, small, amount, apart = RULES[grade]
    depth = max(fy * (top - bottom) / (stress_block(v["concrete"])[0] * fc * b * h0), 0.0)
    ratio = 100.0 * top / (b * h0)
    least = max(percent, times * ft / fy) / 100.0 * b * h
    loose = d > 12.0 and v["legs"] >= 4.0 and v["leg_distance"] is not None and v["leg_distance"] <= 150.0
    if loose and grade in ("one", "two"):
        close = 150.0
    spacing = min(h / 4.0, bars * thin, close)
    if loose and grade in ("one", "two"):
        spacing = close
    small += 2.0 if ratio > 2.0 else 0.0
    gap = max(apart, 20.0 * d) if grade != "four" else apart
    gap = min(gap, 300.0)
    area = v["legs"] * math.pi * d**2 / 4.0
    share = amount * ft / fyv
    result = {
        "depth_ratio": depth,
        "top_ratio": ratio,
        "least_top_steel": least,
        "bottom_share": bottom / top,
        "dense_length": max(long * h, 500.0),
        "largest_spacing": spacing,
        "least_diameter": small,
        "largest_leg_distance": gap,
        "outer_spacing": min(2.0 * min(v["spacing"], spacing), area / (share * b)),
        "stirrup_ratio": 100.0 * area / (b * v["spacing"]),
        "least_stirrup_ratio": 100.0 * share,
        "through_steel": max(2.0 * math.pi * 14.0**2 / 4.0, max(top, bottom) / 4.0)
        if grade in ("one", "two")
        else 2.0 * math.pi * 12.0**2 / 4.0,
    }
    if grade in DEPTH:
        result.update({"depth_limit": DEPTH[grade], "least_bottom_share": BOTTOM[grade]})
        if depth > DEPTH[grade] * (1.0 + 1e-9):
            ctx.warn(
                "too_deep",
                f"The compressed depth is {depth:.3g} of the effective depth, above {DEPTH[grade]:g}. Add bars at the bottom or use a larger section.",
            )
        if bottom < BOTTOM[grade] * top * (1.0 - 1e-9):
            ctx.warn("weak_bottom", f"The bottom needs at least {BOTTOM[grade]:g} of the bars at the top.")
    if top < least * (1.0 - 1e-9):
        ctx.warn("too_little_steel", f"The top needs at least {least:.4g} mm² of bars.")
    if ratio > 2.5 * (1.0 + 1e-9):
        ctx.warn("too_much_steel", "The code advises against more than 2.5 % of bars at the end of a beam.")
    if d < small * (1.0 - 1e-9):
        ctx.warn("thin_stirrup", f"The stirrups must be at least {small:g} mm thick.")
    if v["spacing"] > spacing * (1.0 + 1e-9):
        ctx.warn("spacing_too_large", f"The dense stirrups may stand at most {spacing:.4g} mm apart.")
    if v["leg_distance"] is not None and v["leg_distance"] > gap * (1.0 + 1e-9):
        ctx.warn("legs_too_far", f"The legs of the stirrups may stand at most {gap:.4g} mm apart across the beam.")
    if area / (b * v["spacing"]) < share * (1.0 - 1e-9):
        ctx.warn("too_few_stirrups", "The stirrups are below the least amount.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bars and dense stirrups at the ends of a frame beam (GB/T 50010)",
        version="1.0.0",
        summary="Check of the ends of a concrete frame beam for an earthquake: compressed depth, least and most bars, bars at the bottom, and length, spacing, diameter and amount of the dense stirrups, to GB 55008, 4.4.8, and GB/T 50010, 11.3.6 to 11.3.9.",
        keywords=(
            "seismic detailing",
            "ductile beam",
            "dense stirrup zone",
            "confinement zone",
            "compression zone depth",
            "minimum reinforcement",
            "箍筋加密区",
            "加密区长度",
            "梁端受压区高度",
            "通长钢筋",
            "抗震构造措施",
            "框架梁配筋率",
            "GB 55008",
            "GB 50010",
        ),
        inputs=(
            GRADES,
            positive("width", "Width of the beam.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_0"
            ),
            CONCRETE_GRADE,
            BARS,
            positive("top_steel", "Bars at the top of the end of the beam.", "mm**2", "A_s"),
            not_negative(
                "bottom_steel", "Bars at the bottom of the end that are anchored in the column.", "mm**2", "A'_s"
            ),
            positive("bar_diameter", "Diameter of the thinnest of these bars.", "mm", "d"),
            STIRRUP_STEEL,
            positive("stirrup_diameter", "Diameter of the stirrups.", "mm", "d_v"),
            positive("spacing", "Spacing of the dense stirrups.", "mm", "s"),
            Param(
                "legs",
                "Number of legs of one set of stirrups across the width.",
                unit="1",
                symbol="n",
                default=2.0,
                default_reason="one closed stirrup",
                hard_min=1.0,
                hard_max=12.0,
            ),
            positive("leg_distance", "Largest distance between two legs across the beam.", "mm", "s_b", False),
        ),
        outputs=(
            Output("dense_length", "Length of the zone with dense stirrups, from the face of the column.", "mm", "l_d"),
            Output("largest_spacing", "Largest spacing in this zone.", "mm", "s_max"),
            Output("least_diameter", "Least diameter of the stirrups.", "mm", "d_min"),
            Output("depth_ratio", "Compressed depth over effective depth.", "1", "ξ"),
            Output("depth_limit", "Its limit. Grade four has none.", "1", "ξ_lim"),
            Output("top_ratio", "Bars at the top over the area of the concrete.", "percent", "ρ"),
            Output("least_top_steel", "Least bars at the top.", "mm**2", "A_min"),
            Output("bottom_share", "Bars at the bottom over those at the top.", "1", "r_b"),
            Output("least_bottom_share", "Least value of this ratio. Grade four has none.", "1", "r_min"),
            Output(
                "through_steel",
                "Bars at the top and at the bottom that run through the whole beam, for each.",
                "mm**2",
                "A_t",
            ),
            Output("largest_leg_distance", "Largest distance of the legs across the beam.", "mm", "s_bm"),
            Output("stirrup_ratio", "Amount of the dense stirrups.", "percent", "ρ_sv"),
            Output("least_stirrup_ratio", "Least amount over the whole length of the beam.", "percent", "ρ_svm"),
            Output("outer_spacing", "Largest spacing outside the dense zone.", "mm", "s_o"),
        ),
        formulas=(
            "ξ = f_y·(A_s − A'_s)/(α_1·f_c·b·h_0); ξ_lim = 0.25 for grade one, 0.35 for two and three",
            "ρ = A_s/(b·h_0) ≤ 2.5 %, A_min = max(p, k·f_t/f_y %)·b·h, (p, k) = (0.40, 80), (0.30, 65), (0.25, 55), (0.25, 55)",
            "r_b = A'_s/A_s, r_min = 0.5 for grade one, 0.3 for two and three",
            "l_d = max(k_h·h, 500 mm), k_h = 2 for grade one, else 1.5",
            "s_max = min(h/4, k_d·d, s_1), k_d = 6 for grade one, else 8, s_1 = 100, 100, 150, 150 mm",
            "d_min = 10, 8, 8, 6 mm; 2 mm more for ρ > 2 %",
            "ρ_svm = k_v·f_t/f_yv, k_v = 0.30, 0.28, 0.26, 0.26; ρ_sv = n·π·d_v²/4/(b·s)",
            "s_o = min(2·min(s, s_max), n·π·d_v²/4/(ρ_svm·b))",
            "s_bm = max(200 mm, 20·d_v), 250 mm for grades two and three, 300 mm at most",
            "A_t = max(2 bars of 14 mm, max(A_s, A'_s)/4) for grades one and two, 2 bars of 12 mm for three and four",
        ),
        assumptions=("The top is in tension at the end of the beam and the bars at the bottom yield in compression.",),
        limitations=(
            SCOPE,
            "GB 55008 replaced 11.3.1 and a part of 11.3.6 of GB/T 50010; its values are used.",
            "In the span the least bars differ from those at the supports.",
            "The first stirrup stands at most 50 mm from the face of the column (11.3.9).",
            "Bars through a middle column have a largest diameter (GB/T 50011, 6.3.4).",
        ),
        sources=(
            gb55008("4.4.8", "Compressed depth, least bars, bottom bars and the dense stirrups."),
            gb50010(
                "11.3.6 to 11.3.9", "Thicker stirrups above 2 %, most bars, through bars, legs and least stirrups."
            ),
        ),
        related=(
            "mechanical/R-2801",
            "mechanical/R-2802",
            "mechanical/R-2004",
        ),
        formula=_formula,
    )
)
