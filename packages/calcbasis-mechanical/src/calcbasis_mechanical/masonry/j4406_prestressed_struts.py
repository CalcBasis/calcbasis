"""mechanical/J-4406 — brick column strengthened with prestressed steel struts (GB 50702)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    MORTAR_FACTOR,
    MORTAR_RANGE,
    OLD_STRENGTH,
    STRENGTHENING_SCOPE,
    buckling,
    gb50003,
    gb50702,
    scope_error,
)

CALC_ID = "mechanical/J-4406"


def _formula(v, ctx):
    if v["mortar"] == "fresh":
        raise scope_error(CALC_ID, "the old column has hardened mortar.", "Choose M5_or_more or M2.5.")
    area, strength = v["width"] * v["depth"], v["steel_strength"]
    slender = 1000.0 * v["effective_height"] / min(v["width"], v["depth"])
    factor = buckling(slender, 0.0, MORTAR_FACTOR[v["mortar"]])[1]
    old = factor * v["strength"] * area / 1000.0
    weak = min(v["stability_factor"], factor)
    resistance = old + weak * strength * v["steel_area"] / 1000.0
    extra = max(v["force"] - old, 0.0)
    if v["force"] > resistance * (1.0 + 1e-9):
        ctx.warn("overloaded", "The force is larger than the resistance.")
    share, slack = v["prestress"] / strength, 1e-9
    if not 0.4 - slack <= share <= 0.7 + slack:
        ctx.warn("prestress", "The prestress must lie between 0.4 and 0.7 times the strength of the steel.")
    if share > v["erection_factor"] + slack:
        ctx.warn("erection", "The struts may buckle while they are tensioned: lower the prestress or brace them.")
    return {
        "utilization": v["force"] / resistance,
        "resistance": resistance,
        "old_resistance": old,
        "strut_force": extra,
        "strut_resistance": v["stability_factor"] * strength * v["steel_area"] / 1000.0,
        "needed_area": 1000.0 * extra / (weak * strength),
        "masonry_factor": factor,
        "slenderness": slender,
        "pull": 500.0 * v["strut_length"] * math.sqrt(2.0 * v["prestress"] / (0.9 * v["steel_modulus"]))
        + v["end_compression"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Brick column strengthened with prestressed steel struts (GB 50702)",
        version="1.0.0",
        summary="Central load on a brick column with two pairs of prestressed steel angles: resistance, area of the struts, and how far to pull them in for the prestress.",
        keywords=(
            "prestressed struts",
            "external struts",
            "steel angles",
            "brick column",
            "预应力撑杆",
            "外加预应力撑杆",
            "砖柱加固",
            "横向张拉量",
            "masonry strengthening",
            "retrofit",
            "GB 50702",
            "砌体加固",
            "加固",
        ),
        inputs=(
            Param(
                "force",
                "Design axial force after strengthening.",
                unit="kN",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Smaller side of the brick column.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Larger side of the brick column.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_height",
                "Effective height of the column.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            OLD_STRENGTH,
            MORTAR_RANGE,
            Param(
                "steel_area",
                "Area of all angles of the struts together.",
                unit="mm**2",
                symbol="A_p'",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_strength",
                "Design compressive strength of the angles.",
                unit="MPa",
                symbol="f_py'",
                required=False,
                default=215.0,
                default_reason="steel Q235 up to 16 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stability_factor",
                "Stability factor of the finished frame of struts as a built-up column (GB 50017).",
                symbol="φ_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "erection_factor",
                "Stability factor of the struts while they are tensioned (GB 50017).",
                symbol="φ_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "prestress",
                "Compressive stress that the tensioning gives the struts.",
                unit="MPa",
                symbol="σ_p'",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strut_length",
                "Full vertical length of the struts.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_modulus",
                "Modulus of elasticity of the steel.",
                unit="MPa",
                symbol="E_a",
                required=False,
                default=206000.0,
                default_reason="structural steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_compression",
                "Shortening between the end plates and the concrete above, usually 5 to 7 mm.",
                unit="mm",
                symbol="δ",
                required=False,
                default=6.0,
                default_reason="middle of 5 to 7 mm",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("resistance", "Axial resistance of the strengthened column.", "kN", "N_R"),
            Output("old_resistance", "Axial resistance of the old column.", "kN", "N_m"),
            Output("strut_force", "Force that the struts have to take.", "kN", "N_1"),
            Output("strut_resistance", "Resistance of the struts.", "kN", "N_p"),
            Output("needed_area", "Smallest area of the struts for the force.", "mm**2", "A_min"),
            Output("masonry_factor", "Stability factor of the old column.", "1", "φ_0"),
            Output("slenderness", "Slenderness of the old column.", "1", "β"),
            Output("pull", "Distance to pull in the struts at mid-height.", "mm", "w"),
        ),
        formulas=(
            "N_m = φ_0·f_m0·A_m0, N_1 = N - N_m",
            "N_1 ≤ N_p = φ_a·f_py'·A_p'",
            "N ≤ φ_0·(f_m0·A_m0 + f_py'·A_p')",
            "N_R = N_m + min(φ_a, φ_0)·f_py'·A_p', U = N/N_R",
            "φ_0 = 1/(1 + α·β²), β = H_0/b",
            "0.4·f_py' ≤ σ_p' ≤ 0.7·f_py', σ_p' ≤ φ_1·f_py'",
            "w = 0.5·L·√(2·σ_p'/(0.9·E_a)) + δ",
        ),
        assumptions=(
            "Struts on two opposite sides, each a pair of angles bent at mid-height, pulled straight by bolts.",
        ),
        limitations=(
            STRENGTHENING_SCOPE,
            "Only for columns of ordinary fired brick under central load, in zones of intensity 6 or less and up to 60 °C.",
            "The column must be free of cracks and decay, with a cast concrete floor above.",
            "The force that the struts push up with must stay below 90 % of the dead load on the column.",
            "Eccentric load is allowed only for composite columns (8.2.2) and is not covered.",
        ),
        sources=(
            gb50702("8.1.2, 8.2.1, 8.2.3", "Equations 8.2.1-1 to 8.2.1-6."),
            gb50003("Appendix D, D.0.1", "Stability factor of the masonry column."),
        ),
        related=(
            "mechanical/J-2001",
            "mechanical/J-4401",
            "mechanical/J-4405",
        ),
        formula=_formula,
    )
)
