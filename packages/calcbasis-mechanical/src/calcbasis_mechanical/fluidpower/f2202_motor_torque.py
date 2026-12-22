"""mechanical/F-2202 — output torque and power of a hydraulic motor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import CFI_FORMULAS, ESPOSITO_MOTORS, displacement, efficiency, pressure, speed

CALC_ID = "mechanical/F-2202"


def _formula(v, ctx):
    theoretical = v["displacement"] * v["pressure_difference"] / (20.0 * math.pi)
    torque = theoretical * v["hydromechanical_efficiency"]
    out = {"output_torque": torque, "theoretical_torque": theoretical}
    if v["speed"] is not None:
        out["output_power"] = torque * v["speed"] * math.pi / 30000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic motor torque from pressure and displacement",
        version="1.0.0",
        summary=(
            "Torque T = V_g·Δp·η_hm/(2π) at the shaft of a hydraulic motor from the pressure difference across its "
            "ports, and the output power when the speed is given."
        ),
        keywords=(
            "hydraulic motor torque",
            "motor output power",
            "pressure drop across motor",
            "hydromechanical efficiency",
            "winch drive",
            "液压马达扭矩",
            "马达输出扭矩",
            "机械效率",
        ),
        inputs=(
            displacement("motor"),
            pressure(
                "pressure_difference",
                "Pressure difference between the inlet and the outlet port: subtract the back pressure in the return.",
                "Δp",
            ),
            efficiency(
                "hydromechanical_efficiency", "Hydromechanical efficiency of the motor, from its data sheet.", "η_hm"
            ),
            speed("motor", required=False),
        ),
        outputs=(
            Output("output_torque", "Torque at the motor shaft.", "N*m", "T"),
            Output("output_power", "Power at the motor shaft, when the speed is given.", "kW", "P_out"),
            Output("theoretical_torque", "Torque without losses.", "N*m", "T_th"),
        ),
        formulas=("T_th = V_g·Δp/(2π)", "T = T_th·η_hm", "P_out = 2π·n·T"),
        assumptions=("Constant pressure difference; torque ripple of the pistons, gears or vanes is averaged out.",),
        limitations=("Running torque. The starting torque is lower; take it from the data sheet.",),
        sources=(ESPOSITO_MOTORS, CFI_FORMULAS),
        related=("mechanical/F-2201", "mechanical/F-1003"),
        formula=_formula,
    )
)
