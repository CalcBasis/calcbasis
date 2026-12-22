"""mechanical/F-8204 — cylinder pulled along by its load."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import BORE, ROD, ROD_FITS, areas, pressure
from ._oil import positive
from ._throttle import rated_drop, rated_flow

CALC_ID = "mechanical/F-8204"

RUNAWAY = Source(
    title="CalcBasis derivation: cylinder that is pulled along by its load",
    license_status="own_derivation",
    note="Balance of the piston with the pressure in front of the return valve. When the pump cannot fill the side that "
    "opens, its pressure falls to the atmosphere and the return valve alone sets the speed.",
)


def _formula(v, ctx):
    piston, ring, _ = areas(v["bore_diameter"], v["rod_diameter"])  # cm²
    inside, outside = (piston, ring) if v["direction"] == "extend" else (ring, piston)
    load, tank = 100.0 * v["load_force"], v["tank_pressure"]
    unit = v["rated_flow"] / math.sqrt(v["rated_pressure_drop"])  # L/min per sqrt(bar)
    flow_out = v["pump_flow"] * outside / inside
    back = tank + (flow_out / unit) ** 2
    inlet = (back * outside - load) / inside
    out = {"speed_by_pump": v["pump_flow"] / (6.0 * inside)}
    if inlet >= 0.0:
        out |= {
            "actual_speed": out["speed_by_pump"],
            "inlet_pressure": inlet,
            "outlet_pressure": back,
            "makeup_flow": 0.0,
        }
    else:
        back = load / outside
        speed = unit * math.sqrt(back - tank) / (6.0 * outside)
        out |= {
            "actual_speed": speed,
            "inlet_pressure": 0.0,
            "outlet_pressure": back,
            "makeup_flow": 6.0 * inside * speed - v["pump_flow"],
        }
        ctx.warn(
            "cylinder_runs_ahead",
            "The load pulls the cylinder faster than the pump fills it: the inlet side draws air or vapour. Throttle the "
            "return, use a counterbalance valve or let more oil in.",
        )
    wanted = (v["wanted_inlet_pressure"] * inside + load) / outside
    if wanted > tank:
        out["needed_rated_flow"] = flow_out * math.sqrt(v["rated_pressure_drop"] / (wanted - tank))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Overrunning load on a hydraulic cylinder: runaway speed and cavitation check",
        version="1.0.0",
        summary=(
            "Checks whether a load that pulls a hydraulic cylinder along runs ahead of the pump, with the real "
            "speed, the pressures on both sides, the oil an anti-cavitation valve has to let in, and the size of "
            "the return throttle that keeps the inlet side filled."
        ),
        keywords=(
            "overrunning load",
            "cylinder runs away",
            "cavitation in cylinder",
            "anti-cavitation valve flow",
            "meter-out for pulling load",
            "超越负载",
            "负负载",
            "油缸吸空",
            "负载失速下降",
            "补油阀流量",
        ),
        inputs=(
            BORE,
            ROD,
            Param(
                "direction",
                "Direction of the movement; the load pulls the same way.",
                kind="choice",
                choices=("extend", "retract"),
            ),
            positive("load_force", "Force of the load along the movement, friction taken off.", "kN", "F"),
            positive("pump_flow", "Flow into the side that opens.", "L/min", "Q_P"),
            rated_flow("Rated flow of the valve or throttle in the return line at the pressure drop below."),
            rated_drop("Pressure drop at the rated flow."),
            pressure(
                "tank_pressure",
                "Pressure behind the return valve.",
                "p_T",
                required=False,
                default=0.0,
                default_reason="free return",
            ),
            pressure(
                "wanted_inlet_pressure",
                "Pressure to keep on the inlet side, to get the size of the throttle.",
                "p_w",
                required=False,
                default=5.0,
                default_reason="small reserve above the atmosphere",
            ),
        ),
        checks=(ROD_FITS,),
        outputs=(
            Output("actual_speed", "Speed of the cylinder.", "m/s", "v"),
            Output("speed_by_pump", "Speed the pump flow alone would give.", "m/s", "v_P"),
            Output("inlet_pressure", "Pressure on the side that opens.", "bar", "p_e"),
            Output("outlet_pressure", "Pressure in front of the return valve.", "bar", "p_a"),
            Output("makeup_flow", "Oil missing on the inlet side.", "L/min", "Q_f"),
            Output(
                "needed_rated_flow",
                "Largest rated flow of the return valve that keeps the wanted pressure; given "
                "when a throttle is needed at all.",
                "L/min",
                "Q_Nw",
            ),
        ),
        formulas=(
            "extend: A_e = π·D²/4, A_a = π·(D² − d²)/4; retract: the other way round",
            "v_P = Q_P/A_e, Q_a = Q_P·A_a/A_e",
            "p_a = p_T + Δp_N·(Q_a/Q_N)², p_e = (p_a·A_a − F)/A_e, v = v_P",
            "if p_e < 0: p_e = 0, p_a = F/A_a, v = Q_N/A_a·√[(p_a − p_T)/Δp_N], Q_f = A_e·v − Q_P",
            "Q_Nw = Q_a·√{Δp_N/[(p_w·A_e + F)/A_a − p_T]}",
        ),
        assumptions=(
            ("Steady movement and turbulent flow in the return valve."),
            (
                "A side that is not filled has atmospheric pressure; the small vacuum is left out, which changes "
                "the speed by little."
            ),
        ),
        limitations=(
            ("The opening of a counterbalance valve depends on the inlet pressure as well: see mechanical/F-4108."),
            (
                "The pressure in front of the return valve can be higher than that of the pump: check hose and "
                "seals with it."
            ),
        ),
        sources=(RUNAWAY,),
        related=(
            "mechanical/F-4108",
            "mechanical/F-4203",
            "mechanical/F-4110",
            "mechanical/F-3003",
        ),
        formula=_formula,
    )
)
