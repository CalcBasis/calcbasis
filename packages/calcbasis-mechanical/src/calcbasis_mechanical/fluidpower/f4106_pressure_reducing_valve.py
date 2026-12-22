"""mechanical/F-4106 — pressure reducing valve."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive
from ._throttle import rated_drop, rated_flow

CALC_ID = "mechanical/F-4106"

REDUCING = Source(
    title="CalcBasis derivation: pressure reducing valve as a throttle that sets itself",
    license_status="own_derivation",
    note="While the inlet pressure is high enough the valve holds the set pressure behind it; below that it stands fully open "
    "and works like an orifice.",
)


def _formula(v, ctx):
    inlet, setting, flow, drain = v["inlet_pressure"], v["set_pressure"], v["flow"], v["pilot_flow"]
    open_drop = v["rated_pressure_drop"] * (flow / v["rated_flow"]) ** 2
    if inlet - open_drop <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the open valve alone needs {open_drop:.4g} bar at this flow, more than the inlet has. No result is "
            "returned.",
            hint="Take a larger valve or less flow.",
        )
    outlet = min(setting, inlet - open_drop)
    regulates = setting <= inlet - open_drop
    if not regulates:
        ctx.warn(
            "valve_does_not_regulate",
            "The inlet pressure is too low for the set pressure at this flow: the valve is fully open and the outlet "
            "follows the inlet.",
        )
    lost = (inlet - outlet) * flow / 600.0
    pilot = inlet * drain / 600.0
    out = {
        "outlet_pressure": outlet,
        "valve_drop": inlet - outlet,
        "least_inlet_pressure": setting + open_drop,
        "throttle_loss": lost,
        "pilot_loss": pilot,
        "power_loss": lost + pilot,
        "inlet_flow": flow + drain,
        "useful_share": outlet * flow / (inlet * (flow + drain)),
    }
    if inlet > setting:
        out["needed_rated_flow"] = flow * math.sqrt(v["rated_pressure_drop"] / (inlet - setting))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure reducing valve: outlet pressure, pilot drain and power loss",
        version="1.0.0",
        summary=(
            "Outlet pressure of a hydraulic pressure reducing valve at a flow, the lowest inlet pressure at which "
            "it still regulates, the size it needs, and the power it turns into heat, with the oil that its pilot "
            "stage drains."
        ),
        keywords=(
            "pressure reducing valve",
            "reducing valve power loss",
            "reducing valve minimum inlet pressure",
            "pilot drain flow",
            "secondary circuit pressure",
            "减压阀",
            "减压阀出口压力",
            "减压阀发热",
            "先导泄油",
            "支路减压",
        ),
        inputs=(
            positive("inlet_pressure", "Pressure in front of the valve.", "bar", "p_1"),
            positive("set_pressure", "Pressure the valve is set to.", "bar", "p_s"),
            Param(
                "flow",
                "Flow to the circuit behind the valve.",
                unit="L/min",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            rated_flow("Rated flow of the fully open valve at the pressure drop below."),
            rated_drop("Pressure drop at the rated flow."),
            Param(
                "pilot_flow",
                "Oil the pilot stage drains to the tank.",
                unit="L/min",
                symbol="Q_x",
                required=False,
                default=0.0,
                default_reason="direct-acting valve",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("outlet_pressure", "Pressure behind the valve.", "bar", "p_2"),
            Output("valve_drop", "Pressure drop across the valve.", "bar", "Δp"),
            Output(
                "least_inlet_pressure", "Lowest inlet pressure at which the valve holds the setting.", "bar", "p_1min"
            ),
            Output("power_loss", "Power turned into heat.", "kW", "P_V"),
            Output("throttle_loss", "Part of the throttled flow in it.", "kW", "P_D"),
            Output("pilot_loss", "Part of the pilot flow in it.", "kW", "P_x"),
            Output("inlet_flow", "Flow taken from the main circuit.", "L/min", "Q_1"),
            Output("useful_share", "Hydraulic power behind the valve over that in front of it.", "1", "η"),
            Output(
                "needed_rated_flow", "Smallest rated flow that still regulates at this inlet pressure.", "L/min", "Q_Nw"
            ),
        ),
        formulas=(
            "Δp_o = Δp_N·(Q/Q_N)²",
            "p_2 = min(p_s, p_1 − Δp_o), Δp = p_1 − p_2",
            "p_1min = p_s + Δp_o",
            "P_D = Δp·Q, P_x = p_1·Q_x, P_V = P_D + P_x",
            "Q_1 = Q + Q_x, η = p_2·Q/(p_1·Q_1)",
            "Q_Nw = Q·√[Δp_N/(p_1 − p_s)]",
        ),
        assumptions=(
            ("The set pressure is held exactly while the valve regulates."),
            ("The pilot oil runs to the tank without pressure."),
        ),
        limitations=(
            ("Real valves drop a little below the setting as the flow grows: see the curve of the maker."),
            (
                "Without flow behind the valve the drained oil still heats up; a leaking seat can let the outlet "
                "pressure climb."
            ),
        ),
        sources=(REDUCING,),
        related=(
            "mechanical/F-7103",
            "mechanical/F-4002",
            "mechanical/F-4101",
            "mechanical/F-4107",
        ),
        formula=_formula,
    )
)
