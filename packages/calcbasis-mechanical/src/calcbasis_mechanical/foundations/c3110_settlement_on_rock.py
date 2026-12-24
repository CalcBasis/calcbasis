"""mechanical/C-3110 — Settlement of a footing on rock (FHWA)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec6, positive
from ._mass import between

CALC_ID = "mechanical/C-3110"
SCOPE = "Follows FHWA GEC 6 (FHWA-SA-02-054), 5.3.6. Use a modulus from tests where you have one."
# Table 5-12: shape and rigidity factors
LONG = (1.0, 1.5, 2.0, 3.0, 5.0, 10.0, 100.0)
RECTANGLE = {
    "centre": (1.12, 1.36, 1.52, 1.78, 2.10, 2.53, 4.00),
    "corner": (0.56, 0.67, 0.76, 0.88, 1.05, 1.26, 2.00),
    "short_side": (0.76, 0.89, 0.98, 1.11, 1.27, 1.49, 2.20),
    "long_side": (0.76, 0.97, 1.12, 1.35, 1.68, 2.12, 3.60),
    "average": (0.95, 1.15, 1.30, 1.52, 1.83, 2.25, 3.70),
}
CIRCLE = {"centre": 1.00, "corner": 0.64, "short_side": 0.64, "long_side": 0.64, "average": 0.85, "rigid": 0.79}


def _formula(v, ctx):
    width, point = v["width"], v["point"]
    if v["shape"] == "circle":
        shape = CIRCLE[point]
    else:
        length = v["length"] if v["length"] is not None else width
        ratio = length / width
        if ratio < 1.0 - 1e-9:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: length is shorter than width.", hint="width is the shorter side."
            )
        ratio = max(ratio, 1.0)
        if point == "rigid":
            if ratio > 1.0 + 1e-9:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the table has rigid footings only as squares and circles.",
                    hint="Use average for a rigid rectangle.",
                )
            shape = 0.99
        elif ratio > LONG[-1]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the length is more than 100 times the width.",
                hint="Use 100 times the width.",
            )
        else:
            shape = between(math.log(ratio), tuple(math.log(x) for x in LONG), RECTANGLE[point])
    reduced = max(0.0231 * v["rqd"] - 1.32, 0.15)
    modulus = reduced * v["intact_modulus"]
    settlement = shape * v["pressure"] * width * (1.0 - v["poisson_ratio"] ** 2) / (modulus * 1e6)
    result = {
        "settlement": 1000.0 * settlement,
        "mass_modulus": modulus,
        "modulus_factor": reduced,
        "shape_factor": shape,
    }
    limit = v["allowed_settlement"]
    if limit is not None:
        use = 100.0 * result["settlement"] / limit
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("settles_too_much", f"The settlement is {use:.4g} % of the limit.")
    if 0.0231 * v["rqd"] - 1.32 < 0.15 * (1.0 - 1e-9):
        ctx.warn(
            "poor_rock",
            "Below an RQD of 64 % the factor stays at 0.15. Very broken or weathered rock can be softer, so measure its modulus.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Settlement of a footing on rock (FHWA)",
        version="1.0.0",
        summary="Elastic settlement of a footing on rock from the modulus of the intact rock, reduced with the rock quality designation, to FHWA GEC 6, 5.3.6.",
        keywords=(
            "有裂缝的岩石 基础",
            "footing on cracked rock sink",
            "岩石上基础会沉多少",
            "settlement on rock",
            "footing on rock",
            "rock mass modulus",
            "RQD",
            "rock quality designation",
            "intact rock",
            "elastic settlement",
            "shape factor",
            "岩石地基沉降",
            "岩石地基变形",
            "岩石质量指标",
            "完整岩石弹性模量",
            "岩体模量",
            "基础沉降",
            "GEC 6",
        ),
        inputs=(
            positive("pressure", "Pressure that the load adds at the top of the rock.", "kPa", "Δσ_v"),
            positive("width", "Width of the footing, the shorter side, or its diameter.", "m", "B_f"),
            positive("length", "Length of a rectangle. Without it the footing is square.", "m", "L_f", False),
            Param(
                "shape",
                "Shape of the footing.",
                kind="choice",
                choices=("rectangle", "circle"),
                default="rectangle",
                default_reason="usual footing",
            ),
            Param(
                "point",
                "Where the settlement is wanted. centre to average hold for a flexible footing. corner is the edge of a circle. rigid is a stiff square or circle.",
                kind="choice",
                choices=("centre", "corner", "short_side", "long_side", "average", "rigid"),
                default="centre",
                default_reason="largest settlement",
            ),
            positive("intact_modulus", "Young's modulus of the intact rock.", "GPa", "E_IR"),
            Param("rqd", "Rock quality designation.", unit="percent", symbol="RQD", hard_min=0.0, hard_max=100.0),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the rock.",
                unit="1",
                symbol="ν",
                hard_min=0.0,
                hard_max=0.5,
                default=0.2,
                default_reason="about the mean of most rocks in the table; it changes the result little",
            ),
            positive("allowed_settlement", "Allowed settlement.", "mm", "δ_lim", False),
        ),
        outputs=(
            Output("settlement", "Settlement of the point.", "mm", "δ_v"),
            Output("mass_modulus", "Modulus of the rock mass.", "GPa", "E_m"),
            Output("modulus_factor", "Modulus of the mass over that of the intact rock.", "1", "α_E"),
            Output("shape_factor", "Factor for shape and place.", "1", "C_d"),
            Output("utilization", "Settlement over the limit.", "percent", "r_δ"),
        ),
        formulas=(
            "δ_v = C_d·Δσ_v·B_f·(1 − ν²)/(α_E·E_IR)",
            "α_E = max(0.0231·RQD − 1.32, 0.15)",
            "E_m = α_E·E_IR",
        ),
        assumptions=(
            "The rock is deep, even and elastic.",
            "Between two ratios of the table the factor is on a straight line over the logarithm of length over width.",
        ),
        limitations=(
            SCOPE,
            "Not for weathered rock that acts as a soil, for caves, or for open joints that close under load.",
            "The mean modulus of a rock type in the manual scatters widely; a factor of 2 in the settlement is possible.",
            "For the bearing capacity on rock see C-2209.",
        ),
        sources=(gec6("5.3.6, Equations 5-36 and 5-37, Table 5-12", "Settlement on rock."),),
        related=(
            "mechanical/C-3101",
            "mechanical/C-2209",
            "mechanical/C-2210",
        ),
        formula=_formula,
    )
)
