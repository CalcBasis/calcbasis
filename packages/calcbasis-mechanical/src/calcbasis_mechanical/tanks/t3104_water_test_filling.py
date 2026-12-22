"""mechanical/T-3104 — filling time and settlement points of the water test (API 650, 7.3.6)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DIAMETER, OTHER_EDITIONS, api650, plan_area, positive

CALC_ID = "mechanical/T-3104"
THICK = 22.0  # mm


def _formula(v, ctx):
    d, height, level = v["diameter"], v["shell_height"], v["test_level"]
    if level > height * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the test water stands above the shell.",
            hint="test_level and shell_height are both measured from the tank bottom.",
        )
    if v["top_course_height"] >= height:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the top course is as high as the whole shell.",
            hint="top_course_height is the height of the uppermost ring of plates.",
        )
    if v["bottom_thickness"] < THICK:
        zones = ((height - v["top_course_height"], 0.46), (height, 0.30))
    else:
        zones = ((height / 3.0, 0.46), (2.0 * height / 3.0, 0.30), (height, 0.23))
    area = plan_area(d)
    pump = math.inf if v["pump_flow"] is None else v["pump_flow"] / area
    time, below, slowest = 0.0, 0.0, 1.0
    for top, rate in zones:
        depth = min(level, top) - below
        if depth <= 0.0:
            break
        time, below, slowest = time + depth / min(rate, pump), top, rate
    around = math.pi * d
    points = max(8, math.ceil(around / 10.0 - 1e-9))
    lines = max(4, math.ceil(around / 20.0 - 1e-9))
    allowed = 13.0 * around / points / 10.0
    result = {
        "filling_time": time,
        "test_time": time + v["holding_time"],
        "largest_flow": 0.46 * area,
        "final_flow": slowest * area,
        "water_volume": area * level,
        "settlement_points": float(points),
        "point_spacing": around / points,
        "allowed_difference": allowed,
        "bottom_lines": float(lines),
    }
    use = []
    if v["measured_difference"] is not None:
        use.append(v["measured_difference"] / allowed)
    if v["measured_settlement"] is not None:
        use.append(v["measured_settlement"] / 50.0)
    if use:
        result["utilization"] = 100.0 * max(use)
        if max(use) > 1.0 + 1e-9:
            ctx.warn("stop_filling", "Stop filling and report the settlement to the purchaser before going on.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 water test filling and settlement points",
        version="1.0.0",
        summary="Shortest time to fill a new tank for the water test, the pump flow, the number of settlement points around the shell and the settlement at which filling has to stop, by API 650, 7.3.6.",
        keywords=(
            "tank hydrostatic test filling rate",
            "API 650 7.3.6 water filling rate",
            "settlement measurement points tank",
            "how long to fill tank hydrotest",
            "储罐充水试验",
            "充水速度",
            "沉降观测点数量",
            "基础沉降观测",
        ),
        inputs=(
            DIAMETER,
            positive("shell_height", "Height of the shell.", "m", "H_s"),
            positive("test_level", "Water level at the end of filling.", "m", "H_t"),
            positive("bottom_thickness", "Thickness of the bottom course.", "mm", "t_1"),
            positive("top_course_height", "Height of the top course.", "m", "h_n"),
            positive(
                "pump_flow", "Flow of the water supply. Unlimited if not given.", "m**3/hour", "Q", required=False
            ),
            Param(
                "holding_time",
                "Time with full water before the last reading.",
                unit="hour",
                symbol="T_h",
                default=24.0,
                default_reason="the smallest value of 7.3.6.5",
                hard_min=24.0,
            ),
            positive(
                "measured_difference",
                "Largest measured settlement difference of two neighbouring points.",
                "mm",
                "Δs",
                required=False,
            ),
            positive("measured_settlement", "Measured even settlement of the tank.", "mm", "s", required=False),
        ),
        outputs=(
            Output("filling_time", "Shortest filling time.", "hour", "T_f"),
            Output("test_time", "Filling and holding together.", "hour", "T"),
            Output("largest_flow", "Largest flow, in the lower part of the tank.", "m**3/hour", "Q_max"),
            Output("final_flow", "Largest flow at the end of filling.", "m**3/hour", "Q_end"),
            Output("water_volume", "Water for the test.", "m**3", "V"),
            Output("settlement_points", "Smallest number of points around the shell.", "1", "n"),
            Output("point_spacing", "Distance of the points around the shell.", "m", "s_n"),
            Output("allowed_difference", "Settlement difference of neighbouring points to report.", "mm", "Δs_a"),
            Output("bottom_lines", "Smallest number of diameters to measure on the bottom.", "1", "n_d"),
            Output("utilization", "Measured settlement over the limit.", "percent", "η"),
        ),
        formulas=(
            "t_1 < 22 mm: 0.46 m/h below the top course, 0.30 m/h in it; t_1 ≥ 22 mm: 0.46, 0.30 and 0.23 m/h in the lower, middle and upper third",
            "T_f = Σ Δh_i/min(v_i, Q/A), T = T_f + T_h, A = π/4·D², V = A·H_t",
            "n = max(8, π·D/10 m rounded up), s_n = π·D/n, n_d = max(4, π·D/20 m rounded up)",
            "Δs_a = 13 mm·s_n/10 m, η = max(Δs/Δs_a, s/50 mm)",
        ),
        assumptions=(
            "Filling goes on while the levels are read. That is allowed as long as the water rises less than 300 mm meanwhile.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "The rates apply where the purchaser asks for settlement readings. Soft ground needs a slower plan from a soil engineer.",
            "Read before filling, at 1/4, 1/2 and 3/4 of the test level, after at least 24 h at full level, and after emptying.",
            "On the bottom, measure at most every 3 m along each diameter.",
            "Air has to get into the tank while it is emptied; see mechanical/T-5205 for vacuum on the bottom.",
        ),
        sources=(
            api650("7.3.6.5, 7.3.6.6 and 7.3.6.8", "Filling rates, measuring points and the settlement to report."),
        ),
        related=("mechanical/T-7008", "mechanical/T-7010", "mechanical/T-1001"),
        formula=_formula,
    )
)
