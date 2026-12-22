"""mechanical/M-4005 — centre distance and sum of the profile shifts of a gear pair."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import exactly_one, positive
from ._gear import (
    HELIX,
    INVOLUTE,
    IS_3756,
    MODULE,
    PRESSURE,
    gear,
    inverse_involute,
    involute,
    virtual_teeth,
)

CALC_ID = "mechanical/M-4005"


def conventional_limits(teeth: float) -> tuple[float, float]:
    """Lower and upper conventional limit for the sum of the profile shifts, IS 3756, 5.3 (teeth ≥ 20)."""
    upper = (100.0 + teeth) / 120.0 if teeth <= 80.0 else 1.5
    if teeth <= 40.0:
        return 0.0375 * (40.0 - teeth), upper
    return (0.005 * (40.0 - teeth) if teeth <= 160.0 else -0.6), upper


def recommended_limits(teeth: float) -> tuple[float, float]:
    """Lower and upper recommended limit for the sum of the profile shifts, IS 3756, 5.4 (teeth ≥ 20)."""
    return (0.025 * (60.0 - teeth) if teeth <= 60.0 else 0.0), 1.0


def _formula(v, ctx):
    data = {**v, "profile_shift": 0.0}
    first, second = gear(CALC_ID, data, "teeth_1"), gear(CALC_ID, data, "teeth_2")
    middle = (first.d + second.d) / 2.0
    total = first.z + second.z
    if exactly_one(CALC_ID, v, "centre_distance", "shift_sum") == "centre_distance":
        a = v["centre_distance"]
        if a <= middle * math.cos(first.alpha_t):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: at {a:.6g} mm the base circles overlap.",
                hint=f"The centre distance has to be more than {middle * math.cos(first.alpha_t):.6g} mm.",
            )
        angle = math.acos(middle * math.cos(first.alpha_t) / a)
        shifts = total * (involute(angle) - involute(first.alpha_t)) / (2.0 * math.tan(first.alpha_n))
    else:
        shifts = v["shift_sum"]
        value = involute(first.alpha_t) + 2.0 * shifts * math.tan(first.alpha_n) / total
        if value <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a sum of {shifts:g} is too negative for {total} teeth.",
                hint="Give a larger sum of the profile shift coefficients.",
            )
        angle = inverse_involute(value)
        a = middle * math.cos(first.alpha_t) / math.cos(angle)
    move = (a - middle) / first.m_n
    teeth = virtual_teeth(first) + virtual_teeth(second)
    if teeth < 20.0 * (1.0 - 1e-9):
        ctx.warn("few_teeth", f"The virtual teeth add up to {teeth:.3g}; IS 3756 asks for at least 20.")
    else:
        low, high = conventional_limits(teeth)
        least, most = recommended_limits(teeth)
        if not low - 1e-9 <= shifts <= high + 1e-9:
            ctx.warn(
                "shift_sum_out_of_limits",
                f"Σx = {shifts:.4g} is outside the limits {low:.3g} to {high:.3g} of IS 3756, 5.3.",
            )
        elif not least - 1e-9 <= shifts <= most + 1e-9:
            ctx.warn(
                "shift_sum_needs_check",
                f"Σx = {shifts:.4g} is outside the recommended range {least:.3g} to {most:.3g} of IS 3756, 5.4: check "
                "contact ratio, tip thickness and interference.",
            )
    return {
        "centre_distance_result": a,
        "shift_sum_result": shifts,
        "working_pressure_angle": math.degrees(angle),
        "reference_centre_distance": middle,
        "centre_distance_modification": move,
        "tip_shortening": shifts - move,
        "working_diameter_1": 2.0 * a * first.z / total,
        "working_diameter_2": 2.0 * a * second.z / total,
        "gear_ratio": second.z / first.z,
        "virtual_teeth_sum": teeth,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gear centre distance and sum of profile shifts",
        version="1.0.0",
        summary=(
            "The sum of the profile shift coefficients that two gears need to mesh without backlash at a given centre "
            "distance, or the centre distance for a given sum, with working pressure angle and tip shortening."
        ),
        keywords=(
            "gear centre distance",
            "center distance of gears",
            "profile shift sum",
            "addendum modification",
            "working pressure angle",
            "operating pressure angle",
            "tip shortening",
            "齿轮中心距",
            "变位系数",
            "总变位",
            "啮合角",
            "齿顶高变动系数",
        ),
        inputs=(
            MODULE,
            positive("teeth_1", "Number of teeth of the pinion.", None, "z_1"),
            positive("teeth_2", "Number of teeth of the gear.", None, "z_2"),
            HELIX,
            PRESSURE,
            positive(
                "centre_distance",
                "Centre distance wanted. Give this or the sum of the shifts.",
                "mm",
                "a",
                required=False,
            ),
            Param(
                "shift_sum",
                "Sum of the profile shift coefficients of the two gears.",
                unit="1",
                symbol="Σx",
                required=False,
                hard_min=-5.0,
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("centre_distance_result", "Centre distance without backlash.", "mm", "a"),
            Output("shift_sum_result", "Sum of the profile shift coefficients.", "1", "Σx"),
            Output("working_pressure_angle", "Transverse working pressure angle.", "deg", "α_wt"),
            Output("reference_centre_distance", "Centre distance without profile shift.", "mm", "a_d"),
            Output(
                "centre_distance_modification",
                "Change of the centre distance over the module.",
                "1",
                "y",
            ),
            Output(
                "tip_shortening",
                "Shortening of both addenda, over the module, that keeps the full tip clearance.",
                "1",
                "k",
            ),
            Output("working_diameter_1", "Working pitch diameter of the pinion.", "mm", "d_w1"),
            Output("working_diameter_2", "Working pitch diameter of the gear.", "mm", "d_w2"),
            Output("gear_ratio", "Teeth of the gear over teeth of the pinion.", "1", "u"),
            Output("virtual_teeth_sum", "Sum of the virtual numbers of teeth.", "1", "Σz_v", intermediate=True),
        ),
        formulas=(
            "a_d = m_n·(z_1 + z_2)/(2·cos β)",
            "cos α_wt = a_d·cos α_t/a",
            "Σx = (z_1 + z_2)·(inv α_wt − inv α_t)/(2·tan α_n)",
            "y = (a − a_d)/m_n, k = Σx − y",
            "d_w1 = 2·a·z_1/(z_1 + z_2)",
        ),
        assumptions=(
            "Flanks without backlash; the backlash comes from the tooth thickness allowances, not from the shifts.",
        ),
        limitations=(
            "How to divide the sum between the two gears is a separate question, see mechanical/M-4006.",
            "The limits for the sum are those of IS 3756 for a 20° basic rack.",
            "External gears with parallel axes.",
        ),
        sources=(IS_3756, INVOLUTE),
        related=("mechanical/M-4003", "mechanical/M-4006", "mechanical/M-4007"),
        formula=_formula,
    )
)
