"""mechanical/C-2405 — Distance of a footing from the edge of a slope (GB 50007)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, positive

CALC_ID = "mechanical/C-2405"


def _formula(v, ctx):
    b, d, slope = v["width"], v["depth"], v["slope_angle"]
    if b > 3.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the rule holds for a base of up to 3 m at right angles to the edge, not {b:g} m.",
            hint="Check the stability of the slope with a slip circle (GB 50007, 5.4.1).",
        )
    factor = 3.5 if v["footing"] == "strip" else 2.5
    formula = factor * b - d / math.tan(math.radians(slope))
    needed = max(formula, 2.5)
    if slope > 45.0 and v["slope_height"] > 8.0:
        ctx.warn("check_slope", "The slope is steeper than 45° and higher than 8 m: check its stability too (5.4.1).")
    result = {"needed_distance": needed, "formula_distance": formula, "utilization": None}
    if v["distance"] is not None:
        result["utilization"] = needed / v["distance"]
        if needed > v["distance"] * (1.0 + 1e-9):
            ctx.warn("too_close", f"The footing needs {needed:.3g} m to the edge and has {v['distance']:g} m.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Distance of a footing from the edge of a slope (GB 50007)",
        version="1.0.0",
        summary="Smallest horizontal distance between a strip or rectangular footing and the top edge of a stable slope, to GB 50007-2011, 5.4.2.",
        keywords=(
            "footing near slope",
            "slope edge distance",
            "setback",
            "坡顶基础",
            "坡肩距离",
            "边坡",
            "GB 50007",
        ),
        inputs=(
            Param(
                "footing",
                "Kind of footing.",
                kind="choice",
                choices=("strip", "rectangle"),
                default="strip",
                default_reason="needs the larger distance",
            ),
            positive("width", "Side of the base at right angles to the edge of the slope.", "m", "b"),
            positive("depth", "Depth of the base below the top of the slope.", "m", "d"),
            Param(
                "slope_angle",
                "Angle of the slope from the horizontal.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            positive("slope_height", "Height of the slope.", "m", "H_s"),
            positive(
                "distance",
                "Present distance from the outer edge of the base to the edge of the slope.",
                "m",
                "a_p",
                False,
            ),
        ),
        outputs=(
            Output(
                "needed_distance", "Smallest distance from the edge of the base to the edge of the slope.", "m", "a"
            ),
            Output("formula_distance", "Value of the formula, before the lower limit of 2.5 m.", "m", "a_1"),
            Output("utilization", "Needed over present distance, when distance is given.", "1", "η"),
        ),
        formulas=(
            "strip: a_1 = 3.5·b − d/tan β",
            "rectangle: a_1 = 2.5·b − d/tan β",
            "a = max(a_1, 2.5 m), η = a/a_p",
        ),
        assumptions=("The slope is stable by itself.",),
        limitations=(
            SCOPE,
            "When the distance cannot be kept, or the base is wider than 3 m, the stability has to be shown with a slip circle.",
        ),
        sources=(gb50007("5.4.2, expressions (5.4.2-1) and (5.4.2-2)", "Distance from the edge of a slope."),),
        related=(
            "mechanical/C-2101",
            "mechanical/C-2104",
        ),
        formula=_formula,
    )
)
