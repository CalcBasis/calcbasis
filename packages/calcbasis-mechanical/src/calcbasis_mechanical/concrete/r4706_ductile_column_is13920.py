"""mechanical/R-4706 — Ductile column: size, hoops, capacity shear and joint strength (IS 13920)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    COLUMN_SHAPE,
    CUBE_STRENGTH,
    SCOPE_IS,
    column_shape,
    is13920,
)

CALC_ID = "mechanical/R-4706"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["link_strength"]
    if f < 20.0 * (1.0 - 1e-9) or f > 55.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the concrete must be M20 to M55.",
            hint="IS 13920 asks for at least M20, and for M25 in tall buildings of zones III, IV and V.",
        )
    if not 250.0 * (1.0 - 1e-9) <= fy <= 550.0 * (1.0 + 1e-9):
        raise CalcError("out_of_scope", f"{CALC_ID}: the links must be Fe 250 to Fe 550.", hint="See IS 13920, 5.3.1.")
    area, _ = column_shape(v, CALC_ID)
    circle, h = v["shape"] == "circular", v["height"]
    b = h if circle else v["width"]
    short, long = min(b, h), max(b, h)
    tie, pitch, cover = v["link_diameter"], v["link_spacing"], v["clear_cover"]
    core_b, core_h = b - 2.0 * cover, h - 2.0 * cover
    if min(core_b, core_h) <= 2.0 * tie:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: clear_cover leaves no core.",
            hint="It goes from the edge of the concrete to the outside of the links.",
        )
    stress = v["axial_force"] * 1e3 / area
    if stress <= 0.08 * f:
        ctx.warn(
            "beam_rules_apply",
            "The axial stress is not above 0.08 f_ck, so the rules for beams apply, see mechanical/R-2807.",
        )
    one = math.pi * tie**2 / 4.0
    if circle:
        core, wide, factors = math.pi * core_h**2 / 4.0, core_h, (0.09, 0.024)
    else:
        core, factors = core_b * core_h, (0.18, 0.05)
        wide = v["leg_spacing"] if v["leg_spacing"] is not None else max(core_b, core_h)
        if wide > max(core_b, core_h) * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: leg_spacing must not be above the size of the core.",
                hint="It is the longest side of a link between held corners.",
            )
        if wide > 300.0 * (1.0 + 1e-9):
            ctx.warn("cross_ties_needed", "The side of the link is above 300 mm. Add cross-ties or a second link.")
    by_ratio = factors[0] * pitch * wide * f / fy * (area / core - 1.0)
    by_least = factors[1] * pitch * wide * f / fy
    needed = max(by_ratio, by_least)
    clear = v["clear_height"] * 1e3
    largest = min(short / 4.0, 6.0 * v["bar_diameter"], 100.0)
    thick = v["largest_bar"] if v["largest_bar"] is not None else v["bar_diameter"]
    if thick < v["bar_diameter"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: largest_bar must not be below bar_diameter.",
            hint="bar_diameter is the thinnest long bar.",
        )
    smallest = 8.0 if thick <= 32.0 * (1.0 + 1e-9) else 10.0
    result = {
        "axial_stress_ratio": stress / f,
        "needed_link_bar": needed,
        "link_bar": one,
        "utilization": 100.0 * needed / one,
        "spacing_by_area": pitch * one / needed,
        "largest_spacing": largest,
        "confined_length": max(long, clear / 6.0, 450.0),
        "other_spacing": short / 2.0,
        "smallest_link": smallest,
    }
    if stress > 0.4 * f * (1.0 + 1e-9):
        ctx.warn(
            "axial_stress_too_high", "The axial stress is above 0.40 f_ck. Use a larger column or stronger concrete."
        )
    least = 300.0 if v["beam_bar"] is None else max(300.0, 20.0 * v["beam_bar"])
    result["least_size"] = least
    if short < least * (1.0 - 1e-9):
        ctx.warn("column_too_small", "The shorter side is below 300 mm or below 20 diameters of the beam bars.")
    if short / long < 0.45 * (1.0 - 1e-9):
        ctx.warn(
            "column_too_flat",
            "The shorter side must be at least 0.45 of the longer one. Below 0.4 the member is a wall.",
        )
    if one < needed * (1.0 - 1e-9):
        ctx.warn(
            "links_too_weak",
            "The links do not confine the core enough. Use thicker links, a smaller spacing or cross-ties.",
        )
    if pitch > largest * (1.0 + 1e-9):
        ctx.warn("links_too_far_apart", "The links in the end zones are farther apart than the code allows.")
    if tie < smallest * (1.0 - 1e-9):
        ctx.warn("links_too_thin", "The links are thinner than the code allows.")
    beams = [v[name] for name in ("top_strength_1", "bottom_strength_1", "top_strength_2", "bottom_strength_2")]
    first, second = beams[0] + beams[3], beams[1] + beams[2]
    if max(beams) > 0.0:
        if v["storey_height"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the shear force from the beam hinges needs storey_height.",
                hint="Give the height of the storey.",
            )
        hinge = 1.4 * max(first, second) / v["storey_height"]
        result["hinge_shear"] = hinge
        result["design_shear"] = max(hinge, v["analysis_shear"])
        if v["column_strengths"] is not None:
            ratio = v["column_strengths"] / max(first, second)
            result["strength_ratio"] = ratio
            result["needed_column_strengths"] = 1.4 * max(first, second)
            if ratio < 1.4 * (1.0 - 1e-9):
                ctx.warn(
                    "columns_too_weak",
                    "The columns at the joint are below 1.4 times the strength of the beams. Such columns count for gravity loads only.",
                )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ductile column: size, hoops, capacity shear and joint strength (IS 13920)",
        version="1.0.0",
        summary="Limits for the size and axial stress of a column against earthquakes, its confining links, its shear force from the beam hinges, and the check that columns are stronger than beams, to IS 13920:2016, clauses 7 and 8.",
        keywords=(
            "ductile detailing",
            "special confining reinforcement",
            "strong column weak beam",
            "capacity shear",
            "hoops",
            "SMRF",
            "IS 13920",
            "印度抗震规范",
            "延性柱",
            "约束箍筋",
            "强柱弱梁",
        ),
        inputs=(
            *COLUMN_SHAPE,
            positive("axial_force", "Largest design axial force of the seismic load cases.", "kN", "P_u"),
            positive("clear_height", "Clear height of the column.", "m", "l_c"),
            positive("clear_cover", "Distance from the edge of the concrete to the outside of the links.", "mm", "c"),
            positive("link_diameter", "Diameter of the links.", "mm", "φ_t"),
            positive("link_spacing", "Spacing of the links in the end zones.", "mm", "s_v"),
            positive(
                "leg_spacing",
                "Rectangle: longest side of a link between corners or cross-ties that hold it, to the outside. Left out: the whole core.",
                "mm",
                "h_l",
                False,
            ),
            positive("bar_diameter", "Diameter of the thinnest long bar.", "mm", "d_b"),
            positive("largest_bar", "Diameter of the thickest long bar, if the bars differ.", "mm", "d_bM", False),
            positive("beam_bar", "Diameter of the thickest beam bar that goes into the joint.", "mm", "d_bb", False),
            CUBE_STRENGTH,
            Param(
                "link_strength",
                "Characteristic yield strength of the links.",
                unit="MPa",
                symbol="f_yv",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            zero(
                "top_strength_1",
                "Moment strength of the beam on side 1 of the joint with tension at the top, to IS 456.",
                "kN*m",
                "M_h1",
                "no beam on this side",
            ),
            zero(
                "bottom_strength_1", "The same beam with tension at the bottom.", "kN*m", "M_s1", "no beam on this side"
            ),
            zero(
                "top_strength_2",
                "Moment strength of the beam on side 2 with tension at the top.",
                "kN*m",
                "M_h2",
                "no beam on this side",
            ),
            zero(
                "bottom_strength_2", "The same beam with tension at the bottom.", "kN*m", "M_s2", "no beam on this side"
            ),
            positive("storey_height", "Height of the storey, for the shear force.", "m", "h_st", False),
            zero("analysis_shear", "Design shear force of the analysis.", "kN", "V_a", "the beam hinges govern"),
            positive(
                "column_strengths",
                "Sum of the design moment strengths of the columns above and below the joint, at the axial force that gives the least.",
                "kN*m",
                "M_c",
                False,
            ),
        ),
        outputs=(
            Output("needed_link_bar", "Area of one link bar that you need for the confinement.", "mm**2", "A_req"),
            Output("link_bar", "Area of your link bar.", "mm**2", "A_sh"),
            Output("utilization", "Needed over given area.", "percent", "η"),
            Output("spacing_by_area", "Spacing at which your link bar is just enough.", "mm", "s_A"),
            Output("largest_spacing", "Largest spacing of the links in the end zones.", "mm", "s_1"),
            Output("confined_length", "Length of each end zone from the face of the joint.", "mm", "l_o"),
            Output("other_spacing", "Largest spacing in the rest of the column.", "mm", "s_2"),
            Output("smallest_link", "Smallest diameter of the links.", "mm", "φ_min"),
            Output("axial_stress_ratio", "Axial stress over the strength of the concrete. At most 0.40.", "1", "ν"),
            Output("least_size", "Smallest size of the shorter side.", "mm", "b_min"),
            Output("hinge_shear", "Shear force when the beams form hinges.", "kN", "V_h"),
            Output("design_shear", "Shear force to design the column for.", "kN", "V_u"),
            Output("strength_ratio", "Column strengths over beam strengths at the joint. At least 1.4.", "1", "r_c"),
            Output("needed_column_strengths", "Sum of the column strengths that the joint needs.", "kN*m", "M_req"),
        ),
        formulas=(
            "Rectangle: A_req = max[0.18·(A_g/A_k − 1), 0.05]·s_v·h_l·f_ck/f_yv",
            "Circle: A_req = max[0.09·(A_g/A_k − 1), 0.024]·s_v·D_k·f_ck/f_yv",
            "A_k = (b − 2·c)·(h − 2·c) for a rectangle, π·D_k²/4 with D_k = h − 2·c for a circle",
            "A_sh = π·φ_t²/4, η = A_req/A_sh, s_A = s_v·A_sh/A_req",
            "s_1 = min(b_s/4, 6·d_b, 100 mm), s_2 = b_s/2, b_s is the shorter side",
            "l_o = max(longer side, l_c/6, 450 mm)",
            "φ_min = 8 mm for long bars up to 32 mm, else 10 mm",
            "ν = P_u/(A_g·f_ck) ≤ 0.40, b_min = max(300 mm, 20·d_bb)",
            "V_h = 1.4·max(M_h1 + M_s2, M_s1 + M_h2)/h_st, V_u = max(V_h, V_a)",
            "M_req = 1.4·max(M_h1 + M_s2, M_s1 + M_h2), r_c = M_c/max(M_h1 + M_s2, M_s1 + M_h2) ≥ 1.4",
        ),
        assumptions=(
            "The links are closed, with hooks of 135 degrees inside the core.",
            "One beam bends with tension at the top while the other bends with tension at the bottom.",
        ),
        limitations=(
            SCOPE_IS,
            "The formulas for the links are partly hard to read in the public scan. They were checked against other texts that quote the clause.",
            "The shear strength for the design shear force follows IS 456, see mechanical/R-2702, and is not checked here.",
            "The strength check of the joint is not needed at roof level in buildings above 4 storeys, nor for flat slabs.",
            "Check both directions of the column, and the joint itself with mechanical/R-6007.",
            "For a column on a footing or raft the confining links also go at least 300 mm into it. See clause 8 for further places.",
        ),
        sources=(
            is13920("7.1, 7.2", "Size, axial stress, and strength of columns against beams."),
            is13920("7.4, 7.5", "Links and design shear force."),
            is13920("8.1", "Special confining links."),
        ),
        related=(
            "mechanical/R-2807",
            "mechanical/R-6007",
            "mechanical/R-4703",
            "mechanical/R-4509",
        ),
        formula=_formula,
    )
)
