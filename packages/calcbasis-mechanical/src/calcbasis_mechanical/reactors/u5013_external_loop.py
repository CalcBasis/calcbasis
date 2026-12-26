"""mechanical/U-5013 — cooling by a pumped loop."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature
from ._thermal import PROPERTIES

CALC_ID = "mechanical/U-5013"


def _formula(v, ctx):
    hot, back = v["reactor_temperature"], v["reactor_temperature"] - v["temperature_drop"]
    cold, warm = v["coolant_inlet"], v["coolant_outlet"]
    if warm <= cold:
        raise scope_error(CALC_ID, "the coolant does not get warmer.", "Check coolant_inlet and coolant_outlet.")
    if hot <= warm or back <= cold:
        raise scope_error(
            CALC_ID, "the content is not warmer than the coolant at both ends.", "Change the temperatures."
        )
    capacity = v["density"] * v["specific_heat"] * v["temperature_drop"] / 3600.0  # kWh per m³ of loop flow
    lift = 0.0 if v["pump_pressure"] is None else v["pump_pressure"] / (36.0 * v["pump_efficiency"])
    if lift >= capacity:
        raise scope_error(CALC_ID, "the pump brings in more heat than the cooler takes out.", "Use a larger drop.")
    flow = v["heat_load"] / (capacity - lift)
    duty = flow * capacity
    a, b = hot - warm, back - cold
    # logarithmic mean, also for nearly equal ends
    mean = b if abs(a / b - 1.0) < 1e-9 else (a - b) / math.log1p((a - b) / b)
    mean *= v["correction"]
    out = {
        "loop_flow": flow,
        "loop_mass": flow * v["density"],
        "return_temperature": back,
        "mean_difference": mean,
        "area": 1000.0 * duty / (v["heat_transfer"] * mean),
        "coolant_flow": 3600.0 * duty / (v["coolant_heat"] * (warm - cold)),
        "duty": duty,
    }
    if v["volume"] is not None:
        out["turnover_time"] = 60.0 * v["volume"] / flow
    if v["pump_pressure"] is not None:
        out["pump_power"] = flow * lift
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooling a reactor by an external loop: flow, area and temperatures",
        version="1.0.0",
        summary=(
            "Flow through an external cooler and its area to take a heat load out of a reactor, with the turnover "
            "of the content, the pump power that heats it, and the coolant flow."
        ),
        keywords=(
            "external cooling loop",
            "pump-around cooling reactor",
            "loop heat exchanger",
            "recirculation flow",
            "reactor heat removal",
            "外循环",
            "外循环换热器",
            "循环泵",
            "移热",
            "循环量",
            "换热面积",
            "反应釜冷却",
        ),
        inputs=(
            positive("heat_load", "Heat to take out of the reactor.", "kW", "Q"),
            temperature("reactor_temperature", "Temperature of the reactor.", "t_r"),
            positive("temperature_drop", "Cooling of the content in the cooler.", "delta_degC", "Δ t_u"),
            *PROPERTIES,
            temperature("coolant_inlet", "Temperature of the coolant at the inlet.", "t_1"),
            temperature("coolant_outlet", "Temperature of the coolant at the outlet.", "t_2"),
            positive(
                "coolant_heat",
                "Specific heat capacity of the coolant.",
                "kJ/(kg*K)",
                "c_c",
                required=False,
                default=4.18,
                default_reason="water",
            ),
            positive("heat_transfer", "Overall heat transfer coefficient of the cooler.", "W/(m**2*K)", "U"),
            Param(
                "correction",
                "Correction of the mean temperature difference for the passes of the cooler.",
                unit="1",
                symbol="F_T",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=1.0,
                default_reason="counterflow",
            ),
            positive("volume", "Volume of the content, for the turnover.", "m**3", "V", required=False),
            positive("pump_pressure", "Pressure rise of the loop pump.", "bar", "Δ p", required=False),
            Param(
                "pump_efficiency",
                "Efficiency of the pump.",
                unit="1",
                symbol="η_P",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=0.6,
                default_reason="middle value for small process pumps; use the curve of the pump",
            ),
        ),
        outputs=(
            Output("loop_flow", "Flow through the loop.", "m**3/h", "q_u"),
            Output("loop_mass", "Mass flow through the loop.", "kg/h", "w_u"),
            Output("return_temperature", "Temperature of the content that comes back.", "degC", "t_b"),
            Output("mean_difference", "Mean temperature difference, with the correction.", "delta_degC", "Δ t_m"),
            Output("area", "Area of the cooler.", "m**2", "A_h"),
            Output("coolant_flow", "Mass flow of the coolant.", "kg/h", "w_c"),
            Output("turnover_time", "Time to pump the content around once.", "min", "t_V"),
            Output("pump_power", "Shaft power of the pump.", "kW", "P_P"),
            Output("duty", "Heat of the cooler, with that of the pump.", "kW", "Q_u"),
        ),
        formulas=(
            "P_P = q_u·Δp/(36·η_P), Q_u = Q + P_P",
            "w_u = 3600·Q_u/(c_p·Δt_u), q_u = w_u/ρ, t_b = t_r − Δt_u",
            "Δt_m = F_T·[(t_r − t_2) − (t_b − t_1)]/ln[(t_r − t_2)/(t_b − t_1)], A_h = 1000·Q_u/(U·Δt_m)",
            "w_c = 3600·Q_u/[c_c·(t_2 − t_1)], t_V = 60·V/q_u",
        ),
        assumptions=(
            "The content is mixed, does not react much on its way through the loop, and has constant properties.",
            "All of the shaft power of the pump ends up as heat in the content.",
        ),
        limitations=(
            (
                "Solids that settle or crystallize on the cold wall, and content that gets thick, need a check of "
                "their own."
            ),
            "If the pump stops, the cooling stops: use U-8107 for the time left.",
        ),
        sources=(
            own(
                "Heat balance of the loop and the cooler",
                "Same heat flow in the content, through the wall and in the coolant.",
            ),
        ),
        related=(
            "mechanical/U-5012",
            "mechanical/U-5009",
            "mechanical/U-8107",
        ),
        formula=_formula,
    )
)
