"""mechanical/R-1004 — Bond stress and slip of ribbed bars (GB/T 50010)."""

from __future__ import annotations

import math
from itertools import pairwise

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    SCOPE,
    gb50010,
)

CALC_ID = "mechanical/R-1004"


def _formula(v, ctx):
    pull, d, slip = v["tensile_strength"], v["bar_diameter"], v["slip"]
    points = ((0.0, 0.0), (0.025 * d, 2.5 * pull), (0.04 * d, 3.0 * pull), (0.55 * d, pull))

    def curve(s):
        for (s0, t0), (s1, t1) in pairwise(points):
            if s <= s1:
                return t0 + (t1 - t0) * (s - s0) / (s1 - s0)
        return points[-1][1]

    names = ("linear_slope", "split_slope", "falling_slope")
    result = {n: (t1 - t0) / (s1 - s0) for n, ((s0, t0), (s1, t1)) in zip(names, pairwise(points), strict=True)}
    if v["largest_slip"] is None:
        stress = curve(slip)
    else:
        far = v["largest_slip"]
        if slip > far:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: slip is above largest_slip.",
                hint="Leave out largest_slip while the slip still grows.",
            )
        top = curve(far)
        rest = far - top / result["linear_slope"]
        result |= {"unload_stress": top, "rest_slip": max(rest, 0.0)}
        if slip < rest * (1.0 - 1e-12):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: at this slip the bond stress is already back at zero.",
                hint=f"The curve covers slips down to {rest:.4g} mm. The code has no rule for the other direction.",
            )
        stress = max(top + result["linear_slope"] * (slip - far), 0.0)
    result |= {
        "bond_stress": stress,
        "bond_force": math.pi * d * stress,
        "split_stress": points[1][1],
        "split_slip": points[1][0],
        "peak_stress": points[2][1],
        "peak_slip": points[2][0],
        "rest_stress": points[3][1],
        "last_slip": points[3][0],
    }
    if max(slip, v["largest_slip"] or 0.0) > points[2][0] * (1.0 + 1e-12):
        ctx.warn("past_the_peak", "The slip is past the peak of the curve. The bond gets weaker as the bar slips on.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bond stress and slip of ribbed bars (GB/T 50010)",
        version="1.0.0",
        summary="Bond stress between concrete and a hot-rolled ribbed bar for a given slip, for loading and unloading, to GB/T 50010, C.3.",
        keywords=(
            "bond slip",
            "bond stress",
            "ribbed bar",
            "nonlinear analysis",
            "interface",
            "粘结滑移",
            "粘结应力",
            "本构关系",
            "带肋钢筋",
            "钢筋与混凝土粘结",
        ),
        inputs=(
            positive(
                "tensile_strength",
                "Tensile strength of the concrete: design, characteristic or mean value, as the analysis needs.",
                "MPa",
                "f_t,r",
            ),
            positive("bar_diameter", "Diameter of the bar.", "mm", "d"),
            not_negative("slip", "Slip between bar and concrete.", "mm", "s"),
            positive("largest_slip", "Unloading: slip at which the unloading began.", "mm", "s_un", False),
        ),
        outputs=(
            Output("bond_stress", "Bond stress at this slip.", "MPa", "τ"),
            Output("bond_force", "Bond force per length of the bar.", "N/mm", "q_b"),
            Output("peak_stress", "Highest bond stress.", "MPa", "τ_u"),
            Output("peak_slip", "Slip at the highest stress.", "mm", "s_u"),
            Output("split_stress", "Stress at which the concrete starts to split.", "MPa", "τ_cr"),
            Output("split_slip", "Slip at this point.", "mm", "s_cr"),
            Output("rest_stress", "Stress that remains for large slips.", "MPa", "τ_r"),
            Output("last_slip", "Slip from which this stress holds.", "mm", "s_r"),
            Output("linear_slope", "Slope of the first part.", "MPa/mm", "k_1"),
            Output("split_slope", "Slope up to the peak.", "MPa/mm", "k_2"),
            Output("falling_slope", "Slope after the peak.", "MPa/mm", "k_3"),
            Output("unload_stress", "Stress at which the unloading began.", "MPa", "τ_un"),
            Output("rest_slip", "Slip that remains when the stress is back at zero.", "mm", "s_0"),
        ),
        formulas=(
            "τ_cr = 2.5·f_t,r at s_cr = 0.025·d",
            "τ_u = 3·f_t,r at s_u = 0.04·d",
            "τ_r = f_t,r from s_r = 0.55·d on",
            "straight lines between these points with the slopes k_1, k_2, k_3",
            "unloading: τ = τ_un + k_1·(s − s_un)",
            "q_b = π·d·τ",
        ),
        assumptions=("The bar has ribs and enough concrete and ties around it, as the code asks for.",),
        limitations=(
            SCOPE,
            "Only for hot-rolled ribbed bars. Plain bars hold much less.",
            "This is a mean curve for an analysis with bond elements. For the length of an anchorage use mechanical/R-6403 or the rules of 8.3.",
        ),
        sources=(gb50010("C.3.1", "Bond stress and slip."),),
        related=(
            "mechanical/R-1003",
            "mechanical/R-1001",
        ),
        formula=_formula,
    )
)
