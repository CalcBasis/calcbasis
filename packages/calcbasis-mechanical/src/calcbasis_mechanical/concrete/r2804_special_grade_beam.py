"""mechanical/R-2804 — Frame beam of the special seismic grade (JGJ 3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    STIRRUP_STEEL,
    jgj3,
    stirrup_strength,
)
from ._wall import SCOPE_WALL
from .r2803_seismic_beam_ends import RULES

CALC_ID = "mechanical/R-2804"


def _formula(v, ctx):
    ft = CONCRETE[v["concrete"]][1]
    fyv = stirrup_strength(v["stirrup_steel"])
    b, h, d = v["width"], v["height"], v["stirrup_diameter"]
    real = v["real_moments"]
    if v["strict"] == "yes" and real is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a frame structure or a site of intensity 9 needs real_moments.",
            hint="Moment strengths of both ends with the real bars, characteristic strengths and the factor of the earthquake.",
        )
    factor = 1.2 * 1.3
    part = factor * v["end_moments"] / v["clear_span"]
    shear = part + v["gravity_shear"]
    result = {"shear_factor": factor, "moment_shear": part}
    if real is not None:
        result["real_shear"] = 1.1 * real / v["clear_span"] + v["gravity_shear"]
        if v["strict"] == "yes":
            shear = max(shear, result["real_shear"])
    if v["combined_shear"] is not None and v["combined_shear"] > shear:
        ctx.warn(
            "combination_governs", "The load combination gives more shear than this rule. The larger value is used."
        )
        shear = v["combined_shear"]
    _, _, long, bars, close, small, amount, _ = RULES["one"]
    small += 2.0 if v["top_ratio"] > 2.0 else 0.0
    ratio = 1.1 * amount * ft / fyv
    area = v["legs"] * math.pi * d**2 / 4.0
    spacing = min(h / 4.0, bars * v["bar_diameter"], close, area / (ratio * b))
    result |= {
        "design_shear": shear,
        "dense_length": max(long * h, 500.0),
        "largest_spacing": spacing,
        "least_stirrup_ratio": 100.0 * ratio,
        "least_diameter": small,
        "stirrup_ratio": 100.0 * area / (b * (v["spacing"] or spacing)),
    }
    if d < small:
        ctx.warn("thin_stirrup", f"The stirrups must be at least {small:g} mm thick.")
    if v["spacing"] is not None and v["spacing"] > spacing * (1.0 + 1e-9):
        ctx.warn("spacing_too_large", f"The dense stirrups may stand at most {spacing:.4g} mm apart.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Frame beam of the special seismic grade (JGJ 3)",
        version="1.0.0",
        summary="Design shear force and dense stirrups at the ends of a frame beam of the special seismic grade in a tall building, to JGJ 3-2010, 3.10.3.",
        keywords=(
            "special seismic grade",
            "frame beam",
            "design shear force",
            "dense stirrups",
            "tall building",
            "特一级框架梁",
            "特一级",
            "强剪弱弯",
            "剪力增大系数",
            "箍筋加密区",
            "高层建筑",
        ),
        inputs=(
            not_negative(
                "end_moments",
                "Sum of the design moments at both ends for the sense of the earthquake that gives the larger sum. If both moments pull the top, take the smaller one as zero.",
                "kN*m",
                "M_s",
            ),
            positive("clear_span", "Clear span between the columns.", "m", "l_n"),
            not_negative(
                "gravity_shear",
                "Shear force at the end as a simple beam under the representative gravity load, design value.",
                "kN",
                "V_Gb",
            ),
            not_negative(
                "combined_shear", "Shear force of the load combination with the earthquake.", "kN", "V_E", False
            ),
            Param(
                "strict",
                "yes: a structure of frames alone, or a site of intensity 9.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a tall building with walls",
            ),
            not_negative(
                "real_moments",
                "Sum of the real moment strengths of both ends. Needed with strict.",
                "kN*m",
                "M_ua",
                False,
            ),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            CONCRETE_GRADE,
            STIRRUP_STEEL,
            positive("stirrup_diameter", "Diameter of the stirrups.", "mm", "d_v"),
            Param(
                "legs",
                "Number of legs across the width.",
                unit="1",
                symbol="n",
                default=4.0,
                default_reason="two closed stirrups",
                hard_min=2.0,
                hard_max=12.0,
            ),
            positive("bar_diameter", "Diameter of the thinnest bar along the beam.", "mm", "d"),
            Param(
                "top_ratio",
                "Tension bars at the end over the area b·h_0.",
                unit="percent",
                symbol="ρ",
                default=1.0,
                default_reason="below 2 %",
                hard_min=0.0,
                hard_max=2.75,
            ),
            positive("spacing", "Spacing of the dense stirrups, if it is known.", "mm", "s", False),
        ),
        outputs=(
            Output("design_shear", "Design shear force at the end of the beam.", "kN", "V_b"),
            Output("moment_shear", "Part from the end moments.", "kN", "V_M"),
            Output("shear_factor", "Factor on the end moments.", "1", "η_vb"),
            Output("real_shear", "Shear force from the real moment strengths.", "kN", "V_ua"),
            Output("dense_length", "Length of the zone with dense stirrups.", "mm", "l_d"),
            Output("largest_spacing", "Largest spacing in this zone.", "mm", "s_max"),
            Output("least_stirrup_ratio", "Least amount of stirrups in this zone.", "percent", "ρ_min"),
            Output("stirrup_ratio", "Amount at the given or largest spacing.", "percent", "ρ_sv"),
            Output("least_diameter", "Least diameter of the stirrups.", "mm", "d_min"),
        ),
        formulas=(
            "V_b = η_vb·M_s/l_n + V_Gb, η_vb = 1.2·1.3 = 1.56",
            "strict: also V_ua = 1.1·M_ua/l_n + V_Gb, the larger one counts",
            "ρ_min = 1.1·0.30·f_t/f_yv",
            "s_max = min(h/4, 6·d, 100 mm, n·π·d_v²/(4·ρ_min·b))",
            "l_d = max(2·h, 500 mm), d_min = 10 mm, 12 mm for ρ > 2 %",
        ),
        assumptions=("The real strengths use the real bars, characteristic strengths and the factor γ_RE.",),
        limitations=(
            SCOPE_WALL,
            "Only for the special seismic grade, the strictest of JGJ 3-2010.",
            "JGJ 3 raises only the factor 1.3 by 20 %. It does not say so for the 1.1 on the real strengths, so the larger of both rules is used.",
            "All other rules are those of grade one, see mechanical/R-2803. For the strength of the section see mechanical/R-2802.",
        ),
        sources=(
            jgj3("3.10.3", "Special grade: beams."),
            jgj3("6.2.5", "Design shear force of grade one."),
            jgj3("6.3.2 and 6.3.5", "Dense stirrups of grade one."),
        ),
        related=(
            "mechanical/R-2801",
            "mechanical/R-2802",
            "mechanical/R-2803",
        ),
        formula=_formula,
    )
)
