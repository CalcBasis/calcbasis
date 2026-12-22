"""mechanical/F-2003 — drive torque and input power of a hydraulic pump."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import CFI_FORMULAS, NPTEL_PUMPS, displacement, efficiency, pressure, speed

CALC_ID = "mechanical/F-2003"


def _formula(v, ctx):
    dp = v["pressure_difference"]
    theoretical = v["displacement"] * dp / (20.0 * math.pi)
    torque = theoretical / v["hydromechanical_efficiency"]
    flow = v["displacement"] * v["speed"] / 1000.0 * v["volumetric_efficiency"]
    return {
        "drive_torque": torque,
        "input_power": torque * v["speed"] * math.pi / 30000.0,
        "flow": flow,
        "hydraulic_power": dp * flow / 600.0,
        "overall_efficiency": v["volumetric_efficiency"] * v["hydromechanical_efficiency"],
        "theoretical_torque": theoretical,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic pump drive torque and input power",
        version="1.0.0",
        summary=(
            "Torque T = V_g·Δp/(2π·η_hm) at the shaft of a hydraulic pump and the input power P_in = 2π·n·T = "
            "Δp·Q/η_t, with the flow delivered. Use it to choose the electric motor or engine and the coupling."
        ),
        keywords=(
            "pump torque",
            "pump input power",
            "electric motor size",
            "drive power",
            "shaft torque",
            "hydraulic pump",
            "液压泵扭矩",
            "驱动功率",
            "电机功率",
            "输入功率",
        ),
        inputs=(
            displacement("pump"),
            pressure("pressure_difference", "Pressure difference between outlet and inlet.", "Δp"),
            speed("pump"),
            efficiency("volumetric_efficiency", "Volumetric efficiency of the pump, from its data sheet.", "η_v"),
            efficiency(
                "hydromechanical_efficiency", "Hydromechanical efficiency of the pump, from its data sheet.", "η_hm"
            ),
        ),
        outputs=(
            Output("drive_torque", "Torque at the pump shaft.", "N*m", "T"),
            Output("input_power", "Power at the pump shaft.", "kW", "P_in"),
            Output("flow", "Flow delivered.", "L/min", "Q"),
            Output("hydraulic_power", "Hydraulic power delivered.", "kW", "P"),
            Output("overall_efficiency", "Overall efficiency.", "1", "η_t", intermediate=True),
            Output("theoretical_torque", "Torque without losses.", "N*m", "T_th", intermediate=True),
        ),
        formulas=(
            "T = V_g·Δp/(2π·η_hm)",
            "P_in = 2π·n·T = Δp·Q/(η_v·η_hm)",
            "Q = V_g·n·η_v",
        ),
        assumptions=("Steady speed and pressure, with the inlet at or near atmospheric pressure.",),
        limitations=(
            "Steady running. Starting torque and the torque ripple of the pumping elements are not included.",
            "The size of the electric motor also depends on its duty and service factor.",
        ),
        sources=(NPTEL_PUMPS, CFI_FORMULAS),
        related=("mechanical/F-1003", "mechanical/F-2001", "mechanical/F-2002"),
        formula=_formula,
    )
)
