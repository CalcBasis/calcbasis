"""mechanical/R-4103 — Second-order moment of the column of a workshop bent (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
    need_together,
)

CALC_ID = "mechanical/R-4103"


def _formula(v, ctx):
    force, first, h, h0 = v["force"] * 1000.0, v["moment"] * 1e6, v["height"], v["effective_depth"]
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    area = v["width"] * h
    if need_together(
        CALC_ID, "Enter both for an I-section.", flange_width=v["flange_width"], flange_thickness=v["flange_thickness"]
    ):
        if v["flange_width"] < v["width"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: flange_width must not be below width.",
                hint="width is the thickness of the web.",
            )
        if 2.0 * v["flange_thickness"] >= h:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the flanges are thicker than the section.",
                hint="flange_thickness is that of one flange.",
            )
        area += 2.0 * (v["flange_width"] - v["width"]) * v["flange_thickness"]
    out = first / force
    extra = max(20.0, h / 30.0)
    start = out + extra
    curve = min(0.5 * CONCRETE[v["concrete"]][0] * area / force, 1.0)
    slender = v["effective_length"] * 1000.0 / h
    factor = 1.0 + slender**2 * curve / (1500.0 * start / h0)
    if slender > 30.0:
        ctx.warn(
            "very_slender",
            "The effective length is more than 30 times the height of the section. This rough rule is not meant for such a column. Use a second-order analysis.",
        )
    return {
        "design_moment": factor * v["moment"],
        "moment_factor": factor,
        "curvature_factor": curve,
        "eccentricity": out,
        "initial_eccentricity": start,
        "slenderness": slender,
        "area": area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Second-order moment of the column of a workshop bent (GB/T 50010)",
        version="1.0.0",
        summary="Raises the first-order moment of a column of a single-storey bent because the bent sways under load, to GB/T 50010, B.0.4.",
        keywords=(
            "second-order effect",
            "P-Delta",
            "bent",
            "workshop column",
            "moment magnifier",
            "effective length",
            "GB 50010",
            "排架柱",
            "二阶效应",
            "弯矩增大系数",
            "偏心距增大",
            "单层厂房",
        ),
        inputs=(
            positive("force", "Design axial force, compression.", "kN", "N"),
            positive("moment", "Design moment at the end of the column from the first-order analysis.", "kN*m", "M_0"),
            positive("effective_length", "Effective length of the column from Table 6.2.20-1 of the code.", "m", "l_0"),
            positive("width", "Width of a rectangle, or thickness of the web of an I-section.", "mm", "b"),
            positive("height", "Height of the section in the plane of the bent.", "mm", "h"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_0"
            ),
            positive("flange_width", "Width of the flanges of an I-section.", "mm", "b_f", False),
            positive("flange_thickness", "Thickness of one flange.", "mm", "h_f", False),
            CONCRETE_GRADE,
        ),
        outputs=(
            Output("design_moment", "Moment with the second-order effect.", "kN*m", "M"),
            Output("moment_factor", "Factor on the first-order moment.", "1", "η_s"),
            Output("curvature_factor", "Factor for the curvature at failure.", "1", "ζ_c"),
            Output("eccentricity", "Eccentricity of the force.", "mm", "e_0"),
            Output("initial_eccentricity", "Eccentricity with the extra one.", "mm", "e_i"),
            Output("slenderness", "Effective length over the height of the section.", "1", "λ_h"),
            Output("area", "Area of the section.", "mm**2", "A"),
        ),
        formulas=(
            "M = η_s·M_0",
            "η_s = 1 + (l_0/h)²·ζ_c/(1500·e_i/h_0)",
            "ζ_c = 0.5·f_c·A/N ≤ 1",
            "e_i = e_0 + e_a, e_0 = M_0/N, e_a = max(20 mm, h/30)",
            "A = b·h + 2·(b_f − b)·h_f, λ_h = l_0/h",
        ),
        assumptions=(
            "The whole first-order moment grows, also the part that does not make the bent sway. This is on the safe side.",
        ),
        limitations=(
            SCOPE,
            "For bents of single-storey workshops. For frames and walls use the other rules of Annex B.",
            "The design of the section adds the extra eccentricity e_a again (6.2.17).",
        ),
        sources=(
            gb50010("B.0.4", "Moments of bent columns with the second-order effect."),
            gb50010("6.2.5", "Extra eccentricity."),
        ),
        related=(
            "mechanical/R-4101",
            "mechanical/R-4104",
        ),
        formula=_formula,
    )
)
