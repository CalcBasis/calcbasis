"""mechanical/R-2102 — Stirrups of a beam for shear (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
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

CALC_ID = "mechanical/R-2102"


def _formula(v, ctx):
    if v["effective_depth"] >= v["height"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    grade, b, h, h0, force = v["concrete"], v["width"], v["height"], v["effective_depth"], v["shear"] * 1000.0
    if abs(v["legs"] - round(v["legs"])) > 1e-9:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: legs must be a whole number.",
            hint="One closed stirrup has 2 legs, two stirrups side by side have 4.",
        )
    web = v["web_height"] if v["web_height"] is not None else h0
    if web > h0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: web_height must not be above effective_depth.",
            hint="Leave it out for a rectangle.",
        )
    fc, ft, _ = CONCRETE[grade]
    fyv = stirrup_strength(v["stirrup_steel"])
    share, ratio = shear_share(v["load_kind"], v["shear_span"], h0, CALC_ID)
    plain = share * ft * b * h0
    limit = web_factor(web / b) * crushing(grade) * fc * b * h0
    high = force > 0.7 * ft * b * h0 * (1.0 + 1e-12)
    needed = (force - plain) / (fyv * h0) if force > plain * (1.0 + 1e-12) else 0.0
    least = 0.24 * ft / fyv if high else 0.0
    area = v["legs"] * math.pi * v["stirrup_diameter"] ** 2 / 4.0
    table = stirrup_spacing(h, high)
    largest = min(area / max(needed, least * b), table) if high or needed > 0.0 else table
    spacing = v["spacing"] if v["spacing"] is not None else largest
    capacity = plain + fyv * area / spacing * h0
    result = {
        "capacity": min(capacity, limit) / 1000.0,
        "utilization": 100.0 * force / min(capacity, limit),
        "largest_spacing": largest,
        "concrete_share": plain / 1000.0,
        "stirrup_share": fyv * area / spacing * h0 / 1000.0,
        "section_limit": limit / 1000.0,
        "needed_steel": 1000.0 * max(needed, least * b),
        "steel": 1000.0 * area / spacing,
        "stirrup_ratio": 100.0 * area / (b * spacing),
        "minimum_ratio": 100.0 * least,
        "table_spacing": table,
        "share_factor": share,
    }
    if ratio > 0.0:
        result["shear_span_ratio"] = ratio
    if force > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The web crushes before the stirrups yield. Make the beam wider or deeper or use stronger concrete.",
        )
    if needed == 0.0:
        ctx.warn(
            "minimum_stirrups",
            "The concrete carries the shear force. The stirrups follow from the rules for detailing alone (R-2106).",
        )
    if force > min(capacity, limit) * (1.0 + 1e-9):
        ctx.warn("overloaded", f"The shear force is {result['utilization']:.4g} % of the strength.")
    if spacing > table * (1.0 + 1e-9):
        ctx.warn(
            "spacing_too_wide",
            f"The spacing is above the {table:.0f} mm of Table 9.2.9. A crack could pass between two stirrups.",
        )
    if area / (b * spacing) < least * (1.0 - 1e-9):
        ctx.warn("too_few_stirrups", f"The stirrup ratio is below the smallest of {100.0 * least:.3g} %.")
    thinnest = 8.0 if h > 800.0 else 6.0
    if v["stirrup_diameter"] < thinnest:
        ctx.warn("stirrup_too_thin", f"A beam of this height needs stirrups of at least {thinnest:.0f} mm.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stirrups of a beam for shear (GB/T 50010)",
        version="1.0.0",
        summary="Shear strength of a concrete beam with stirrups, the stirrups that a shear force needs, and their largest spacing with the smallest amounts of the code, to GB/T 50010, 6.3.1, 6.3.4, 6.3.7 and 9.2.9.",
        keywords=(
            "stirrups",
            "shear reinforcement",
            "links",
            "stirrup spacing",
            "shear capacity",
            "point load",
            "箍筋",
            "斜截面受剪",
            "受剪承载力",
            "箍筋间距",
            "配箍率",
            "剪跨比",
            "集中荷载独立梁",
            "GB 50010",
        ),
        inputs=(
            positive("shear", "Design shear force.", "kN", "V"),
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
                "Number of legs of one set of stirrups across the width.",
                unit="1",
                symbol="n",
                default=2.0,
                default_reason="one closed stirrup",
                hard_min=1.0,
                hard_max=12.0,
            ),
            positive(
                "spacing",
                "Spacing of the stirrups along the beam. Leave out to get the strength at the largest spacing.",
                "mm",
                "s",
                False,
            ),
            *LOAD_KIND,
            positive(
                "web_height",
                "Height of the web, for T- and I-sections (effective depth less the flange; clear height for an I-section).",
                "mm",
                "h_w",
                False,
            ),
        ),
        outputs=(
            Output("capacity", "Shear strength with these stirrups, not above the section limit.", "kN", "V_u"),
            Output("utilization", "Shear force over strength.", "percent", "η"),
            Output("largest_spacing", "Largest spacing for the shear force and the rules.", "mm", "s_max"),
            Output("concrete_share", "Part of the concrete.", "kN", "V_c"),
            Output("stirrup_share", "Part of the stirrups.", "kN", "V_s"),
            Output("section_limit", "Most that the section allows.", "kN", "V_max"),
            Output("needed_steel", "Stirrup area per metre that is needed, all legs.", "mm**2/m", "a_n"),
            Output("steel", "Stirrup area per metre, all legs.", "mm**2/m", "a_v"),
            Output("stirrup_ratio", "Stirrup ratio.", "percent", "ρ_sv"),
            Output("minimum_ratio", "Smallest stirrup ratio; 0 while the concrete is enough.", "percent", "ρ_svm"),
            Output("table_spacing", "Largest spacing of Table 9.2.9.", "mm", "s_t"),
            Output("share_factor", "Factor of the concrete part.", "1", "α_cv"),
            Output("shear_span_ratio", "Shear span ratio, 1.5 to 3.", "1", "λ"),
        ),
        formulas=(
            "V_c = α_cv·f_t·b·h_0; α_cv = 0.7, for concentrated loads 1.75/(λ + 1)",
            "λ = a/h_0, 1.5 ≤ λ ≤ 3",
            "V_s = f_yv·A_sv/s·h_0, A_sv = n·π·d_v²/4",
            "V_u = min(V_c + V_s, V_max), η = V/V_u",
            "V_max = k_s·β_c·f_c·b·h_0, k_s = 0.25 for h_w/b ≤ 4, 0.20 for h_w/b ≥ 6",
            "a_n = max((V − V_c)/(f_yv·h_0), ρ_svm·b)",
            "ρ_svm = 0.24·f_t/f_yv for V > 0.7·f_t·b·h_0, else 0",
            "s_max = min(A_sv/a_n, s_t), s_t from Table 9.2.9; a_v = A_sv/s, ρ_sv = A_sv/(b·s)",
        ),
        assumptions=(
            "The stirrups stand upright and have the same spacing over the part of the beam that is checked.",
        ),
        limitations=(
            SCOPE,
            "No prestress, no bent-up bars and no axial force.",
            "Check each section where the stirrups change, at the face of the support and at the change of the width (6.3.2).",
            "Beams with torsion need R-2204. Deep beams follow Appendix G.",
            "For an earthquake the ends of the beam need closer stirrups (11.3).",
        ),
        sources=(
            gb50010("6.3.1, 6.3.4, 6.3.7 and 4.2.3", "Shear strength and the strength of stirrups."),
            gb50010("9.2.9 and Table 9.2.9", "Smallest ratio, diameter and largest spacing."),
        ),
        related=(
            "mechanical/R-2101",
            "mechanical/R-2106",
            "mechanical/R-2107",
            "mechanical/R-2204",
            "mechanical/C-1406",
        ),
        formula=_formula,
    )
)
