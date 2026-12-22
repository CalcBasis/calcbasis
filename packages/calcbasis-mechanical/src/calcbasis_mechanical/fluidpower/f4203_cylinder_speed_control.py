"""mechanical/F-4203 — cylinder speed with a throttle in the inlet, in the outlet or as a bypass."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BORE, MECHANICS, ROD, ROD_FITS, areas, exactly_one, pressure
from ._oil import positive
from ._throttle import ESPOSITO_VALVES, rated_drop, rated_flow

CALC_ID = "mechanical/F-4203"


def _refuse(message: str, hint: str) -> CalcError:
    return CalcError("out_of_scope", f"{CALC_ID}: {message} No result is returned.", hint=hint)


def _formula(v, ctx):
    given = exactly_one(
        CALC_ID, v, ("rated_flow", "speed"), "Give the valve to get the speed, or the speed to get the valve."
    )
    circuit, p, load, pump = v["circuit"], v["supply_pressure"], v["load"], v["pump_flow"]
    piston, annulus, _ = areas(v["bore_diameter"], v["rod_diameter"])
    load_pressure = 100.0 * load / piston
    if circuit != "meter_out" and load <= 0.0:
        raise _refuse(
            "a throttle in the inlet or in a bypass cannot hold a load that pulls or does nothing.",
            "Use circuit = meter_out for a load that pulls.",
        )
    if circuit == "bleed_off" and pump is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the bypass circuit needs pump_flow.",
            hint="The cylinder gets the pump flow less the flow through the bypass.",
        )
    if load_pressure >= p:
        raise _refuse(
            f"the load needs {load_pressure:.4g} bar and the relief valve opens at {p:.4g} bar; the cylinder stands "
            "still.",
            "Raise the pressure or take a larger bore.",
        )
    out = {}
    if circuit == "meter_in":
        drop, valve_area = p - load_pressure, piston
    elif circuit == "meter_out":
        drop, valve_area = (p * piston - 100.0 * load) / annulus, annulus
        out["rod_side_pressure"] = drop
    else:
        drop, valve_area = load_pressure, None
    law = math.sqrt(drop / v["rated_pressure_drop"])
    if given == "rated_flow":
        valve_flow = v["rated_flow"] * law
        speed = valve_flow / (6.0 * valve_area) if valve_area else (pump - valve_flow) / (6.0 * piston)
        if speed <= 0.0:
            raise _refuse(
                "the bypass takes the whole pump flow; the cylinder stands still.", "Take a smaller valve opening."
            )
    else:
        speed = v["speed"]
        valve_flow = 6.0 * speed * valve_area if valve_area else pump - 6.0 * speed * piston
        if valve_flow <= 0.0:
            raise _refuse("the pump does not deliver enough for this speed.", "Take a lower speed or a larger pump.")
    out["required_rated_flow"] = valve_flow / law
    inflow = 6.0 * speed * piston
    if pump is not None:
        if circuit != "bleed_off" and inflow > pump * (1.0 + 1e-9):
            raise _refuse(
                f"the cylinder would take {inflow:.4g} L/min and the pump gives {pump:.4g} L/min, so the relief valve "
                "stays closed and the throttle no longer sets the speed.",
                "The speed is then the pump flow over the piston area, see mechanical/F-3003.",
            )
        pump_pressure = load_pressure if circuit == "bleed_off" else p
        out["circuit_efficiency"] = 600.0 * load * speed / (pump_pressure * pump)
    if circuit == "bleed_off":
        stiffness = 12.0 * load * piston / valve_flow
    else:
        stiffness = 2.0 * (p * piston / 100.0 - load) / speed
    out.update(
        {
            "cylinder_speed": speed,
            "valve_flow": valve_flow,
            "valve_pressure_drop": drop,
            "speed_stiffness": stiffness,
            "load_pressure": load_pressure,
        }
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cylinder speed control: meter-in, meter-out and bleed-off",
        version="1.0.0",
        summary=(
            "Speed of an extending cylinder with a throttle valve in the inlet (meter-in), in the outlet (meter-out) "
            "or in a bypass to tank (bleed-off), or the valve size for a wanted speed. Also the pressure drop of the "
            "valve, the efficiency of the circuit and how strongly the speed depends on the load."
        ),
        keywords=(
            "meter-in",
            "meter-out",
            "bleed-off",
            "flow control valve",
            "throttle speed control",
            "needle valve",
            "cylinder speed control",
            "circuit efficiency",
            "节流调速",
            "进口节流",
            "出口节流",
            "旁路节流",
            "调速回路",
            "回路效率",
            "节流阀",
        ),
        inputs=(
            Param(
                "circuit",
                "Place of the throttle: meter_in (inlet), meter_out (outlet) or bleed_off (bypass to tank).",
                kind="choice",
                choices=("meter_in", "meter_out", "bleed_off"),
            ),
            BORE,
            ROD,
            Param(
                "load",
                "Load against the extending rod, with friction. Negative for a load that pulls, only with meter_out.",
                unit="kN",
                symbol="F",
            ),
            pressure(
                "supply_pressure",
                "Setting of the relief valve; with meter_in and meter_out the pump works at this pressure.",
                "p_s",
            ),
            rated_flow("Flow of the valve at its present opening for the rated pressure drop.", required=False),
            rated_drop("Pressure drop that belongs to the rated flow, with the same oil."),
            positive("speed", "Speed wanted, to get the valve.", "m/s", "v_w", required=False),
            positive("pump_flow", "Flow of the pump; needed for bleed_off.", "L/min", "Q_p", required=False),
        ),
        checks=(ROD_FITS,),
        outputs=(
            Output("cylinder_speed", "Speed of the extending cylinder.", "m/s", "v"),
            Output("required_rated_flow", "Flow the valve must pass at the rated pressure drop.", "L/min", "Q_r"),
            Output("valve_flow", "Flow through the valve.", "L/min", "Q_v"),
            Output("valve_pressure_drop", "Pressure drop across the valve.", "bar", "Δp"),
            Output("rod_side_pressure", "Pressure in the rod side (meter-out).", "bar", "p_2"),
            Output("circuit_efficiency", "Power at the rod over the power of the pump flow.", "1", "η_c"),
            Output("speed_stiffness", "Extra load for a drop of the speed by 1 m/s.", "kN/(m/s)", "k_v"),
            Output("load_pressure", "Pressure the load needs on the piston side.", "bar", "p_L", intermediate=True),
        ),
        formulas=(
            "p_L = F/A_1",
            "Δp = p_s − p_L (meter-in), (p_s·A_1 − F)/A_2 (meter-out), p_L (bleed-off)",
            "Q_v = Q_N·√(Δp/Δp_N)",
            "v = Q_v/A_1 (meter-in), Q_v/A_2 (meter-out), (Q_p − Q_v)/A_1 (bleed-off)",
            "η_c = F·v/(p_s·Q_p) (meter-in, meter-out), F·v/(p_L·Q_p) (bleed-off)",
            "k_v = 2·(p_s·A_1 − F)/v (meter-in, meter-out), 2·F·A_1/Q_v (bleed-off)",
        ),
        assumptions=(
            "Plain throttle without pressure compensation: the flow follows the square root of the pressure drop.",
            "Return line and tank without pressure; no leakage.",
            "With meter-in and meter-out the pump gives more than the cylinder takes and the rest runs over the relief "
            "valve.",
        ),
        limitations=(
            "Extending stroke only. A pressure-compensated flow control valve keeps the speed nearly constant and is "
            "not described by the speed stiffness.",
            "The rod side pressure of the meter-out circuit can exceed the relief setting; check hoses and seals.",
        ),
        sources=(ESPOSITO_VALVES, MECHANICS),
        related=("mechanical/F-3003", "mechanical/F-4110", "mechanical/F-4002", "mechanical/F-7101"),
        formula=_formula,
    )
)
