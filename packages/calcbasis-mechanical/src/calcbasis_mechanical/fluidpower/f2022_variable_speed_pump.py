"""mechanical/F-2022 — pump driven at variable speed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MECHANICS, displacement, efficiency
from ._oil import positive

CALC_ID = "mechanical/F-2022"


def _formula(v, ctx):
    vg, p = v["displacement"], v["pressure"]
    leak = vg * v["reference_speed"] / 1000.0 * (1.0 - v["volumetric_efficiency"]) * p / v["reference_pressure"]
    needed = 1000.0 * (v["flow"] + leak) / vg
    speed = max(needed, v["minimum_speed"])
    if speed > v["reference_speed"] * (1.0 + 1e-9):
        ctx.warn(
            "above_reference_speed", "The pump must turn faster than at its rated point; check its permitted speed."
        )
    excess = vg * speed / 1000.0 - leak - v["flow"]
    if v["minimum_speed"] > needed * (1.0 + 1e-9):
        ctx.warn(
            "at_minimum_speed", "The pump cannot turn slowly enough: the rest of the oil goes over the relief valve."
        )
    torque = vg * p / (20.0 * math.pi) / v["mechanical_efficiency"]
    power = torque * speed * math.pi / 30000.0
    fixed = torque * v["reference_speed"] * math.pi / 30000.0
    out = {
        "speed": speed,
        "leakage_flow": leak,
        "holding_speed": 1000.0 * leak / vg,
        "excess_flow": max(0.0, excess),
        "torque": torque,
        "power": power,
        "fixed_speed_power": fixed,
        "saving": 1.0 - power / fixed,
        "efficiency": v["flow"] * p / 600.0 / power,
    }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Variable speed pump drive: speed, torque and saving",
        version="1.0.0",
        summary=(
            "Speed a fixed pump on a frequency converter or servo motor must turn at to deliver a flow at a "
            "pressure, or only to hold the pressure, with the torque, the power and the saving against the same "
            "pump at full speed with a relief valve."
        ),
        keywords=(
            "variable speed pump",
            "servo pump speed",
            "frequency converter hydraulic pump",
            "speed for pressure holding",
            "servo motor hydraulic power unit",
            "变频泵",
            "伺服泵转速",
            "变转速液压泵",
            "伺服液压站节能",
            "保压转速",
        ),
        inputs=(
            displacement("pump"),
            Param("flow", "Flow the circuit needs; 0 to hold a pressure.", unit="L/min", symbol="Q", hard_min=0.0),
            positive("pressure", "Pressure at the pump.", "bar", "p", hard_max=5000.0),
            efficiency("volumetric_efficiency", "Volumetric efficiency of the pump at its rated point.", "η_v"),
            positive(
                "reference_speed",
                "Speed of the rated point, and of the fixed pump it is compared with.",
                "rpm",
                "n_N",
                hard_max=100000.0,
            ),
            positive("reference_pressure", "Pressure of the rated point.", "bar", "p_N", hard_max=5000.0),
            efficiency("mechanical_efficiency", "Hydromechanical efficiency of the pump.", "η_hm"),
            Param(
                "minimum_speed",
                "Lowest speed the pump may turn at under pressure.",
                unit="rpm",
                symbol="n_min",
                required=False,
                default=0.0,
                default_reason="no limit given",
                hard_min=0.0,
                hard_max=100000.0,
            ),
        ),
        outputs=(
            Output("speed", "Speed of the pump.", "rpm", "n"),
            Output("leakage_flow", "Leakage of the pump at this pressure.", "L/min", "Q_L"),
            Output("holding_speed", "Speed that only makes up for the leakage.", "rpm", "n_h"),
            Output("excess_flow", "Oil that flows back over the relief valve at the lowest speed.", "L/min", "Q_x"),
            Output("torque", "Torque at the pump shaft.", "N*m", "T"),
            Output("power", "Shaft power at variable speed.", "kW", "P"),
            Output(
                "fixed_speed_power", "Shaft power of the pump at the rated speed with the same pressure.", "kW", "P_N"
            ),
            Output("saving", "Share of that power that is saved.", "1", "x_P"),
            Output("efficiency", "Hydraulic power over shaft power.", "1", "η"),
        ),
        formulas=(
            "Q_L = V_g·n_N·(1 − η_v)·p/p_N",
            "n_h = Q_L/V_g",
            "n = max[(Q + Q_L)/V_g, n_min]",
            "Q_x = V_g·n − Q_L − Q",
            "T = V_g·p/(2π·η_hm)",
            "P = 2π·n·T, P_N = 2π·n_N·T, x_P = 1 − P/P_N",
            "η = p·Q/P",
        ),
        assumptions=(
            ("The leakage grows in proportion to the pressure and does not depend on the speed."),
            ("The hydromechanical efficiency is taken as constant."),
            ("The fixed pump delivers its full flow against the same pressure, the rest over the relief valve."),
        ),
        limitations=(
            (
                "The losses of the motor and the converter are not included; the converter also takes power at "
                "standstill."
            ),
            (
                "At low speed the friction rises and the bearings lose their oil film: keep to the lowest speed "
                "the maker allows."
            ),
            ("If the oil gets thinner, the leakage and the holding speed rise."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/F-2001",
            "mechanical/F-2002",
            "mechanical/F-8109",
            "mechanical/F-8101",
        ),
        formula=_formula,
    )
)
