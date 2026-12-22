"""mechanical/F-8111 — single-rod cylinder in a closed circuit."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import BORE, ROD, ROD_FITS, areas, pressure
from ._oil import positive

CALC_ID = "mechanical/F-8111"

CLOSED = Source(
    title="CalcBasis derivation: single-rod cylinder on a pump in a closed circuit",
    license_status="own_derivation",
    note="One side of the cylinder has the pressure of the load, the other one is kept at the charge pressure, which also "
    "gives or takes the oil of the rod volume. Which side it is depends on the load, not on the direction.",
)


def _formula(v, ctx):
    piston, ring, rod = areas(v["bore_diameter"], v["rod_diameter"])  # cm²
    load, charge, speed = 100.0 * v["load_force"], v["charge_pressure"], v["speed"]
    turn = charge * rod  # bar·cm²
    cap_carries = load >= turn
    if cap_carries:
        cap, back, area = (load + charge * ring) / piston, charge, piston
        other = ring
    else:
        cap, back, area = charge, (charge * piston - load) / ring, ring
        other = piston
    flow = 6.0 * area * speed
    high = cap if cap_carries else back
    pumping = cap_carries == (v["direction"] == "extend")
    return {
        "pump_flow": flow,
        "exchange_flow": 6.0 * rod * speed,
        "cap_pressure": cap,
        "rod_pressure": back,
        "hydraulic_power": (1.0 if pumping else -1.0) * (high - charge) * flow / 600.0,
        "turning_load": turn / 100.0,
        "speed_step": area / other,
        "exchange_volume": rod * v["stroke"] / 1e4,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pump-controlled single-rod cylinder in a closed circuit: flows and pressures",
        version="1.0.0",
        summary=(
            "Pump flow, pressures and power of a single-rod cylinder that is driven by a pump in a closed circuit "
            "without a control valve, the oil the charge circuit has to give or take because of the rod, and the "
            "load at which the speed jumps."
        ),
        keywords=(
            "pump controlled cylinder",
            "closed circuit single rod cylinder",
            "displacement controlled actuator",
            "electro-hydrostatic actuator",
            "rod volume compensation",
            "泵控非对称缸",
            "泵控缸",
            "闭式回路 差动缸",
            "容积控制 液压缸",
            "电静液作动器",
        ),
        inputs=(
            BORE,
            ROD,
            Param("direction", "Direction of the movement.", kind="choice", choices=("extend", "retract")),
            positive("speed", "Speed of the piston.", "m/s", "v"),
            Param(
                "load_force", "Load that pushes the rod in; negative when it pulls the rod out.", unit="kN", symbol="F"
            ),
            pressure("charge_pressure", "Pressure of the charge circuit on the side without load.", "p_L"),
            positive("stroke", "Stroke.", "mm", "s"),
        ),
        checks=(ROD_FITS,),
        outputs=(
            Output("pump_flow", "Flow of the main pump on the loaded side.", "L/min", "Q"),
            Output("exchange_flow", "Flow the charge circuit gives (moving out) or takes (moving in).", "L/min", "Q_K"),
            Output("exchange_volume", "Oil exchanged with the charge circuit in one stroke.", "L", "V_K"),
            Output("cap_pressure", "Pressure on the piston side.", "bar", "p_1"),
            Output("rod_pressure", "Pressure on the rod side.", "bar", "p_2"),
            Output("hydraulic_power", "Power of the pump; negative when the load drives it.", "kW", "P"),
            Output("turning_load", "Load at which the loaded side changes.", "kN", "F_w"),
            Output("speed_step", "Speed after that change over the speed before, at the same pump flow.", "1", "r_v"),
        ),
        formulas=(
            "A_1 = π·D²/4, A_2 = π·(D² − d²)/4, A_K = A_1 − A_2",
            "F_w = p_L·A_K",
            "F ≥ F_w: p_1 = (F + p_L·A_2)/A_1, p_2 = p_L, Q = A_1·v, r_v = A_1/A_2",
            "F < F_w: p_2 = (p_L·A_1 − F)/A_2, p_1 = p_L, Q = A_2·v, r_v = A_2/A_1",
            "Q_K = A_K·v, V_K = A_K·s",
            "P = ±(p_h − p_L)·Q, with p_h the pressure of the loaded side",
        ),
        assumptions=(
            ("Steady movement; friction is part of the load."),
            ("Pilot-operated check valves or a shuttle valve connect the side without load to the charge circuit."),
        ),
        limitations=(
            ("Around the turning load the check valves may switch back and forth and the cylinder may shake."),
            ("Leakage of the pump has to be added to its flow."),
        ),
        sources=(CLOSED,),
        related=(
            "mechanical/F-3003",
            "mechanical/F-2301",
            "mechanical/F-3002",
            "mechanical/F-8107",
        ),
        formula=_formula,
    )
)
