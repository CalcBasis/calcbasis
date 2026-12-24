"""mechanical/R-4113 — Rectangular member pulled off centre in two directions (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    BARS,
    SCOPE,
    STEEL,
    gb50010,
)

CALC_ID = "mechanical/R-4113"


def _formula(v, ctx):
    b, h, side = v["width"], v["height"], v["bar_distance"]
    if 2.0 * side >= min(b, h):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bar_distance leaves no room between the bars.",
            hint="It is the distance from the face to the centre of the bars.",
        )
    fy = STEEL[v["steel"]][1]
    corner = v["corner_area"]
    along, across = v["face_bars_x"], v["face_bars_y"]
    total = 4.0 * corner + 2.0 * along + 2.0 * across
    pull = v["force"] * 1000.0
    # each face that is bent has its two corner bars and the bars between them
    first, second = fy * (2.0 * corner + along) * (h - 2.0 * side), fy * (2.0 * corner + across) * (b - 2.0 * side)
    axial = fy * total
    share = math.hypot(v["moment_x"] * 1e6 / first, v["moment_y"] * 1e6 / second)
    use = pull / axial + share
    if use > 1.0 + 1e-9:
        ctx.warn("too_weak", "The bars are too few for this pull and these moments.")
    return {
        "utilization": 100.0 * use,
        "capacity": pull / use / 1000.0,
        "axial_strength": axial / 1000.0,
        "moment_strength_x": first / 1e6,
        "moment_strength_y": second / 1e6,
        "eccentricity_x": 1e6 * v["moment_x"] / pull,
        "eccentricity_y": 1e6 * v["moment_y"] / pull,
        "total_steel": total,
        "steel_factor": use,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rectangular member pulled off centre in two directions (GB/T 50010)",
        version="1.0.0",
        summary="Tension strength of a rectangle with the same bars at opposite faces when the pull acts off centre in both directions, to GB/T 50010, 6.2.25.",
        keywords=(
            "biaxial eccentric tension",
            "tension member",
            "bending in two directions",
            "symmetric bars",
            "双向偏心受拉",
            "偏心受拉构件",
            "对称配筋",
            "受拉承载力",
            "轴心受拉",
        ),
        inputs=(
            positive("force", "Design pull.", "kN", "N"),
            not_negative("moment_x", "Design moment that pulls the face of width b, with the height h.", "kN*m", "M_x"),
            not_negative("moment_y", "Design moment that pulls the side of height h, with the width b.", "kN*m", "M_y"),
            positive("width", "Width of the section.", "mm", "b"),
            positive("height", "Height of the section.", "mm", "h"),
            positive("bar_distance", "Distance from each face to the centre of the bars there.", "mm", "a_s"),
            BARS,
            positive("corner_area", "Area of one corner bar. All four are the same.", "mm**2", "A_c"),
            not_negative(
                "face_bars_x", "Bars between the corners at one face of width b, the same at the other.", "mm**2", "A_x"
            ),
            not_negative(
                "face_bars_y",
                "Bars between the corners at one side of height h, the same at the other.",
                "mm**2",
                "A_y",
            ),
        ),
        outputs=(
            Output("utilization", "Sum of the shares of pull and moments, 100 % is the limit.", "percent", "η"),
            Output("capacity", "Pull that this section carries at the same eccentricities.", "kN", "N_u"),
            Output("axial_strength", "Strength for a pull through the centre.", "kN", "N_u0"),
            Output("moment_strength_x", "Moment strength for M_x alone.", "kN*m", "M_ux"),
            Output("moment_strength_y", "Moment strength for M_y alone.", "kN*m", "M_uy"),
            Output("eccentricity_x", "Eccentricity along h.", "mm", "e_x"),
            Output("eccentricity_y", "Eccentricity along b.", "mm", "e_y"),
            Output("total_steel", "All bars together.", "mm**2", "A_t"),
            Output("steel_factor", "Factor on all bars that just fits.", "1", "k_s"),
        ),
        formulas=(
            "N ≤ N_u = 1/(1/N_u0 + e_0/M_u)",
            "e_0/M_u = √[(e_x/M_ux)² + (e_y/M_uy)²], e_x = M_x/N, e_y = M_y/N",
            "N_u0 = f_y·A_t, A_t = 4·A_c + 2·A_x + 2·A_y",
            "M_ux = f_y·(2·A_c + A_x)·(h − 2·a_s)",
            "M_uy = f_y·(2·A_c + A_y)·(b − 2·a_s)",
            "η = k_s = N/N_u",
        ),
        assumptions=(
            "Opposite faces have the same bars.",
            "The concrete carries no tension.",
        ),
        limitations=(
            SCOPE,
            "The moment strengths come from 6.2.14, the rule for a section with the same bars at both faces. The bars at the two other sides are left out, which is on the safe side.",
            "Check the crack width too, it often decides for tension members.",
        ),
        sources=(
            gb50010("6.2.25", "Pull off centre in two directions."),
            gb50010(
                "6.2.14 and 6.2.22", "Moment strength with the same bars at both faces, and pull through the centre."
            ),
        ),
        related=(
            "mechanical/R-4112",
            "mechanical/R-2401",
        ),
        formula=_formula,
    )
)
