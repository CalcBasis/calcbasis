"""mechanical/F-8006 — two pressure levels for one hydraulic cylinder compared."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS
from ._oil import positive

CALC_ID = "mechanical/F-8006"


def _formula(v, ctx):
    if v["pressure_1"] == v["pressure_2"]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: both pressures are the same, so there is nothing to compare. No result is returned.",
            hint="Give two different pressure levels.",
        )
    out = {}
    for k in ("1", "2"):
        usable = v[f"pressure_{k}"] * v["pressure_share"]
        area = 100.0 * v["force"] / usable  # cm² from kN and bar
        flow = 6.0 * area * v["speed"]
        out[f"bore_{k}"] = math.sqrt(400.0 * area / math.pi)
        out[f"flow_{k}"] = flow
        out[f"line_bore_{k}"] = math.sqrt(4.0 * flow / (6.0e4 * math.pi * v["line_velocity"])) * 1000.0
        if v["stroke"] is not None:
            out[f"oil_volume_{k}"] = area * v["stroke"] / 1e4
    ratio = v["pressure_2"] / v["pressure_1"]
    out["hydraulic_power"] = v["force"] * v["speed"] / v["pressure_share"]
    out["bore_ratio"] = ratio**-0.5
    out["flow_ratio"] = 1.0 / ratio
    out["stiffness_ratio"] = 1.0 / ratio
    out["frequency_ratio"] = ratio**-0.5
    out["leakage_ratio"] = ratio
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Working pressure level: bore, flow and line size at two pressures",
        version="1.0.0",
        summary=(
            "Cylinder bore, pump flow, line bore and oil volume for the same force and speed at two system "
            "pressures, and how the stiffness of the oil, the natural frequency and the leakage change with the "
            "higher one."
        ),
        keywords=(
            "choose hydraulic system pressure",
            "higher system pressure smaller cylinder",
            "160 bar or 250 bar",
            "operating pressure level selection",
            "pressure level comparison hydraulics",
            "系统压力 选择",
            "工作压力等级",
            "高压 低压 比较 液压",
            "提高系统压力 缸径",
            "液压系统压力选取",
        ),
        inputs=(
            positive("force", "Force of the cylinder.", "kN", "F"),
            positive("speed", "Speed of the cylinder.", "m/s", "v"),
            positive("pressure_1", "First pressure level.", "bar", "p_1"),
            positive("pressure_2", "Second pressure level.", "bar", "p_2"),
            Param(
                "pressure_share",
                "Share of the pressure that is left for the load after the losses in lines and valves.",
                symbol="x_p",
                required=False,
                default=1.0,
                default_reason="no losses",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("stroke", "Stroke of the cylinder.", "mm", "s", required=False),
            positive(
                "line_velocity",
                "Velocity of the oil in the pressure line.",
                "m/s",
                "v_l",
                required=False,
                default=5.0,
                default_reason="common for pressure lines",
            ),
        ),
        outputs=(
            Output("bore_1", "Bore of the cylinder at the first level.", "mm", "D_1"),
            Output("flow_1", "Pump flow at the first level.", "L/min", "Q_1"),
            Output("line_bore_1", "Bore of the pressure line at the first level.", "mm", "d_1"),
            Output("oil_volume_1", "Oil for one stroke at the first level.", "L", "V_1"),
            Output("bore_2", "Bore of the cylinder at the second level.", "mm", "D_2"),
            Output("flow_2", "Pump flow at the second level.", "L/min", "Q_2"),
            Output("line_bore_2", "Bore of the pressure line at the second level.", "mm", "d_2"),
            Output("oil_volume_2", "Oil for one stroke at the second level.", "L", "V_2"),
            Output("hydraulic_power", "Hydraulic power, the same at both levels.", "kW", "P"),
            Output("bore_ratio", "Bore at the second level over the first.", "1", "k_D"),
            Output("flow_ratio", "Flow at the second level over the first.", "1", "k_Q"),
            Output("stiffness_ratio", "Stiffness of the oil column over that at the first level.", "1", "k_c"),
            Output("frequency_ratio", "Natural frequency with the same mass over that at the first level.", "1", "k_f"),
            Output("leakage_ratio", "Leakage through the same gaps over that at the first level.", "1", "k_L"),
        ),
        formulas=(
            "A = F/(x_p·p), D = √(4·A/π)",
            "Q = A·v, V = A·s",
            "d = √[4·Q/(π·v_l)]",
            "P = F·v/x_p",
            "k_D = √(p_1/p_2), k_Q = p_1/p_2",
            "k_c = p_1/p_2, k_f = √(p_1/p_2), k_L = p_2/p_1",
        ),
        assumptions=(
            ("The cap end pushes; the pressure on the rod side is part of the losses."),
            ("The oil has the same bulk modulus at both levels, and the lines are left out of the stiffness."),
        ),
        limitations=(
            ("Round the bore up to a standard cylinder and work on with mechanical/F-3001 and mechanical/F-3003."),
            (
                "Price, noise and wear do not follow from this: pumps for a higher pressure cost more, but tank, "
                "lines and cylinders get smaller."
            ),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/F-3002",
            "mechanical/F-3202",
            "mechanical/F-8301",
            "mechanical/F-5002",
        ),
        formula=_formula,
    )
)
