"""mechanical/A-9109 — perforated aluminium sheeting (EN 1999-1-4)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, bad, need, outside, positive
from ._sheet_shell import SHEET_NOTE, en1999_4

CALC_ID = "mechanical/A-9109"


def _formula(v, ctx):
    ratio, t = v["hole_diameter"] / v["hole_spacing"], v["thickness"]
    if not 0.2 * (1.0 - EPS) <= ratio <= 0.9 * (1.0 + EPS):
        raise outside(
            CALC_ID,
            "the rule covers holes from 0.2 to 0.9 of the spacing.",
            "Below 0.2 use tests or ask the maker of the sheet.",
        )
    out = {
        "hole_ratio": ratio,
        "open_share": pi * ratio**2 / (2.0 * sqrt(3.0)) * 100.0,
        "strength_thickness": 1.18 * t * (1.0 - ratio / 0.9),
        "buckling_thickness": t * (1.18 * (1.0 - ratio)) ** (1.0 / 3.0),
    }
    if out["strength_thickness"] < 1.0e-9 * t:
        raise outside(CALC_ID, "at d/a = 0.9 no thickness is left.", "Use smaller holes or a wider spacing.")
    if v["web_slant_height"] is not None:
        if ratio > 0.8 * (1.0 + EPS):
            raise outside(
                CALC_ID,
                "webs under support forces are covered up to d/a = 0.8.",
                "Leave out web_slant_height or use smaller holes.",
            )
        part = need(v, "perforated_height", "A perforated web") / v["web_slant_height"]
        if part > 1.0 + EPS:
            raise bad("The perforated height is above the height of the web.", "Check the two heights.")
        out["web_thickness"] = t * (1.0 - ratio**2 * part) ** 1.5
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Perforated aluminium sheeting (EN 1999-1-4)",
        version="1.0.0",
        summary=(
            "Replacement thicknesses of aluminium sheeting with round holes in a triangular pattern, for "
            "strength, local buckling and support forces, by Eurocode 9 part 1-4."
        ),
        keywords=(
            "perforated aluminium sheet effective thickness",
            "acoustic perforated aluminum deck strength",
            "holes equilateral triangle EN 1999-1-4 6.4",
            "欧标 开孔铝板 等效厚度",
            "穿孔铝压型板 承载力",
        ),
        inputs=(
            positive("thickness", "Thickness of the sheet.", "mm", "t"),
            positive("hole_diameter", "Diameter of the holes.", "mm", "d"),
            positive(
                "hole_spacing",
                ("Distance between the centres of neighbouring holes; the holes form triangles with equal sides."),
                "mm",
                "a",
            ),
            positive(
                "web_slant_height",
                "Height of the web along its slope, for support forces.",
                "mm",
                "s_w",
                required=False,
            ),
            positive(
                "perforated_height",
                "Height of the perforated strip along the slope, in the middle of the web.",
                "mm",
                "s_per",
                required=False,
            ),
        ),
        outputs=(
            Output(
                "strength_thickness", "Thickness for tension, bending and shear with the full section.", "mm", "t_a,eff"
            ),
            Output("buckling_thickness", "Thickness for effective section values.", "mm", "t_b,eff"),
            Output("web_thickness", "Thickness for support forces on webs.", "mm", "t_c,eff"),
            Output("open_share", "Open area of the pattern.", "percent", "ω_h"),
            Output("hole_ratio", "Hole diameter over spacing.", "1", "d/a", intermediate=True),
        ),
        formulas=(
            "t_a,eff = 1.18·t·(1 − d/(0.9·a))",
            "t_b,eff = t·(1.18·(1 − d/a))^(1/3)",
            "t_c,eff = t·(1 − (d/a)²·s_per/s_w)^1.5",
            "ω_h = π·(d/a)²/(2·√3)",
        ),
        assumptions=("The holes are punched in an even pattern over the whole part.",),
        limitations=(
            SHEET_NOTE,
            "Use t_a,eff in A-9102 and A-9103, t_b,eff in A-9101 and t_c,eff in A-9104.",
            "The rules tend to be safe; tests can give more.",
        ),
        sources=(en1999_4("6.4", "Perforated sheeting."),),
        related=(
            "mechanical/A-9101",
            "mechanical/A-9102",
            "mechanical/A-9104",
        ),
        formula=_formula,
    )
)
