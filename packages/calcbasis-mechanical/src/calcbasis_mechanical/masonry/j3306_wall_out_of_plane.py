"""mechanical/J-3306 — reinforced block wall under a load off its middle plane (JGJ/T 14)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GROUTED_STRENGTH, jgj14, overloaded, scope_error

CALC_ID = "mechanical/J-3306"


def _formula(v, ctx):
    off, slender = v["eccentricity"] / v["thickness"], 1000.0 * v["height"] / v["thickness"]
    if off >= 0.5:
        raise scope_error(
            CALC_ID, "the load stands outside the wall.", "Give an eccentricity below half the thickness."
        )
    if slender > 30.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, f"the slenderness of {slender:.4g} is above 30.", "Use a thicker wall.")
    if off > 80.0 / 190.0 * (1.0 + 1e-9):
        ctx.warn("beyond_tests", "The tests behind the formula end at an eccentricity of 80 mm in walls of 190 mm.")
    axial = 1.0 / (1.0 + 0.001 * slender**2)
    factor = 1.0 / (1.0 + 2.5 * (off + math.sqrt((1.0 / axial - 1.0) / 2.5)) ** 2)
    section = v["strength"] * v["thickness"] * v["length"] + 0.8 * v["bar_strength"] * v["bar_area"]
    capacity = factor * section / 1000.0
    return {
        "capacity": capacity,
        "utilization": overloaded(v, ctx, capacity),
        "factor": factor,
        "axial_factor": axial,
        "slenderness": slender,
        "eccentricity_ratio": off,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reinforced block wall under a load off its middle plane (JGJ/T 14)",
        version="1.0.0",
        summary="Load that a wall of reinforced grouted blocks carries when the load stands off the middle of its thickness, for example from a floor or a beam on one side.",
        keywords=(
            "reinforced block masonry",
            "配筋砌块砌体",
            "配筋砌块剪力墙",
            "out-of-plane",
            "eccentric load",
            "slenderness",
            "平面外",
            "出平面",
            "偏心受压",
            "配筋小砌块砌体",
            "JGJ/T 14",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            Param("force", "Design axial force.", unit="kN", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "eccentricity",
                "Distance of the load from the middle of the thickness.",
                unit="mm",
                symbol="e",
                hard_min=0.0,
            ),
            Param(
                "thickness", "Thickness b of the wall.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "length",
                "Length of the wall that carries the load: the wall itself for a load along it, for a beam its width and 200 mm on each side.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Effective height, usually the height of the storey.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GROUTED_STRENGTH,
            Param(
                "bar_area",
                "Area of the vertical bars in this length, held by ties. Without ties give 0.",
                unit="mm**2",
                symbol="A_s'",
                hard_min=0.0,
            ),
            Param(
                "bar_strength",
                "Design strength of the bars in compression.",
                unit="MPa",
                symbol="f_y'",
                required=False,
                default=360.0,
                default_reason="HRB400 bars",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("capacity", "Load that the wall carries.", "kN", "N_u"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("factor", "Factor for eccentricity and slenderness.", "1", "φ_g"),
            Output("axial_factor", "Factor for a load in the middle.", "1", "φ_0g"),
            Output("slenderness", "Height over thickness.", "1", "β"),
            Output("eccentricity_ratio", "Eccentricity over the thickness.", "1", "e/b"),
        ),
        formulas=(
            "N ≤ N_u = φ_g·(f_g·b·h + 0.8·f_y'·A_s')",
            "φ_g = 1/{1 + 2.5·[e/b + √((1/φ_0g - 1)/2.5)]²}",
            "φ_0g = 1/(1 + 0.001·β²), β = H_0/b",
        ),
        assumptions=(
            "All cavities are grouted, and one bar stands in the middle of the thickness.",
            "The same height is held at top and bottom.",
        ),
        limitations=(
            "Follows JGJ/T 14-2011. GB 50003, 9.2.3, uses the plain formula of its section 5 with f_g instead (mechanical/J-2001) and gives lower loads.",
            "The text of 6.2.6 calls e the distance to the pressed edge. The formula, its derivation and the tests in the commentary take it from the middle of the wall, as here.",
            "The commentary bases the formula on 20 tests only.",
        ),
        sources=(jgj14("6.2.6", "Equation 6.2.6 with φ_g and φ_0g, and the tests in its commentary."),),
        related=(
            "mechanical/J-1003",
            "mechanical/J-2001",
            "mechanical/J-3301",
            "mechanical/J-3302",
        ),
        formula=_formula,
    )
)
