"""mechanical/Q-2010 — motor overload check over the pump curve."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, G, scope_error

CALC_ID = "mechanical/Q-2010"


def _formula(v, ctx):
    powers = [
        (
            v["density"] * G * p["flow"] / 3600.0 * p["head"] / (p["efficiency"] * v["drive_efficiency"]) / 1000.0,
            p["flow"],
        )
        for p in v["points"]
    ]
    largest, flow = max(powers)
    if largest <= 0.0:
        raise scope_error(CALC_ID, "no point has both a flow and a head.", "Give points with flow above zero.")
    allowed = (1.0 - v["reserve"]) * v["motor_rating"]
    if largest > allowed * (1.0 + 1e-9):
        ctx.warn(
            "motor_overloaded",
            f"At {flow:.4g} m³/h the pump needs {largest:.4g} kW, above the {allowed:.4g} kW that are allowed.",
        )
    if flow == max(p["flow"] for p in v["points"]):
        ctx.warn("power_still_rising", "The power is largest at the last point: it may rise further beyond it.")
    return {
        "largest_power": largest,
        "flow_at_largest": flow,
        "motor_load": largest / v["motor_rating"],
        "allowed_density": v["density"] * allowed / largest,
        "least_rating": largest / (1.0 - v["reserve"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Motor overload check over the pump curve",
        version="1.0.0",
        summary="Shaft power at each point of a pump curve, the largest one, the load of the motor there and the highest density of the liquid that the motor can still drive.",
        keywords=(
            "motor overload",
            "non-overloading pump",
            "end of curve power",
            "runout power",
            "liquid density motor",
            "电机超功率",
            "电机过载",
            "曲线末端",
            "轴功率最大值",
            "密度变化",
        ),
        inputs=(
            Param(
                "points",
                "Points of the pump curve, up to the largest flow that can occur.",
                kind="table",
                fields=(
                    Param("flow", "Flow of the point.", unit="m**3/h", hard_min=0.0),
                    Param("head", "Head at that flow.", unit="m", hard_min=0.0),
                    Param(
                        "efficiency",
                        "Efficiency at that flow. Leave points at zero flow out.",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=1.0,
                    ),
                ),
                min_rows=2,
                max_rows=50,
            ),
            Param(
                "density",
                "Highest density of the liquid, for example at a cold start.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "motor_rating",
                "Rated output of the motor.",
                unit="kW",
                symbol="P_N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reserve",
                "Share of the rating that shall stay free.",
                symbol="r",
                required=False,
                default=0.0,
                default_reason="motor may run at its rating",
                hard_min=0.0,
                hard_max=0.9,
            ),
            Param(
                "drive_efficiency",
                "Efficiency of belt or gear.",
                symbol="η_d",
                required=False,
                default=1.0,
                default_reason="direct drive",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("largest_power", "Largest power that the motor must give over the points.", "kW", "P_x"),
            Output("flow_at_largest", "Flow at that point.", "m**3/h", "Q_x"),
            Output("motor_load", "That power over the rating.", "1", "r_m"),
            Output("allowed_density", "Density at which the motor reaches the allowed power.", "kg/m**3", "ρ_a"),
            Output("least_rating", "Least rating of a motor for all points with the reserve.", "kW", "P_r"),
        ),
        formulas=(
            "P_i = ρ·g·Q_i·H_i/(η_i·η_d), P_x = max P_i",
            "r_m = P_x/P_N, P_r = P_x/(1 − r)",
            "ρ_a = ρ·(1 − r)·P_N/P_x",
        ),
        assumptions=("Head and efficiency do not depend on the density.",),
        limitations=(
            "Only the given points are checked, so give enough of them near the end of the curve.",
            "A viscous liquid needs more power; correct the curve first.",
            "Axial pumps need the most power at zero flow, which this form of the points cannot show.",
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/P-338",
            "mechanical/P-341",
            "mechanical/Q-1201",
        ),
        formula=_formula,
    )
)
