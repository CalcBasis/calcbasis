"""mechanical/R-2807 — Ductile beam: size, bars, links and capacity shear (IS 13920)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    BAR_STRENGTH,
    CUBE_STRENGTH,
    SCOPE_IS,
    is456,
    is13920,
    is_shear_limit,
)

CALC_ID = "mechanical/R-2807"


def _formula(v, ctx):
    f, fy, b, h, d = v["concrete_strength"], v["yield_strength"], v["width"], v["height"], v["effective_depth"]
    if f < 20.0 * (1.0 - 1e-9) or f > 55.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the concrete must be M20 to M55.",
            hint="IS 13920 asks for at least M20, and for M25 in tall buildings of zones III, IV and V.",
        )
    if not 250.0 * (1.0 - 1e-9) <= fy <= 550.0 * (1.0 + 1e-9):
        raise CalcError("out_of_scope", f"{CALC_ID}: the bars must be Fe 250 to Fe 550.", hint="See IS 13920, 5.3.1.")
    if d >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="It ends at the centre of the tension bars.",
        )
    if v["axial_force"] * 1e3 > 0.08 * f * b * h * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial stress is above 0.08 f_ck, so this member is a column.",
            hint="See mechanical/R-4706.",
        )
    span = v["clear_span"]
    own = v["load"] * span / 2.0
    right = 1.4 * (v["bottom_strength_1"] + v["top_strength_2"]) / span
    left = 1.4 * (v["top_strength_1"] + v["bottom_strength_2"]) / span
    ends = (max(abs(own + left), abs(own - right)), max(abs(own + right), abs(own - left)))
    design = max(*ends, v["analysis_shear"])
    stress, top = design * 1e3 / (b * d), is_shear_limit(f)
    grip = 0.87 * min(v["link_strength"], 415.0)
    dense = min(d / 4.0, 8.0 * v["bar_diameter"], 100.0)
    least, most = 0.24 * math.sqrt(f) / fy * b * d, 0.025 * b * d
    result = {
        "hinge_shear_1": ends[0],
        "hinge_shear_2": ends[1],
        "gravity_shear": own,
        "design_shear": design,
        "shear_stress": stress,
        "stress_limit": top,
        "needed_links": design * 1e6 / (grip * d),
        "dense_spacing": dense,
        "dense_length": 2.0 * d,
        "other_spacing": d / 2.0,
        "minimum_steel": least,
        "maximum_steel": most,
    }
    if stress > top * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The shear stress is above the largest one of IS 456, whatever the links. Use a larger section.",
        )
    legs = v["link_area"]
    if legs is not None:
        by_shear = grip * legs * d / (design * 1e3)
        result["shear_spacing"] = by_shear
        result["end_spacing"] = min(by_shear, dense)
    if b < 200.0 * (1.0 - 1e-9):
        ctx.warn("beam_too_narrow", "The beam must be at least 200 mm wide.")
    if b / h <= 0.3 * (1.0 + 1e-9):
        ctx.warn("beam_too_slim", "The width should be more than 0.3 of the depth.")
    if h > span * 1e3 / 4.0 * (1.0 + 1e-9):
        ctx.warn("beam_too_deep", "The depth must not be above a quarter of the clear span.")
    if v["bar_diameter"] < 12.0 * (1.0 - 1e-9):
        ctx.warn("bars_too_thin", "Each face needs at least two bars of 12 mm along the whole beam.")
    upper, lower = v["top_steel"], v["bottom_steel"]
    if upper is not None and max(upper, lower or 0.0) > most * (1.0 + 1e-9):
        ctx.warn("steel_above_maximum", "The steel of one face is above 2.5 % of the section.")
    if upper is not None and upper < least * (1.0 - 1e-9):
        ctx.warn("top_steel_below_minimum", "The top bars at the column are below the smallest amount.")
    if upper is not None:
        result["least_bottom_steel"] = max(upper / 2.0, least)
        result["least_steel_along"] = max(upper / 4.0, least)
        if lower is not None and lower < result["least_bottom_steel"] * (1.0 - 1e-9):
            ctx.warn(
                "bottom_steel_too_small",
                "The bottom bars at the column are below half of the top bars or below the smallest amount.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ductile beam: size, bars, links and capacity shear (IS 13920)",
        version="1.0.0",
        summary="Limits for the size and the long bars of a beam against earthquakes, its shear force from plastic hinges and the links for it, to IS 13920:2016, clause 6.",
        keywords=(
            "ductile detailing",
            "capacity design",
            "plastic hinge",
            "seismic beam",
            "special moment resisting frame",
            "SMRF",
            "links",
            "IS 13920",
            "印度抗震规范",
            "延性梁",
            "能力设计剪力",
            "箍筋加密区",
        ),
        inputs=(
            positive("width", "Width of the beam.", "mm", "b"),
            positive("height", "Whole depth of the beam.", "mm", "D"),
            positive("effective_depth", "Effective depth of the beam.", "mm", "d"),
            positive("clear_span", "Clear span between the columns.", "m", "L"),
            not_negative("load", "Even load of the seismic case, 1.2·(dead + live).", "kN/m", "w"),
            positive("top_strength_1", "Moment strength at end 1 with tension at the top, to IS 456.", "kN*m", "M_h1"),
            positive("bottom_strength_1", "Moment strength at end 1 with tension at the bottom.", "kN*m", "M_s1"),
            positive("top_strength_2", "Moment strength at end 2 with tension at the top.", "kN*m", "M_h2"),
            positive("bottom_strength_2", "Moment strength at end 2 with tension at the bottom.", "kN*m", "M_s2"),
            zero(
                "analysis_shear",
                "Largest design shear force of the analysis.",
                "kN",
                "V_a",
                "the plastic hinges govern",
            ),
            positive("bar_diameter", "Diameter of the thinnest long bar.", "mm", "d_b"),
            positive(
                "top_steel",
                "Top bars at the face of the column, the larger one of the two ends.",
                "mm**2",
                "A_t",
                False,
            ),
            positive("bottom_steel", "Bottom bars at the face of the column.", "mm**2", "A_b", False),
            positive("link_area", "Area of all vertical legs of one link, to get its spacing.", "mm**2", "A_sv", False),
            CUBE_STRENGTH,
            BAR_STRENGTH,
            Param(
                "link_strength",
                "Characteristic yield strength of the links. At most 415 MPa counts.",
                unit="MPa",
                symbol="f_yv",
                default=415.0,
                default_reason="Fe 415, the most that counts",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            zero("axial_force", "Design axial force in compression.", "kN", "P_u", "no axial force"),
        ),
        outputs=(
            Output("design_shear", "Shear force to design the links for.", "kN", "V_u"),
            Output("hinge_shear_1", "Largest shear force at end 1 when hinges form.", "kN", "V_1"),
            Output("hinge_shear_2", "Largest shear force at end 2 when hinges form.", "kN", "V_2"),
            Output("gravity_shear", "Shear force at the ends from the load alone.", "kN", "V_g"),
            Output("shear_stress", "Shear stress from the design shear force.", "MPa", "τ_v"),
            Output("stress_limit", "Largest shear stress with any links.", "MPa", "τ_max"),
            Output(
                "needed_links",
                "Area of link legs that you need on each metre of beam. The concrete takes nothing.",
                "mm**2/m",
                "a_req",
            ),
            Output("shear_spacing", "Spacing of your links that just carries the shear force.", "mm", "s_V"),
            Output("end_spacing", "Spacing for your links near the columns.", "mm", "s_e"),
            Output("dense_spacing", "Largest spacing near the columns by the detailing rules.", "mm", "s_1"),
            Output("dense_length", "Length of this zone from each column.", "mm", "l_1"),
            Output("other_spacing", "Largest spacing in the rest of the beam.", "mm", "s_2"),
            Output("minimum_steel", "Smallest steel at each face.", "mm**2", "A_min"),
            Output("maximum_steel", "Largest steel at each face.", "mm**2", "A_max"),
            Output("least_bottom_steel", "Smallest bottom steel at the column.", "mm**2", "A_b1"),
            Output("least_steel_along", "Smallest steel at each face along the whole beam.", "mm**2", "A_b2"),
        ),
        formulas=(
            "V_g = w·L/2",
            "V_1 = max[|V_g + 1.4·(M_h1 + M_s2)/L|, |V_g − 1.4·(M_s1 + M_h2)/L|]",
            "V_2 = max[|V_g + 1.4·(M_s1 + M_h2)/L|, |V_g − 1.4·(M_h1 + M_s2)/L|]",
            "V_u = max(V_1, V_2, V_a), τ_v = V_u/(b·d)",
            "a_req = V_u/(0.87·f_yv·d), s_V = 0.87·f_yv·A_sv·d/V_u, f_yv ≤ 415 MPa",
            "s_1 = min(d/4, 8·d_b, 100 mm), l_1 = 2·d, s_2 = d/2",
            "s_e = min(s_V, s_1)",
            "A_min = 0.24·√f_ck/f_yk·b·d, A_max = 0.025·b·d",
            "A_b1 = max(A_t/2, A_min), A_b2 = max(A_t/4, A_min)",
        ),
        assumptions=(
            "Plastic hinges form at both ends of the beam, one with tension at the top and one at the bottom.",
            "The load is even along the beam.",
        ),
        limitations=(
            SCOPE_IS,
            "The concrete, bent-up bars and sloping links must not count for the shear force (6.3.4).",
            "Links are at least 8 mm thick, vertical, with 135 degree hooks. The first one stands at most 50 mm from the column.",
            "The smallest steel ratio is hard to read in the public scan. It was checked against two other texts that quote the clause.",
            "The limit of the shear stress comes from IS 456, Table 20.",
            "For bars through the joint see mechanical/R-6007. The width against that of the column (6.1.4) is not checked.",
        ),
        sources=(
            is13920("6.1, 6.2", "Size of the beam and long bars."),
            is13920("6.3", "Shear force from plastic hinges, and links."),
            is456("40.2.3, 40.4", "Largest shear stress and strength of links."),
        ),
        related=(
            "mechanical/R-4706",
            "mechanical/R-6007",
            "mechanical/R-2702",
            "mechanical/R-2805",
        ),
        formula=_formula,
    )
)
