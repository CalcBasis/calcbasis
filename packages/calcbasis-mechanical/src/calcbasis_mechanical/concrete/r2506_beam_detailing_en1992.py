"""mechanical/R-2506 — Smallest and largest steel of a beam (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import positive
from ._abroad import (
    BAR_STRENGTH,
    CYLINDER,
    LINK_ANGLE,
    SCOPE_EN,
    check_range,
    en1992,
    en_mean_tension,
)

CALC_ID = "mechanical/R-2506"


def _formula(v, ctx):
    f, fy, b, h, d = v["concrete_strength"], v["yield_strength"], v["width"], v["height"], v["effective_depth"]
    check_range("en1992", f, fy, CALC_ID)
    if d >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="It ends at the centre of the tension bars.",
        )
    whole = v["section_area"] if v["section_area"] is not None else b * h
    if whole < b * h * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: section_area must be at least width times height.",
            hint="Give the whole area of a T-beam with its flange, or leave it out for a rectangle.",
        )
    slope = math.radians(v["link_angle"])
    sine, lean = math.sin(slope), 0.0 if v["link_angle"] == 90.0 else 1.0 / math.tan(slope)
    links = v["link_strength"] if v["link_strength"] is not None else fy
    check_range("en1992", f, links, CALC_ID)
    tension = en_mean_tension(f)
    ratio = 0.08 * math.sqrt(f) / links
    result = {
        "minimum_steel": max(0.26 * tension / fy, 0.0013) * b * d,
        "maximum_steel": 0.04 * whole,
        "minimum_links": ratio * b * sine * 1e3,
        "link_ratio": 100.0 * ratio,
        "largest_spacing": 0.75 * d * (1.0 + lean),
        "largest_leg_spacing": min(0.75 * d, 600.0),
        "bent_bar_spacing": 1.2 * d if v["link_angle"] == 90.0 else 0.6 * d * (1.0 + lean),
    }
    if v["steel_area"] is not None:
        if v["steel_area"] < result["minimum_steel"] * (1.0 - 1e-9):
            ctx.warn(
                "too_little_steel",
                "The bending steel is below the smallest one. The beam could break without warning when it cracks.",
            )
        if v["steel_area"] > result["maximum_steel"] * (1.0 + 1e-9):
            ctx.warn(
                "too_much_steel", "The bending steel is above the largest one. Away from laps this is not allowed."
            )
        result["support_steel"] = 0.25 * v["steel_area"]
    if v["compression_bar"] is not None:
        result["holding_spacing"] = 15.0 * v["compression_bar"]
    if h >= 1000.0:
        result["skin_steel"] = 0.4 * 0.5 * tension * b * h / 2.0 / fy
    if v["bar_diameter"] is not None and v["bar_diameter"] > 32.0:
        ctx.warn(
            "surface_steel",
            "Bars above 32 mm need a mesh of thin bars outside the links, 1 % of the concrete area out there in each direction (Annex J).",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Smallest and largest steel of a beam (EN 1992-1-1)",
        version="1.0.0",
        summary="Smallest and largest bending steel, smallest links, largest spacings and skin bars of a beam, to EN 1992-1-1, 9.2 and 7.3.3.",
        keywords=(
            "minimum reinforcement",
            "maximum reinforcement",
            "stirrup spacing",
            "link spacing",
            "skin reinforcement",
            "surface reinforcement",
            "detailing",
            "EN 1992",
            "Eurocode 2",
            "欧标最小配筋",
            "箍筋间距",
            "表层钢筋",
        ),
        inputs=(
            positive("width", "Width of the web, or of a rectangular section.", "mm", "b_w"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("effective_depth", "Depth from the compressed edge to the centre of the tension bars.", "mm", "d"),
            CYLINDER,
            BAR_STRENGTH,
            positive(
                "link_strength",
                "Characteristic yield strength of the links, if it differs from that of the bars.",
                "MPa",
                "f_ywk",
                False,
            ),
            LINK_ANGLE,
            positive(
                "section_area",
                "Area of the whole concrete section, for a T-beam with its flange.",
                "mm**2",
                "A_c",
                False,
            ),
            positive("steel_area", "Tension steel provided in the span, to check it.", "mm**2", "A_s", False),
            positive(
                "bar_diameter",
                "Diameter of the thickest tension bar or equivalent diameter of a bundle.",
                "mm",
                "φ",
                False,
            ),
            positive("compression_bar", "Diameter of the bars that count as compression steel.", "mm", "φ_2", False),
        ),
        outputs=(
            Output("minimum_steel", "Smallest tension steel.", "mm**2", "A_min"),
            Output("maximum_steel", "Largest tension or compression steel outside laps.", "mm**2", "A_max"),
            Output("minimum_links", "Smallest links, all legs, per metre of beam.", "mm**2/m", "a_min"),
            Output("link_ratio", "Smallest ratio of links.", "percent", "ρ_w"),
            Output("largest_spacing", "Largest spacing of the links along the beam.", "mm", "s_l"),
            Output("largest_leg_spacing", "Largest distance between the legs across the beam.", "mm", "s_t"),
            Output(
                "bent_bar_spacing",
                "Largest spacing of bent-up bars at 45 degrees, or at the angle of the links.",
                "mm",
                "s_b",
            ),
            Output("support_steel", "Bottom steel that must go on to the end support.", "mm**2", "A_sup"),
            Output("holding_spacing", "Largest spacing of links that hold the compression bars.", "mm", "s_2"),
            Output(
                "skin_steel",
                "Bars on the sides of a beam of 1 m or more, in the tension zone, both sides together.",
                "mm**2",
                "A_skin",
            ),
        ),
        formulas=(
            "A_min = max(0.26·f_ctm/f_yk, 0.0013)·b_w·d",
            "A_max = 0.04·A_c, A_c = b_w·h if not given",
            "ρ_w = 0.08·√f_ck/f_ywk, a_min = ρ_w·b_w·sin α",
            "s_l = 0.75·d·(1 + cot α)",
            "s_t = min(0.75·d, 600 mm)",
            "s_b = 0.6·d·(1 + cot α), with 45° for vertical links",
            "A_sup = 0.25·A_s",
            "s_2 = 15·φ_2",
            "h ≥ 1000 mm: A_skin = k_c·k·f_ctm·A_ct/f_yk, k_c = 0.4, k = 0.5, A_ct = b_w·h/2",
        ),
        assumptions=(
            "The section is in bending without axial force, and the compressed side is up to half of the height when it cracks.",
        ),
        limitations=(
            SCOPE_EN,
            "A T-beam with its flange in tension needs more steel, because the flange must crack too.",
            "The crack width can ask for more steel, see mechanical/R-2510.",
            "At a support that was designed as free to turn, put top steel for at least 15 % of the span moment.",
            "At least half of the shear steel must be links, not bent-up bars.",
        ),
        sources=(
            en1992("9.2.1", "Bending steel."),
            en1992("9.2.2", "Shear steel."),
            en1992("7.3.3 (3)", "Skin bars of deep beams."),
            en1992("Annex J.1", "Surface steel for thick bars."),
        ),
        related=(
            "mechanical/R-2501",
            "mechanical/R-2502",
            "mechanical/R-2510",
            "mechanical/R-2004",
            "mechanical/R-2106",
        ),
        formula=_formula,
    )
)
