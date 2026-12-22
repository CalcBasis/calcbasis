"""mechanical/F-4301 — size of a directional valve for a single-rod cylinder."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS
from ._oil import positive

CALC_ID = "mechanical/F-4301"


def _formula(v, ctx):
    ratio = v["area_ratio"]
    pump = v["pump_flow"]
    thick = v["density"] / v["curve_density"]
    if v["direction"] == "extending":
        back = pump / ratio
        weight = 1.0 / ratio
    else:
        back = pump * ratio
        weight = ratio
    inlet = v["inlet_drop"] * (pump / v["curve_flow"]) ** 2 * thick
    outlet = v["return_drop"] * (back / v["curve_flow"]) ** 2 * thick
    at_pump = inlet + weight * outlet
    out = {
        "return_flow": back,
        "largest_port_flow": max(pump, back),
        "inlet_loss": inlet,
        "return_loss": outlet,
        "pressure_at_pump": at_pump,
        "power_loss": at_pump * pump / 600.0,
    }
    if v["flow_limit"] is not None:
        out["use_of_limit"] = out["largest_port_flow"] / v["flow_limit"]
        if out["use_of_limit"] > 1.0 + 1e-9:
            ctx.warn(
                "above_flow_limit", "A port carries more than the valve can switch: the spool may stay where it is."
            )
    allowed = v["allowed_loss"]
    if allowed is not None:
        if at_pump <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: without a drop in the curve there is nothing to size. No result is returned.",
                hint="Give inlet_drop and return_drop from the curves of the valve.",
            )
        out["largest_pump_flow"] = pump * math.sqrt(allowed / at_pump)
        out["needed_curve_flow"] = v["curve_flow"] * math.sqrt(at_pump / allowed)
        if at_pump > allowed * (1.0 + 1e-9):
            ctx.warn("valve_too_small", "The valve takes more pressure than allowed: take the next size.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Directional valve size for a single-rod cylinder: port flows and loss",
        version="1.0.0",
        summary=(
            "Flows through both paths of a four-way valve that moves a single-rod cylinder, the pressure each "
            "path takes from one point of its curve, what the pump has to add for it, and the size of valve to "
            "look for. When the rod goes in, the return flow is larger than the flow of the pump."
        ),
        keywords=(
            "directional valve sizing",
            "four way valve pressure loss cylinder",
            "NG6 or NG10 valve size",
            "return flow through directional valve",
            "solenoid valve flow limit cylinder",
            "换向阀 通径 选择",
            "换向阀 压力损失 液压缸",
            "电磁换向阀 NG6 NG10 流量",
            "换向阀 回油流量",
            "阀 通径 选型",
        ),
        inputs=(
            positive("pump_flow", "Flow from the pump into the cylinder.", "L/min", "Q_p"),
            Param(
                "area_ratio",
                "Piston area over ring area of the cylinder, see mechanical/F-3001.",
                symbol="φ",
                hard_min=1.0,
                soft_max=5.0,
                range_reason="usual cylinders lie between 1.25 and 2; 1 is a double rod",
            ),
            Param(
                "direction",
                "Direction of the rod.",
                kind="choice",
                choices=("extending", "retracting"),
                required=False,
                default="retracting",
                default_reason="the larger return flow",
            ),
            positive("curve_flow", "Flow at which the drops below are read from the curves.", "L/min", "Q_N"),
            Param(
                "inlet_drop",
                "Drop of the path from the pump to the cylinder at this flow.",
                unit="bar",
                symbol="Δp_P",
                hard_min=0.0,
            ),
            Param(
                "return_drop",
                "Drop of the path from the cylinder to the tank at this flow.",
                unit="bar",
                symbol="Δp_T",
                hard_min=0.0,
            ),
            positive("allowed_loss", "Pressure at the pump you accept for the valve.", "bar", "Δp_a", required=False),
            positive(
                "flow_limit",
                "Largest flow the valve can switch at your pressure, from its limit curve.",
                "L/min",
                "Q_g",
                required=False,
            ),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
            positive(
                "curve_density",
                "Density for which the curves hold.",
                "kg/m**3",
                "ρ_N",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
        ),
        outputs=(
            Output("return_flow", "Flow back to the tank.", "L/min", "Q_T"),
            Output("largest_port_flow", "Larger one of both flows.", "L/min", "Q_max"),
            Output("inlet_loss", "Drop from the pump to the cylinder.", "bar", "Δp_1"),
            Output("return_loss", "Drop from the cylinder to the tank.", "bar", "Δp_2"),
            Output("pressure_at_pump", "Pressure the pump adds for both.", "bar", "Δp"),
            Output("power_loss", "Power turned into heat in the valve.", "kW", "P"),
            Output("use_of_limit", "Largest flow over the limit of the valve.", "1", "x"),
            Output("largest_pump_flow", "Pump flow at which the accepted loss is reached.", "L/min", "Q_a"),
            Output("needed_curve_flow", "Flow a larger valve should pass at the same drops.", "L/min", "Q_n"),
        ),
        formulas=(
            "extending: Q_T = Q_p/φ, w = 1/φ",
            "retracting: Q_T = φ·Q_p, w = φ",
            "Q_max = max(Q_p, Q_T), x = Q_max/Q_g",
            "Δp_1 = Δp_P·(Q_p/Q_N)²·ρ/ρ_N, Δp_2 = Δp_T·(Q_T/Q_N)²·ρ/ρ_N",
            "Δp = Δp_1 + w·Δp_2, P = Δp·Q_p",
            "Q_a = Q_p·√(Δp_a/Δp), Q_n = Q_N·√(Δp/Δp_a)",
        ),
        assumptions=(
            (
                "The drops grow with the square of the flow. The return loss acts on the other side of the piston "
                "and is carried over with the ratio of the areas."
            ),
        ),
        limitations=(
            ("The curves of a valve hold for one viscosity, mostly 46 mm²/s; with cold oil the losses are higher."),
            (
                "The flow a solenoid valve can switch falls with the pressure and falls sharply when only one "
                "path carries flow."
            ),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/F-3004",
            "mechanical/F-4005",
            "mechanical/F-4307",
            "mechanical/F-4403",
        ),
        formula=_formula,
    )
)
