"""mechanical/F-2203 — efficiencies and output power of a hydraulic motor from measured values."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._common import ESPOSITO_MOTORS, displacement, pressure, speed
from ._oil import positive

CALC_ID = "mechanical/F-2203"

NPTEL_MOTORS = Source(
    title="NPTEL course 112106175, Module 1, self-evaluation to lectures 10 and 11 (hydraulic motors)",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Questions 2 to 4",
    url="https://archive.nptel.ac.in/content/storage2/courses/112106175/downloads/Module%201/SELF%20EVALUATION/"
    "SE-Lecture%2010%20TO%2011.pdf",
    note="Read for the worked numbers of motor torque, speed and efficiency.",
)


def _formula(v, ctx):
    q_th = v["displacement"] * v["speed"] / 1000.0
    t_th = v["displacement"] * v["pressure_difference"] / (20.0 * math.pi)
    q, torque = v["actual_flow"], v["output_torque"]
    for what, smaller, limit, relation in (
        ("the theoretical flow", q_th, q, "above the measured flow"),
        ("the measured torque", torque, t_th, "above the theoretical torque"),
    ):
        if smaller > limit * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: {what} ({smaller:.4g}) is {relation} ({limit:.4g}), so an efficiency would be above 1. "
                "No result is returned.",
                hint="Check the displacement, the units, and that flow, torque, speed and pressure belong to the same "
                "working point.",
            )
    eta_v, eta_hm = q_th / q, torque / t_th
    hydraulic = v["pressure_difference"] * q / 600.0
    shaft = torque * v["speed"] * math.pi / 30000.0
    return {
        "volumetric_efficiency": eta_v,
        "hydromechanical_efficiency": eta_hm,
        "overall_efficiency": eta_v * eta_hm,
        "output_power": shaft,
        "input_power": hydraulic,
        "power_loss": hydraulic - shaft,
        "theoretical_flow": q_th,
        "theoretical_torque": t_th,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic motor efficiencies and output power from a test",
        version="1.0.0",
        summary=(
            "Volumetric efficiency η_v = V_g·n/Q, hydromechanical efficiency η_hm = 2π·T/(V_g·Δp) and overall "
            "efficiency of a hydraulic motor from measured flow, pressure difference, speed and torque, with the "
            "shaft power and the loss that turns into heat."
        ),
        keywords=(
            "hydraulic motor efficiency",
            "motor output power",
            "volumetric efficiency",
            "hydromechanical efficiency",
            "overall efficiency",
            "motor test",
            "worn motor",
            "液压马达效率",
            "马达总效率",
            "马达输出功率",
            "容积效率",
            "机械效率",
        ),
        inputs=(
            displacement("motor"),
            speed("motor"),
            pressure("pressure_difference", "Pressure difference between inlet and outlet.", "Δp"),
            positive("actual_flow", "Measured flow into the motor, with its leakage.", "L/min", "Q"),
            positive("output_torque", "Measured torque at the shaft.", "N*m", "T"),
        ),
        outputs=(
            Output("volumetric_efficiency", "Volumetric efficiency.", "1", "η_v"),
            Output("hydromechanical_efficiency", "Hydromechanical efficiency.", "1", "η_hm"),
            Output("overall_efficiency", "Overall efficiency.", "1", "η_t"),
            Output("output_power", "Power at the shaft.", "kW", "P_out"),
            Output("input_power", "Hydraulic power taken in.", "kW", "P"),
            Output("power_loss", "Power turned into heat.", "kW", "P_L"),
            Output("theoretical_flow", "Theoretical flow.", "L/min", "Q_th", intermediate=True),
            Output("theoretical_torque", "Theoretical torque.", "N*m", "T_th", intermediate=True),
        ),
        formulas=(
            "η_v = V_g·n/Q",
            "η_hm = 2π·T/(V_g·Δp)",
            "η_t = η_v·η_hm = 2π·n·T/(Δp·Q)",
            "P_out = 2π·n·T, P_L = Δp·Q − P_out",
        ),
        assumptions=("The flow is the one at the inlet pressure; compression of the oil is neglected.",),
        limitations=("Motors only. In a pump the losses act the other way round: use mechanical/F-2002.",),
        sources=(ESPOSITO_MOTORS, NPTEL_MOTORS),
        related=("mechanical/F-2002", "mechanical/F-2201", "mechanical/F-2202"),
        formula=_formula,
    )
)
