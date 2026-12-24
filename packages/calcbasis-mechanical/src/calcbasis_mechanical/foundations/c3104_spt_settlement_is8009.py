"""mechanical/C-3104 — Settlement of a footing on sand from blow counts (IS 8009)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._gb import SCOPE_FREE as SCOPE
from ._gb import is8009, not_negative, positive

CALC_ID = "mechanical/C-3104"

BLOWS = (5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60)
UNIT = (0.1662, 0.04035, 0.02271, 0.01561, 0.01211, 0.00996, 0.0084, 0.00699, 0.00622, 0.00558, 0.00497, 0.00453)
WIDTHS = (1.5, 2.5, 3.5, 4.5, 5.5, 6.0)
SHAPE = (0.738, 0.868, 0.9375, 0.977, 1.0, 1.01)


def _between(x, xs, ys):
    for x1, x2, y1, y2 in zip(xs, xs[1:], ys, ys[1:], strict=False):
        if x <= x2:
            return y1 + (y2 - y1) * (x - x1) / (x2 - x1)
    return ys[-1]


def _formula(v, ctx):
    blows, width, pressure, water = v["blows"], v["width"], v["pressure"], v["water_depth"]
    if not 5.0 <= blows <= 60.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the chart covers 5 to 60 blows.",
            hint="Below 5 blows the sand is very loose; improve it. Above 60 use the value for 60.",
        )
    if not 1.5 <= width <= 6.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the chart covers widths of 1.5 to 6 m.",
            hint="For wider bases use C-3102 or C-3103.",
        )
    unit = 1000.0 * math.exp(_between(math.log(blows), [math.log(n) for n in BLOWS], [math.log(s) for s in UNIT]))
    unit *= _between(width, WIDTHS, SHAPE)
    factor = 1.0 if water is None else min(0.5 + 0.5 * water / width, 1.0)
    dry = unit * pressure / 98.0665
    result = {"settlement": dry / factor, "dry_settlement": dry, "unit_settlement": unit, "water_factor": factor}
    if v["allowed_settlement"] is not None:
        result["pressure_for_settlement"] = v["allowed_settlement"] * factor / unit * 98.0665
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Settlement of a footing on sand from blow counts (IS 8009)",
        version="1.0.0",
        summary="Settlement of a footing on sand from the corrected blow count and the width of the base, from the chart of IS 8009 (Part 1):1976, with the correction for ground water.",
        keywords=(
            "印度规范砂土上基础沉降",
            "砂土上基础沉降",
            "SPT settlement",
            "standard penetration test",
            "settlement of sand",
            "footing on sand",
            "Peck chart",
            "water table correction",
            "IS 8009",
            "标贯沉降",
            "砂土地基沉降",
            "标准贯入",
            "地下水修正",
            "印度规范",
        ),
        inputs=(
            positive(
                "blows",
                "Blows of the standard penetration test for 0.3 m, corrected for the overburden and for fine sand below water (C-1202).",
                "1",
                "N",
            ),
            positive("width", "Width of the base.", "m", "B"),
            positive("pressure", "Net pressure at the base.", "kPa", "p"),
            not_negative(
                "water_depth",
                "Depth of the ground water below the base. Leave it out when the water is always deeper than the base width below the base.",
                "m",
                "d_w",
                False,
            ),
            positive("allowed_settlement", "Settlement for which the pressure is wanted.", "mm", "s_a", False),
        ),
        outputs=(
            Output("settlement", "Settlement of the footing.", "mm", "s"),
            Output("dry_settlement", "Settlement without ground water.", "mm", "s_d"),
            Output("unit_settlement", "Settlement on dry sand under 98.07 kPa (1 kgf/cm²).", "mm", "s_u"),
            Output("water_factor", "Factor for the ground water.", "1", "W"),
            Output("pressure_for_settlement", "Pressure that gives the allowed settlement.", "kPa", "p_a"),
        ),
        formulas=(
            "s_u = c(N)·f(B) from Figure 9",
            "s_d = s_u·p/98.07 kPa",
            "W = 0.5 + 0.5·d_w/B, at most 1",
            "s = s_d/W",
            "p_a = 98.07 kPa·s_a·W/s_u",
        ),
        assumptions=(
            "The settlement grows in a straight line with the pressure.",
            "The curves of Figure 9 were read to about two percent, for narrow bases on loose sand up to ten percent on the safe side. Between them the settlement is linear on a logarithmic scale.",
        ),
        limitations=(
            SCOPE,
            "For sand without cohesion. The first print of the standard says to multiply by the water factor; its amendment corrects this to dividing, as done here.",
            "The pressure must also be safe against shear failure (C-2304).",
        ),
        sources=(is8009("9.1.4, Figure 9 and amendment", "Chart of the settlement and the factor for the water."),),
        related=(
            "mechanical/C-3103",
            "mechanical/C-3102",
            "mechanical/C-2305",
            "mechanical/C-1202",
        ),
        formula=_formula,
    )
)
