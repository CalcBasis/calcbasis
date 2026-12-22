"""mechanical/F-2208 — two hydraulic motors in series or side by side."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import DISPLACEMENT_HINT, MECHANICS, efficiency, pressure
from ._oil import positive

CALC_ID = "mechanical/F-2208"

POWER_MOTION_CIRCUITS = Source(
    title="Engineering essentials: hydraulic motor circuits",
    publisher="Power & Motion",
    license_status="method_cited",
    url="https://www.powermotiontech.com/hydraulics/hydraulic-pumps-motors/article/21882805/engineering-essentials-hydraulic-motor-circuits",
    note="Read for the statement that in series the pump pressure is the sum of the pressure drops, and that in "
    "parallel it can be lower.",
)


def _formula(v, ctx):
    v1, v2 = v["displacement_1"], v["displacement_2"]
    t1, t2 = v["torque_1"], v["torque_2"]
    eta, leak = v["mechanical_efficiency"], v["volumetric_efficiency"]
    if v["connection"] == "series":
        drops = [20.0 * math.pi * t / (disp * eta) for t, disp in ((t1, v1), (t2, v2))]
        inlet = sum(drops) + v["return_pressure"]
        speeds = [1000.0 * v["flow"] * leak / disp for disp in (v1, v2)]
        flows = [v["flow"], v["flow"]]
    else:
        drop = 20.0 * math.pi * (t1 + t2) / ((v1 + v2) * eta)
        drops, inlet = [drop, drop], drop + v["return_pressure"]
        speeds = [1000.0 * v["flow"] * leak / (v1 + v2)] * 2
        flows = [v["flow"] * disp / (v1 + v2) for disp in (v1, v2)]
    out = {
        "inlet_pressure": inlet,
        "speed_1": speeds[0],
        "speed_2": speeds[1],
        "drop_1": drops[0],
        "drop_2": drops[1],
        "flow_1": flows[0],
        "flow_2": flows[1],
        "shaft_power": 2.0 * math.pi * (t1 * speeds[0] + t2 * speeds[1]) / 6e4,
    }
    if v["connection"] == "series":
        out["middle_pressure"] = drops[1] + v["return_pressure"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Two hydraulic motors in series or in parallel: speed, pressure and flow",
        version="1.0.0",
        summary=(
            "Speeds, pressure drops and flows of two hydraulic motors that take the oil one after the other, or "
            "that sit side by side on the same shaft or the same ground and share the flow."
        ),
        keywords=(
            "motors in series",
            "motors in parallel",
            "two hydraulic motors",
            "motor circuit",
            "series parallel shift",
            "wheel motors",
            "马达串联",
            "马达并联",
            "双马达",
            "马达串并联",
        ),
        inputs=(
            Param(
                "connection",
                "series: the second motor takes the oil of the first. parallel_coupled: both turn at the "
                "same speed, on one shaft or over the ground.",
                kind="choice",
                choices=("series", "parallel_coupled"),
            ),
            positive("flow", "Flow of the pump.", "L/min", "Q"),
            positive("displacement_1", f"Displacement of the first motor. {DISPLACEMENT_HINT}", "cm**3/rev", "V_1"),
            positive("displacement_2", "Displacement of the second motor.", "cm**3/rev", "V_2"),
            Param("torque_1", "Load torque at the first motor.", unit="N*m", symbol="T_1", hard_min=0.0),
            Param("torque_2", "Load torque at the second motor.", unit="N*m", symbol="T_2", hard_min=0.0),
            pressure(
                "return_pressure",
                "Pressure behind the last motor.",
                "p_r",
                required=False,
                default=0.0,
                default_reason="return line without loss",
            ),
            efficiency(
                "mechanical_efficiency",
                "Hydraulic-mechanical efficiency of each motor.",
                "η_hm",
                required=False,
                default=1.0,
                default_reason="loss left out; take the value of the catalogue",
            ),
            efficiency(
                "volumetric_efficiency",
                "Volumetric efficiency of each motor.",
                "η_v",
                required=False,
                default=1.0,
                default_reason="leakage left out; take the value of the catalogue",
            ),
        ),
        outputs=(
            Output("inlet_pressure", "Pressure in front of the motors.", "bar", "p_1"),
            Output("speed_1", "Speed of the first motor.", "rpm", "n_1"),
            Output("speed_2", "Speed of the second motor.", "rpm", "n_2"),
            Output("drop_1", "Pressure difference over the first motor.", "bar", "Δp_1"),
            Output("drop_2", "Pressure difference over the second motor.", "bar", "Δp_2"),
            Output("middle_pressure", "Pressure between the motors in series.", "bar", "p_m"),
            Output("flow_1", "Flow through the first motor.", "L/min", "Q_1"),
            Output("flow_2", "Flow through the second motor.", "L/min", "Q_2"),
            Output("shaft_power", "Power of both shafts.", "kW", "P"),
        ),
        formulas=(
            "series: Δp_i = 2·π·T_i/(V_i·η_hm), p_1 = Δp_1 + Δp_2 + p_r",
            "series: n_i = Q·η_v/V_i, p_m = Δp_2 + p_r",
            "parallel: Δp = 2·π·(T_1 + T_2)/[(V_1 + V_2)·η_hm], p_1 = Δp + p_r",
            "parallel: n = Q·η_v/(V_1 + V_2), Q_i = Q·V_i/(V_1 + V_2)",
            "P = 2·π·(T_1·n_1 + T_2·n_2)",
        ),
        assumptions=(
            ("In series the whole flow reaches the second motor: the leakage of the first passes on."),
            ("In parallel the torques are shared by the coupling in the ratio of the displacements."),
        ),
        limitations=(
            (
                "Two motors side by side without a coupling do not share the flow: the one with the lighter load "
                "runs first and fastest. They need a flow divider."
            ),
            ("In series the first motor stands under the pressure of the second: check its case and shaft seal."),
        ),
        sources=(
            MECHANICS,
            POWER_MOTION_CIRCUITS,
        ),
        related=(
            "mechanical/F-2202",
            "mechanical/F-2203",
            "mechanical/F-2210",
            "mechanical/F-8106",
        ),
        formula=_formula,
    )
)
