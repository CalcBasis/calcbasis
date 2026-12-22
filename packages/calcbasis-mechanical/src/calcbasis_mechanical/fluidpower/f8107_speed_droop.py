"""mechanical/F-8107 — speed droop and stiffness of a pump-controlled drive."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import DISPLACEMENT_HINT, exactly_one
from ._oil import positive

CALC_ID = "mechanical/F-8107"

DROOP = Source(
    title="CalcBasis derivation: pump flow less laminar leakage",
    license_status="own_derivation",
    note="The leakage grows with the load pressure, so the speed falls in a straight line with the load.",
)


def _formula(v, ctx):
    given = exactly_one(
        CALC_ID, v, ("piston_area", "motor_displacement"), "A cylinder has an area, a motor a displacement."
    )
    rate = v["leakage_flow"] / v["leakage_pressure"]  # L/min per bar
    if given == "piston_area":
        if v["load_force"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: a cylinder needs load_force.", hint="The load that the cylinder moves."
            )
        load_pressure = 100.0 * v["load_force"] / v["piston_area"]
    else:
        if v["load_torque"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: a motor needs load_torque.", hint="The torque that the motor turns."
            )
        load_pressure = 20.0 * math.pi * v["load_torque"] / v["motor_displacement"]
    left = v["pump_flow"] - rate * load_pressure
    if left <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at {load_pressure:.4g} bar the whole flow of the pump leaks away; the drive stands still. No "
            "result is returned.",
            hint="Take a larger pump flow, or a larger cylinder or motor for a lower pressure.",
        )
    out = {
        "load_pressure": load_pressure,
        "leakage": rate * load_pressure,
        "speed_loss_share": rate * load_pressure / v["pump_flow"],
        "stall_pressure": v["pump_flow"] / rate,
    }
    if given == "piston_area":
        area = v["piston_area"]
        out["speed_without_load"] = v["pump_flow"] / (6.0 * area)
        out["speed_with_load"] = left / (6.0 * area)
        out["speed_stiffness"] = (
            v["load_force"] / (out["speed_without_load"] - out["speed_with_load"])
            if (v["load_force"] > 0.0)
            else 0.06 * area**2 / rate
        )
    else:
        size = v["motor_displacement"]
        out["shaft_speed_without_load"] = 1000.0 * v["pump_flow"] / size
        out["shaft_speed_with_load"] = 1000.0 * left / size
        out["shaft_stiffness"] = size**2 / (20000.0 * math.pi * rate)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Speed droop of a pump-controlled hydraulic drive under load",
        version="1.0.0",
        summary=(
            "How much slower a cylinder or motor runs under load when its speed is set by the pump, because "
            "leakage grows with the pressure: speed with and without load, speed stiffness and the pressure at "
            "which it stalls."
        ),
        keywords=(
            "speed droop",
            "speed stiffness",
            "volumetric speed control",
            "closed loop drive slowdown",
            "leakage coefficient",
            "load dependent speed",
            "速度刚度",
            "容积调速速度降",
            "负载变化速度下降",
            "低速爬行",
            "泄漏引起的速度降",
        ),
        inputs=(
            positive("pump_flow", "Geometric flow of the pump at its setting: displacement × speed.", "L/min", "Q_P"),
            positive(
                "leakage_flow",
                "Leakage of pump, valves and cylinder or motor together at the pressure below.",
                "L/min",
                "Q_L1",
            ),
            positive("leakage_pressure", "Pressure at which that leakage was measured.", "bar", "p_L1"),
            positive("piston_area", "Area of the cylinder that the oil acts on.", "cm**2", "A", required=False),
            Param("load_force", "Load of the cylinder.", unit="kN", symbol="F", required=False, hard_min=0.0),
            positive(
                "motor_displacement",
                f"Displacement of the motor. {DISPLACEMENT_HINT}",
                "cm**3/rev",
                "V_M",
                required=False,
            ),
            Param("load_torque", "Load torque at the motor.", unit="N*m", symbol="T", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("speed_with_load", "Speed of the cylinder under load.", "m/s", "v"),
            Output("speed_without_load", "Speed of the cylinder without load.", "m/s", "v_0"),
            Output("shaft_speed_with_load", "Speed of the motor under load.", "rpm", "n"),
            Output("shaft_speed_without_load", "Speed of the motor without load.", "rpm", "n_0"),
            Output("speed_loss_share", "Speed lost by the load, over the speed without load.", "1", "x_v"),
            Output("speed_stiffness", "Load that takes one metre per second off the speed.", "kN/(m/s)", "k_v"),
            Output("shaft_stiffness", "Torque that takes one turn per minute off the speed.", "N*m/rpm", "k_n"),
            Output("stall_pressure", "Pressure at which the whole flow leaks away.", "bar", "p_st"),
            Output("load_pressure", "Pressure the load needs.", "bar", "p"),
            Output("leakage", "Leakage under load.", "L/min", "Q_L"),
        ),
        formulas=(
            "C = Q_L1/p_L1",
            "p = F/A, or p = 2·π·T/V_M",
            "Q_L = C·p, x_v = Q_L/Q_P, p_st = Q_P/C",
            "v = (Q_P − Q_L)/A, v_0 = Q_P/A",
            "n = (Q_P − Q_L)/V_M, n_0 = Q_P/V_M",
            "k_v = A²/C, k_n = V_M²/(2·π·C)",
        ),
        assumptions=(
            ("Leakage in narrow gaps, in proportion to the pressure."),
            ("The drive motor of the pump keeps its speed; friction is counted in the load."),
        ),
        limitations=(
            ("At very low speed the friction changes and the drive may creep in jerks; that is not covered."),
            ("The relief valve must be set above the load pressure."),
        ),
        sources=(DROOP,),
        related=(
            "mechanical/F-2301",
            "mechanical/F-2305",
            "mechanical/F-2008",
            "mechanical/F-4203",
        ),
        formula=_formula,
    )
)
