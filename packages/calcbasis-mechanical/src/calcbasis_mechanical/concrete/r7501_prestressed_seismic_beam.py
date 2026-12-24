"""mechanical/R-7501 — Ends of a prestressed frame beam in an earthquake (JGJ/T 140)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, not_negative, positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    GRADES,
    STEEL,
    stress_block,
)

CALC_ID = "mechanical/R-7501"

jgj140 = _read(
    "JGJ/T 140-2019, Standard for seismic design of prestressed concrete structures",
    _MOHURD,
    2019,
    _LIBRARY + "0fa5a7655f.html",
)


def _formula(v, ctx):
    b, h = v["width"], v["height"]
    fc = stress_block(v["concrete"])[0] * CONCRETE[v["concrete"]][0]
    fy = STEEL[v["steel"]][1]
    order = ("one", "two", "three", "four").index(v["seismic_grade"])
    fiber = v["tendon"] == "unbonded_fiber"
    if fiber and order == 0:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: fibre tendons are not allowed for grade one.", hint="Use steel tendons."
        )
    if v["tendon"] == "unbonded_steel" and order == 0:
        ctx.warn("unbonded_grade_one", "Clause 3.1.5 lets unbonded tendons in frame beams only for grades two to four.")
    tendons, bars, bottom = v["tendon_stress"] * v["tendon_area"], fy * v["bar_area"], v["bottom_bar_area"]
    level, bar_level = h - v["tendon_edge"], h - v["bar_edge"]
    if min(level, bar_level) <= h / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the top steel must lie in the upper half of the beam.",
            hint="tendon_edge and bar_edge are measured from the top.",
        )
    share = tendons * level / (tendons * level + bars * bar_level)
    share_limit = 0.50 if fiber else (0.75 if order == 0 else 0.80)
    depth = (tendons * level + bars * bar_level) / (tendons + bars)
    x = max(tendons + bars - fy * bottom, 0.0) / (fc * b)
    ratio = (tendons / fy + v["bar_area"]) / (b * depth)
    least = 0.0025 * b * h
    if order < 3:
        least = max(least, (0.5 if order == 0 else 0.3) * (1.0 + tendons / bars) * v["bar_area"])
    result = {
        "strength_ratio": share,
        "strength_ratio_limit": share_limit,
        "relative_depth": x / depth,
        "pressed_depth": x,
        "steel_ratio": 100.0 * ratio,
        "least_bottom_bars": least,
        "bottom_utilization": 100.0 * least / bottom,
        "effective_depth": depth,
        "slenderness": h / b,
    }
    if share > share_limit * (1.0 + 1e-9):
        ctx.warn("too_much_prestress", "The tendons carry too much of the strength. Use more plain bars.")
    if order < 3:
        limit = 0.25 if order == 0 else 0.35
        result["depth_limit"] = limit
        if x > limit * depth * (1.0 + 1e-9):
            ctx.warn(
                "pressed_zone_too_deep",
                "The pressed zone is too deep for a ductile beam end. Use more bottom bars or a larger section.",
            )
    if ratio > 0.0275 * (1.0 + 1e-9):
        ctx.warn("too_much_steel", "The steel ratio is above 2.75 %, which is not allowed.")
    elif ratio > 0.025 * (1.0 + 1e-9):
        ctx.warn(
            "much_steel", "The steel ratio is above 2.5 %. The bottom bars must then be at least half of the top steel."
        )
        half = 0.5 * (tendons / fy + v["bar_area"])
        result["least_bottom_bars"] = max(least, half)
        result["bottom_utilization"] = 100.0 * max(least, half) / bottom
    if bottom < result["least_bottom_bars"] * (1.0 - 1e-9):
        ctx.warn(
            "too_few_bottom_bars", f"The beam end needs {result['least_bottom_bars']:.4g} mm² of bars at the bottom."
        )
    if b < 250.0 or h > 4.0 * b * (1.0 + 1e-9):
        ctx.warn(
            "slender_section", "The beam should be at least 250 mm wide and at most four times as high as wide (4.2.1)."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ends of a prestressed frame beam in an earthquake (JGJ/T 140)",
        version="1.0.0",
        summary="Checks the end of a prestressed frame beam for earthquakes: the share of the tendons in the strength, the depth of the pressed zone, the ratio of the steel and the least bars at the bottom, to JGJ/T 140, 4.2.",
        keywords=(
            "prestressed frame beam",
            "seismic design",
            "prestress strength ratio",
            "pressed zone",
            "ductility",
            "bottom bars",
            "预应力框架梁",
            "抗震",
            "预应力强度比",
            "受压区高度",
            "梁端底筋",
            "JGJ/T 140",
        ),
        inputs=(
            GRADES,
            Param(
                "tendon",
                "Kind of the tendons.",
                kind="choice",
                choices=("bonded_steel", "unbonded_steel", "unbonded_fiber"),
                default="bonded_steel",
                default_reason="the usual tendon of a frame beam",
            ),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            CONCRETE_GRADE,
            BARS,
            positive("tendon_area", "Area of the tendons at the top of the beam end.", "mm**2", "A_p"),
            not_negative("tendon_edge", "From the centre of the tendons to the top.", "mm", "a_p"),
            positive(
                "tendon_stress",
                "Design strength of the tendons f_py, or the design stress of unbonded tendons (mechanical/R-7102).",
                "MPa",
                "f_py",
            ),
            positive("bar_area", "Area of the plain bars at the top.", "mm**2", "A_s"),
            not_negative("bar_edge", "From the centre of these bars to the top.", "mm", "a_s"),
            positive("bottom_bar_area", "Area of the plain bars at the bottom of the beam end.", "mm**2", "A'_s"),
        ),
        outputs=(
            Output("strength_ratio", "Share of the tendons in the strength.", "1", "λ"),
            Output("strength_ratio_limit", "Largest value of this share.", "1", "λ_max"),
            Output("relative_depth", "Depth of the pressed zone over the effective depth.", "1", "ξ"),
            Output("depth_limit", "Largest value of this ratio. None for grade four.", "1", "ξ_max"),
            Output("pressed_depth", "Depth of the pressed zone with the bottom bars.", "mm", "x"),
            Output("steel_ratio", "Steel ratio, with the tendons turned into plain bars.", "percent", "ρ"),
            Output("least_bottom_bars", "Smallest area of the bars at the bottom.", "mm**2", "A'_smin"),
            Output("bottom_utilization", "Smallest area over the given area.", "percent", "η_b"),
            Output("effective_depth", "From the bottom to the centre of the top steel.", "mm", "h_0"),
            Output("slenderness", "Height over width of the beam.", "1", "r_h"),
        ),
        formulas=(
            "λ = f_py·A_p·h_p/(f_py·A_p·h_p + f_y·A_s·h_s), h_p = h − a_p, h_s = h − a_s",
            "λ ≤ 0.75 for grade one, 0.80 for grades two to four, 0.50 for unbonded fibre tendons",
            "x = (f_y·A_s + f_py·A_p − f'_y·A'_s)/(α_1·f_c·b), ξ = x/h_0",
            "ξ ≤ 0.25 for grade one, 0.35 for grades two and three",
            "ρ = (f_py·A_p/f_y + A_s)/(b·h_0) ≤ 2.5 %, at most 2.75 %",
            "A'_smin = k·(1 + f_py·A_p/(f_y·A_s))·A_s, k = 0.5 for grade one, 0.3 for grades two and three",
            "A'_smin ≥ 0.0025·b·h; if ρ > 2.5 %: A'_smin ≥ 0.5·(f_py·A_p/f_y + A_s)",
        ),
        assumptions=(
            "The beam end is a rectangle: the flange is on the pulled side.",
            "The bottom bars reach their strength in compression.",
            "The 0.25 % of 4.2.4 is taken of the whole section b·h.",
        ),
        limitations=(
            "Follows JGJ/T 140-2019. No newer edition was found in December 2026; check before use.",
            "The strength for the moment and the shear force needs its own check.",
            "The bottom bars must also carry any moment that pulls the bottom of the beam end.",
            "Unbonded tendons in frames need one more condition: plain bars for half of the moment, tendons only for sag and cracks, or walls that take half of the overturning moment (3.1.5).",
        ),
        sources=(
            jgj140("4.2.1 to 4.2.4", "Section, pressed zone, share of the tendons and bottom bars."),
            jgj140("3.1.9", "Share of the tendons in the strength."),
        ),
        related=(
            "mechanical/R-7101",
            "mechanical/R-2803",
            "mechanical/R-7102",
        ),
        formula=_formula,
    )
)
