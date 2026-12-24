"""mechanical/R-2103 — Shear strength with stirrups and bent-up bars (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    LOAD_KIND,
    SCOPE,
    STIRRUP_STEEL,
    crushing,
    gb50010,
    shear_share,
    stirrup_spacing,
    stirrup_strength,
    web_factor,
)

CALC_ID = "mechanical/R-2103"


def _formula(v, ctx):
    b, h, h0 = v["width"], v["height"], v["effective_depth"]
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    fc, ft, _ = CONCRETE[v["concrete"]]
    fyv, fy = stirrup_strength(v["stirrup_steel"]), stirrup_strength(v["steel"])
    share, ratio = shear_share(v["load_kind"], v["shear_span"], h0, CALC_ID)
    plain = share * ft * b * h0
    links = v["legs"] * math.pi * v["stirrup_diameter"] ** 2 / 4.0 / v["spacing"]
    upright = fyv * links * h0
    slope = 0.8 * fy * math.sin(math.radians(v["bend_angle"]))
    bent = slope * v["bent_area"]
    limit = web_factor(h0 / b) * crushing(v["concrete"]) * fc * b * h0
    force = v["shear"] * 1000.0
    strength = min(plain + upright + bent, limit)
    table = stirrup_spacing(h, force > 0.7 * ft * b * h0)
    if force > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The concrete of the web crushes. Steel does not help. Make the section larger or use stronger concrete.",
        )
    elif force > strength * (1.0 + 1e-9):
        ctx.warn("overloaded", "The shear force is above the strength. Bend up more bars or use more stirrups.")
    if v["spacing"] > table * (1.0 + 1e-9):
        ctx.warn("stirrups_too_far_apart", "The stirrups are farther apart than Table 9.2.9 allows.")
    if force > 0.7 * ft * b * h0 and links / b < 0.24 * ft / fyv * (1.0 - 1e-9):
        ctx.warn("too_few_stirrups", "The stirrups are below the smallest ratio of 9.2.9.")
    result = {
        "shear_strength": strength / 1000.0,
        "utilization": 100.0 * force / strength,
        "needed_bent_area": max(force - plain - upright, 0.0) / slope,
        "concrete_part": plain / 1000.0,
        "stirrup_part": upright / 1000.0,
        "bent_part": bent / 1000.0,
        "section_limit": limit / 1000.0,
        "largest_gap": stirrup_spacing(h, True),
    }
    if ratio > 0.0:
        result["shear_span_ratio"] = ratio
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength with stirrups and bent-up bars (GB/T 50010)",
        version="1.0.0",
        summary="Shear strength of a beam with stirrups and one row of bars bent up near the support, and the bent bars that are needed, to GB/T 50010, 6.3.5.",
        keywords=(
            "bent-up bars",
            "inclined bars",
            "shear strength",
            "stirrups",
            "beam",
            "GB 50010",
            "弯起钢筋",
            "斜截面受剪承载力",
            "箍筋",
            "弯起角度",
        ),
        inputs=(
            positive(
                "shear",
                "Design shear force. For the first row at the face of the support, for a later row where the row before it bends up.",
                "kN",
                "V",
            ),
            *LOAD_KIND,
            positive("width", "Width of the beam, or of its web.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_0"
            ),
            CONCRETE_GRADE,
            STIRRUP_STEEL,
            positive("stirrup_diameter", "Diameter of the stirrups.", "mm", "d_v"),
            Param(
                "legs",
                "Legs of one set of stirrups.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=1,
                default=2,
                default_reason="one closed stirrup",
            ),
            positive("spacing", "Spacing of the stirrups.", "mm", "s"),
            BARS,
            not_negative(
                "bent_area",
                "Area of the bars that bend up in this row. Enter 0 to see how much is needed.",
                "mm**2",
                "A_sb",
            ),
            Param(
                "bend_angle",
                "Angle between the bent bars and the beam.",
                unit="deg",
                symbol="α_s",
                default=45.0,
                default_reason="usual angle, 60° in deep beams",
                hard_min=30.0,
                hard_max=60.0,
            ),
        ),
        outputs=(
            Output("shear_strength", "Shear strength, not above the limit of the section.", "kN", "V_u"),
            Output("utilization", "Shear force over the strength.", "percent", "η"),
            Output("needed_bent_area", "Area of bent bars that this row needs.", "mm**2", "A_sbn"),
            Output("concrete_part", "Part of the concrete.", "kN", "V_c"),
            Output("stirrup_part", "Part of the stirrups.", "kN", "V_sv"),
            Output("bent_part", "Part of the bent bars.", "kN", "V_sb"),
            Output("section_limit", "Largest shear force for the section.", "kN", "V_max"),
            Output("largest_gap", "Largest distance between two rows of bent bars.", "mm", "s_max"),
            Output("shear_span_ratio", "Shear span ratio.", "1", "λ"),
        ),
        formulas=(
            "V_c = α_cv·f_t·b·h_0, α_cv = 0.7, or 1.75/(λ + 1) with λ = a/h_0 from 1.5 to 3",
            "V_sv = f_yv·n·(π·d_v²/4)/s·h_0",
            "V_sb = 0.8·f_y·A_sb·sin(α_s), f_y ≤ 360 MPa",
            "V_u = min(V_c + V_sv + V_sb, V_max)",
            "A_sbn = (V − V_c − V_sv)/(0.8·f_y·sin(α_s))",
            "V_max = k·β_c·f_c·b·h_0, k = 0.25 for h_0/b ≤ 4, 0.20 from 6 on, linear between",
            "η = V/V_u",
        ),
        assumptions=(
            "The factor 0.8 covers bent bars that cross the crack near its end and do not yield.",
            "For a T-beam the height of the web counts as h_0, which is on the safe side for V_max.",
        ),
        limitations=(
            SCOPE,
            "For beams without prestress and without axial force.",
            "The bends must lie at least h_0/2 beyond the section where the bar is fully used, and cross the middle of the beam beyond the section where it is no longer needed (9.2.8).",
            "Do not bend the corner bars at the bottom, and do not use loose bent bars.",
        ),
        sources=(
            gb50010("6.3.5 and 6.3.6", "Stirrups with bent bars, and the shear force for each row."),
            gb50010("6.3.1 and 6.3.4", "Section limit, concrete and stirrups."),
            gb50010("9.2.8 and 9.2.9", "Places of the bends and spacing."),
        ),
        related=(
            "mechanical/R-2101",
            "mechanical/R-2102",
            "mechanical/R-2106",
        ),
        formula=_formula,
    )
)
