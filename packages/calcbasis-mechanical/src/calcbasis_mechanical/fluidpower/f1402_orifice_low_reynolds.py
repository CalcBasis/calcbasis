"""mechanical/F-1402 — orifice flow at low Reynolds numbers."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._oil import positive
from ._reynolds_cd import (
    LAMINAR_COEFFICIENT,
    TURBULENT_CD,
    WU_ORIFICE,
    flow_of,
    ideal_velocity,
    reynolds,
    sharp_edge_cd,
)

CALC_ID = "mechanical/F-1402"


def _formula(v, ctx):
    d, mu, rho = v["orifice_diameter"], v["dynamic_viscosity"], v["density"]
    top, delta = v["turbulent_coefficient"], v["laminar_coefficient"]
    speed = ideal_velocity(v["pressure_difference"], rho)
    ideal_re = reynolds(speed, d, mu, rho)
    cd = sharp_edge_cd(ideal_re, top, delta)
    settled = (math.log(20.0) * top / delta) ** 2
    needed = settled * mu / (rho * d) / (0.95 * top)
    flow, turbulent = flow_of(cd, d, speed), flow_of(top, d, speed)
    if cd < 0.95 * top:
        ctx.warn(
            "depends_on_viscosity", "The flow changes with the oil temperature: the orifice is not yet fully turbulent."
        )
    return {
        "flow": flow,
        "discharge_coefficient": cd,
        "reynolds_number": cd * ideal_re,
        "turbulent_flow": turbulent,
        "flow_share": cd / top,
        "settled_reynolds": settled,
        "settled_pressure": rho * needed**2 / 2.0e5,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Orifice flow with thick oil: discharge coefficient at a low Reynolds number",
        version="1.0.0",
        summary=(
            "Flow through a sharp-edged orifice when the oil is thick or the hole small, so that the discharge "
            "coefficient is no longer constant, with the Reynolds number and the pressure above which the usual "
            "coefficient holds."
        ),
        keywords=(
            "discharge coefficient Reynolds number",
            "orifice flow thick oil",
            "laminar orifice flow",
            "cold oil orifice",
            "transition orifice",
            "流量系数 雷诺数",
            "小孔流量 粘度",
            "层流 紊流 节流孔",
            "冷油 节流孔",
            "低雷诺数流量系数",
        ),
        inputs=(
            positive("orifice_diameter", "Diameter of the hole.", "mm", "d"),
            positive("pressure_difference", "Pressure drop over the hole.", "bar", "Δp", hard_max=5000.0),
            positive(
                "dynamic_viscosity", "Dynamic viscosity of the oil: kinematic viscosity times density.", "mPa*s", "μ"
            ),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
            Param(
                "turbulent_coefficient",
                "Discharge coefficient in fully turbulent flow.",
                symbol="C_t",
                required=False,
                default=TURBULENT_CD,
                default_reason="sharp edge",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "laminar_coefficient",
                "Laminar coefficient: at very low Reynolds numbers C_d = δ·√Re.",
                symbol="δ",
                required=False,
                default=LAMINAR_COEFFICIENT,
                default_reason="sharp edge",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("flow", "Flow through the hole.", "L/min", "Q"),
            Output("discharge_coefficient", "Discharge coefficient at this Reynolds number.", "1", "C_d"),
            Output("reynolds_number", "Reynolds number of the mean velocity in the hole.", "1", "Re"),
            Output("turbulent_flow", "Flow with the constant turbulent coefficient.", "L/min", "Q_t"),
            Output("flow_share", "Flow over the flow with the constant coefficient.", "1", "x_Q"),
            Output(
                "settled_reynolds",
                "Reynolds number at which 95 % of the turbulent coefficient is reached.",
                "1",
                "Re_95",
            ),
            Output("settled_pressure", "Pressure drop at that Reynolds number.", "bar", "p_95"),
        ),
        formulas=(
            "Q = C_d·(π·d²/4)·√(2·Δp/ρ)",
            "C_d = C_t·[1 − e^(−δ·√Re/C_t)]",
            "Re = 4·ρ·Q/(π·d·μ)",
            "Q_t = C_t·(π·d²/4)·√(2·Δp/ρ), x_Q = Q/Q_t",
            "Re_95 = (C_t·ln 20/δ)²",
            "p_95 = (ρ/2)·[Re_95·μ/(0.95·C_t·ρ·d)]²",
        ),
        assumptions=(
            ("The hole has a sharp edge, is short compared with its diameter and small compared with the line."),
        ),
        limitations=(
            (
                "The model has no overshoot: measured coefficients of sharp edges can lie some percent above the "
                "turbulent value at medium Reynolds numbers."
            ),
            ("A hole that is longer than about its diameter belongs in mechanical/F-1404."),
            ("Cavitation is not checked."),
        ),
        sources=(WU_ORIFICE,),
        related=(
            "mechanical/F-1401",
            "mechanical/F-1404",
            "mechanical/F-1103",
        ),
        formula=_formula,
    )
)
