"""mechanical/F-2002 — volumetric, hydromechanical and overall efficiency of a pump from measured values."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CFI_FORMULAS, NPTEL_PUMPS, displacement, pressure, speed

CALC_ID = "mechanical/F-2002"


def _formula(v, ctx):
    q_th = v["displacement"] * v["speed"] / 1000.0
    t_th = v["displacement"] * v["pressure_difference"] / (20.0 * math.pi)
    q, torque = v["actual_flow"], v["input_torque"]
    for quantity, measured, limit, relation in (
        ("actual flow", q, q_th, "above the theoretical flow"),
        ("theoretical torque", t_th, torque, "above the input torque"),
    ):
        if measured > limit * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the {quantity} ({measured:.4g}) is {relation} ({limit:.4g}), so an efficiency would be "
                "above 1. No result is returned.",
                hint="Check the displacement, the units, and that flow, torque, speed and pressure belong to the same "
                "working point.",
            )
    eta_v = q / q_th
    eta_hm = t_th / torque
    shaft = torque * v["speed"] * math.pi / 30000.0
    hydraulic = v["pressure_difference"] * q / 600.0
    return {
        "volumetric_efficiency": eta_v,
        "hydromechanical_efficiency": eta_hm,
        "overall_efficiency": eta_v * eta_hm,
        "input_power": shaft,
        "output_power": hydraulic,
        "power_loss": shaft - hydraulic,
        "theoretical_flow": q_th,
        "theoretical_torque": t_th,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic pump efficiencies from measured flow and torque",
        version="1.0.0",
        summary=(
            "Volumetric efficiency η_v = Q/(V_g·n), hydromechanical efficiency η_hm = V_g·Δp/(2π·T) and overall "
            "efficiency η_t = η_v·η_hm of a hydraulic pump from a test: flow, pressure difference, speed and shaft "
            "torque. Also the shaft power, the hydraulic power and the loss that turns into heat."
        ),
        keywords=(
            "pump efficiency",
            "volumetric efficiency",
            "mechanical efficiency",
            "hydromechanical efficiency",
            "overall efficiency",
            "pump test",
            "worn pump",
            "液压泵效率",
            "容积效率",
            "机械效率",
            "总效率",
        ),
        inputs=(
            displacement("pump"),
            speed("pump"),
            pressure("pressure_difference", "Pressure difference between outlet and inlet.", "Δp"),
            Param("actual_flow", "Measured flow at the outlet.", unit="L/min", symbol="Q", hard_min=0.0),
            Param(
                "input_torque",
                "Measured torque at the pump shaft.",
                unit="N*m",
                symbol="T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("volumetric_efficiency", "Volumetric efficiency.", "1", "η_v"),
            Output("hydromechanical_efficiency", "Hydromechanical efficiency.", "1", "η_hm"),
            Output("overall_efficiency", "Overall efficiency.", "1", "η_t"),
            Output("input_power", "Shaft power.", "kW", "P_in"),
            Output("output_power", "Hydraulic power delivered.", "kW", "P"),
            Output("power_loss", "Power turned into heat.", "kW", "P_L"),
            Output("theoretical_flow", "Theoretical flow.", "L/min", "Q_th", intermediate=True),
            Output("theoretical_torque", "Theoretical torque.", "N*m", "T_th", intermediate=True),
        ),
        formulas=(
            "η_v = Q/(V_g·n)",
            "η_hm = V_g·Δp/(2π·T)",
            "η_t = η_v·η_hm = Δp·Q/(2π·n·T)",
            "P_L = 2π·n·T − Δp·Q",
        ),
        assumptions=(
            "The flow is measured, or converted, at the outlet pressure; compression of the oil is neglected.",
        ),
        limitations=("Pumps only. In a motor the losses act the other way round, so the expressions invert.",),
        sources=(NPTEL_PUMPS, CFI_FORMULAS),
        related=("mechanical/F-2001", "mechanical/F-2003"),
        formula=_formula,
    )
)
