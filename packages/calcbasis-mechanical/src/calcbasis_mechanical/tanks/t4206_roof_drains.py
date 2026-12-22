"""mechanical/T-4206 — roof drains of an external floating roof (API 650, C.3.8)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, OTHER_EDITIONS, api650, plan_area, positive
from ._floating import RAIN, TANK_DIAMETER

CALC_ID = "mechanical/T-4206"
WIDE_ROOF = 36.0  # m


def _formula(v, ctx):
    d = v["tank_diameter"]
    area = plan_area(d)
    least = 3.0 if d <= WIDE_ROOF * (1.0 + 1e-9) else 4.0
    if v["nominal_size"] < least:
        ctx.warn("drain_too_small", f"The primary drain has to be at least NPS {least:g} for this roof.")
    rain = v["rainfall_rate"] / 1000.0 * area
    speed = math.sqrt(2.0 * GRAVITY * v["head"] / v["loss_coefficient"])
    drains = v["drains"] * math.pi / 4.0 * (v["inner_diameter"] / 1000.0) ** 2 * speed * 3600.0
    result = {
        "minimum_size": least,
        "rain_flow": rain,
        "drain_flow": drains,
        "utilization": 100.0 * rain / drains,
        "drain_velocity": speed,
        "carried_rainfall": drains / area * 1000.0,
    }
    left = max(rain - drains, 0.0)
    if rain > drains * (1.0 + 1e-9):
        ctx.warn("water_builds_up", "It rains faster than the drains can carry away.")
    if v["storm_duration"] is not None:
        result["water_depth"] = left * v["storm_duration"] / area * 1000.0
        if result["water_depth"] > RAIN * (1.0 + 1e-9):
            ctx.warn("above_design_rain", "More than 250 mm of water collects, the depth the buoyancy is designed for.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 Appendix C floating roof drains",
        version="1.0.0",
        summary="Rain that falls on an external floating roof against the flow through its roof drains, the smallest drain size of API 650, C.3.8.1, and the water that builds up in a storm.",
        keywords=(
            "floating roof drain size",
            "API 650 C.3.8 roof drains",
            "primary roof drain NPS",
            "rainwater floating roof tank",
            "浮顶排水管",
            "中央排水管口径",
            "浮顶积水",
        ),
        inputs=(
            TANK_DIAMETER,
            Param(
                "rainfall_rate",
                "Heaviest rainfall to be drained.",
                unit="mm/hour",
                symbol="i_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            Param(
                "drains",
                "Number of equal drain lines.",
                unit="1",
                symbol="n",
                whole=True,
                default=1,
                default_reason="one drain line",
                hard_min=1.0,
                hard_max=50.0,
            ),
            positive("nominal_size", "Nominal pipe size of the drain (NPS).", None, "NPS", hard_max=48.0),
            positive("inner_diameter", "Inner diameter of the drain pipe.", "mm", "d_i"),
            positive(
                "head",
                "Height of the roof sump above the free outlet, at the lowest roof position that counts.",
                "m",
                "h",
            ),
            Param(
                "loss_coefficient",
                "Sum of all loss coefficients of one line: entry, check valve, joints or hose, pipe friction f·L/d_i, and 1 for the outlet.",
                unit="1",
                symbol="K",
                hard_min=1.0,
                hard_max=10000.0,
            ),
            positive(
                "storm_duration", "Duration of this rain, for the water that builds up.", "hour", "t_s", required=False
            ),
        ),
        outputs=(
            Output("utilization", "Rain over drain flow.", "percent", "η"),
            Output("minimum_size", "Smallest nominal size of the primary drain (NPS).", "1", "NPS_min"),
            Output("rain_flow", "Rain on the full tank area.", "m**3/hour", "Q_r"),
            Output("drain_flow", "Flow through all drains.", "m**3/hour", "Q_d"),
            Output("drain_velocity", "Speed of the water in the drain.", "m/s", "v"),
            Output("carried_rainfall", "Rainfall the drains can just carry away.", "mm/hour", "i_d"),
            Output("water_depth", "Water that has built up at the end of the storm.", "mm", "h_w"),
        ),
        formulas=(
            "NPS_min = 3 for D ≤ 36 m, 4 above",
            "Q_r = i_r·π/4·D²",
            "v = √(2·g·h/K), Q_d = n·π/4·d_i²·v",
            "η = Q_r/Q_d, i_d = Q_d/(π/4·D²)",
            "h_w = max(Q_r − Q_d, 0)·t_s/(π/4·D²)",
        ),
        assumptions=("The drain runs full, and the outlet is open to the air. The valve at the shell is open.",),
        limitations=(
            OTHER_EDITIONS,
            "The rainfall rate comes from the purchaser or the weather service. The standard gives none.",
            "In practice the outlet valve is often kept closed. Then only the buoyancy helps; see mechanical/T-4201.",
            "Emergency drains of double-deck roofs (at least three, NPS 4) are not sized here.",
        ),
        sources=(
            api650(
                "C.3.8.1",
                "Smallest size of the primary roof drain for the roof diameter. The flow is ordinary pipe hydraulics.",
            ),
        ),
        related=("mechanical/T-4201", "mechanical/T-4202", "mechanical/L-1305"),
        formula=_formula,
    )
)
