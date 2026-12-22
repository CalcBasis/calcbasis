"""mechanical/F-2301 — speed, torque and efficiency of a pump that drives a hydraulic motor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import efficiency, pressure, speed
from ._hydrostatic import ESPOSITO_DRIVES
from ._oil import positive
from .f2005_pump_size import UFL_TRANSMISSION

CALC_ID = "mechanical/F-2301"


def _formula(v, ctx):
    vp, vm, n = v["pump_displacement"], v["motor_displacement"], v["speed"]
    flow = vp * n * v["pump_volumetric_efficiency"] / 1000.0
    motor_speed = 1000.0 * flow * v["motor_volumetric_efficiency"] / vm
    eta_v = v["pump_volumetric_efficiency"] * v["motor_volumetric_efficiency"]
    eta_hm = v["pump_hydromechanical_efficiency"] * v["motor_hydromechanical_efficiency"]
    out = {
        "motor_speed": motor_speed,
        "speed_ratio": motor_speed / n,
        "flow": flow,
        "overall_efficiency": eta_v * eta_hm,
    }
    dp = v["pressure_difference"]
    if dp is not None:
        torque = vm * dp * v["motor_hydromechanical_efficiency"] / (20.0 * math.pi)
        drive = vp * dp / (20.0 * math.pi * v["pump_hydromechanical_efficiency"])
        out["output_torque"] = torque
        out["input_torque"] = drive
        out["output_power"] = torque * motor_speed * math.pi / 30000.0
        out["input_power"] = drive * n * math.pi / 30000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydrostatic drive: motor speed and torque from the pump",
        version="1.0.0",
        summary=(
            "Speed, torque and power of a hydraulic motor fed by a pump, from the two displacements, the drive speed, "
            "the pressure and the efficiencies of both machines: a hydrostatic transmission, or any motor that takes "
            "the whole flow of one pump."
        ),
        keywords=(
            "hydrostatic transmission",
            "hydrostatic drive",
            "closed circuit",
            "closed loop",
            "pump and motor",
            "displacement ratio",
            "speed ratio",
            "wheel drive",
            "静液压传动",
            "闭式回路",
            "泵马达传动",
            "传动比",
            "行走马达",
        ),
        inputs=(
            positive("pump_displacement", "Displacement of the pump at its setting, per turn.", "cm**3/rev", "V_p"),
            positive("motor_displacement", "Displacement of the motor at its setting, per turn.", "cm**3/rev", "V_m"),
            speed("pump"),
            efficiency("pump_volumetric_efficiency", "Volumetric efficiency of the pump.", "η_vp"),
            efficiency("motor_volumetric_efficiency", "Volumetric efficiency of the motor.", "η_vm"),
            efficiency("pump_hydromechanical_efficiency", "Hydromechanical efficiency of the pump.", "η_hp"),
            efficiency("motor_hydromechanical_efficiency", "Hydromechanical efficiency of the motor.", "η_hm"),
            pressure(
                "pressure_difference",
                "Pressure difference between the high and the low side, for torque and power.",
                "Δp",
                required=False,
            ),
        ),
        outputs=(
            Output("motor_speed", "Speed of the motor.", "rpm", "n_m"),
            Output("speed_ratio", "Motor speed over pump speed.", "1", "i"),
            Output("output_torque", "Torque at the motor shaft (with the pressure).", "N*m", "T_m"),
            Output("output_power", "Power at the motor shaft (with the pressure).", "kW", "P_out"),
            Output("input_torque", "Torque at the pump shaft (with the pressure).", "N*m", "T_p"),
            Output("input_power", "Power at the pump shaft (with the pressure).", "kW", "P_in"),
            Output("overall_efficiency", "Efficiency of pump and motor together.", "1", "η_t"),
            Output("flow", "Flow from the pump to the motor.", "L/min", "Q", intermediate=True),
        ),
        formulas=(
            "Q = V_p·n·η_vp",
            "n_m = Q·η_vm/V_m, i = n_m/n",
            "T_m = V_m·Δp·η_hm/(2π)",
            "T_p = V_p·Δp/(2π·η_hp)",
            "P_out = 2π·n_m·T_m, P_in = 2π·n·T_p",
            "η_t = η_vp·η_vm·η_hp·η_hm",
        ),
        assumptions=(
            "The whole flow of the pump goes through the motor, and the pressure losses of the lines are left out.",
        ),
        limitations=(
            "The efficiencies change with speed, pressure and displacement; take those of the working point.",
            "The power of the charge pump of a closed circuit is not included.",
        ),
        sources=(ESPOSITO_DRIVES, UFL_TRANSMISSION),
        related=("mechanical/F-2204", "mechanical/F-2001", "mechanical/F-2201"),
        formula=_formula,
    )
)
