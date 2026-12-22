"""mechanical/T-3001 — tank bottom: plate thickness, projection, slope and width of the annular plates."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DIAMETER, OTHER_EDITIONS, api650, optional_zero, positive

CALC_ID = "mechanical/T-3001"


def _formula(v, ctx):
    d, projection = v["diameter"], v["projection"]
    if projection < 50.0:
        ctx.warn("short_projection", "API 650 asks for at least 50 mm of bottom plate outside the shell.")
    rise = 1000.0 * d / 2.0 * v["bottom_slope"] / 100.0
    result = {
        "bottom_thickness": 6.0 + v["corrosion_allowance"],
        "bottom_diameter": d + (v["shell_thickness"] + 2.0 * projection) / 1000.0,
        "centre_rise": rise,
    }
    if v["annular_thickness"] is not None:
        if v["liquid_level"] is None or v["specific_gravity"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the width of the annular plates needs liquid_level and specific_gravity.",
                hint="Give both, or leave out annular_thickness for a bottom without annular plates.",
            )
        head = v["liquid_level"] * v["specific_gravity"]
        if head > 23.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the rules for annular plates end at a product height H·G of 23 m.",
                hint="Above it API 650 asks for an elastic analysis.",
            )
        formula = 215.0 * v["annular_thickness"] / math.sqrt(head)
        inside = max(600.0, formula)
        result.update(
            annular_inside=inside,
            annular_formula=formula,
            annular_width=inside + v["shell_thickness"] + projection,
        )
        if v["annular_thickness"] < 6.0 + v["corrosion_allowance"]:
            ctx.warn("thin_annular", "The annular plates are thinner than the bottom plates have to be.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 tank bottom and annular plate width",
        version="1.0.0",
        summary=(
            "Smallest bottom plate thickness, plate diameter and centre rise of a tank bottom, and the radial width of the annular "
            "plates under the shell."
        ),
        keywords=(
            "annular bottom plate width",
            "tank bottom thickness",
            "annular plate",
            "bottom plate projection",
            "tank bottom rise",
            "罐底板厚度",
            "环形边缘板宽度",
            "边缘板",
            "罐底坡度 起拱",
        ),
        inputs=(
            DIAMETER,
            positive("shell_thickness", "Nominal thickness of the bottom shell course.", "mm", "t_s"),
            optional_zero(
                "corrosion_allowance", "Corrosion allowance of the bottom.", "mm", "CA", "no allowance given"
            ),
            Param(
                "projection",
                "Width of the bottom plate outside the shell.",
                unit="mm",
                symbol="a",
                default=50.0,
                default_reason="the smallest projection of API 650, 5.4.2",
                hard_min=0.0,
            ),
            Param(
                "bottom_slope",
                "Slope of the bottom, upwards to the centre.",
                unit="percent",
                symbol="s",
                default=100.0 / 120.0,
                default_reason="1:120, the smallest slope of API 650, 5.4.4 for a bottom that needs one",
                hard_min=0.0,
                hard_max=100.0,
            ),
            positive(
                "annular_thickness",
                "Thickness of the annular plates, from Table 5-1a of API 650. Leave out for a bottom without them.",
                "mm",
                "t_b",
                required=False,
            ),
            positive("liquid_level", "Design liquid level, for the annular plates.", "m", "H", required=False),
            positive(
                "specific_gravity", "Specific gravity of the liquid, for the annular plates.", None, "G", required=False
            ),
        ),
        outputs=(
            Output("bottom_thickness", "Smallest nominal thickness of the bottom plates.", "mm", "t_min"),
            Output("bottom_diameter", "Outside diameter of the bottom.", "m", "D_b"),
            Output("centre_rise", "Rise of the bottom from the shell to the centre.", "mm", "h"),
            Output("annular_inside", "Smallest width of the annular plates inside the shell.", "mm", "L_i"),
            Output("annular_formula", "Width inside the shell from the liquid load.", "mm", "L_f"),
            Output("annular_width", "Smallest whole width of the annular plates.", "mm", "L"),
        ),
        formulas=(
            "t_min = 6 mm + CA",
            "D_b = D + t_s + 2·a, h = s·D/2",
            "L_f = 215·t_b/√(H·G), t_b in mm, H in m",
            "L_i = max(600 mm, L_f), L = L_i + t_s + a",
        ),
        assumptions=(
            "D is the diameter at the centreline of the bottom course.",
            "The annular plates lie on an even foundation over their full width.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "The thickness of the annular plates depends on the stress in the bottom course; take it from the table of the standard.",
            "Annular plates are needed for shells of Group IV to VI steels with higher stresses, API 650, 5.5.1.",
            "Earthquake and wind overturning can ask for wider or thicker plates under the shell.",
        ),
        sources=(
            api650(
                "5.4.1, 5.4.2, 5.4.4 and 5.5.2",
                "Smallest thickness, projection and slope, and the radial width in SI units.",
            ),
        ),
        related=("mechanical/T-2001", "mechanical/T-2003", "mechanical/T-5101"),
        formula=_formula,
    )
)
