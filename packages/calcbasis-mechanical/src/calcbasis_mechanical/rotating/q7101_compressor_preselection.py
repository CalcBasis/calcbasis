"""mechanical/Q-7101 — first choice of a centrifugal compressor: stages, speed and diameter."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import HEAT_RATIO, IDEAL_GAS, KELVIN, R_GAS, SIMILARITY, scope_error

CALC_ID = "mechanical/Q-7101"


def _formula(v, ctx):
    k = v["heat_capacity_ratio"]
    rise = (k - 1.0) / (k * v["polytropic_efficiency"])
    if rise >= 1.0:
        raise scope_error(
            CALC_ID, "with this efficiency the gas would not get smaller.", "Check polytropic_efficiency."
        )
    kelvin = v["suction_temperature"] + KELVIN
    unit = v["compressibility"] * R_GAS / v["molar_mass"] * kelvin  # kJ/kg
    work, psi = v["polytropic_work"], v["head_coefficient"]
    stages = max(1, math.ceil(work * 1000.0 / (psi * v["largest_tip_speed"] ** 2) - 1e-9))
    if stages > 50:
        raise scope_error(
            CALC_ID, "more than 50 stages are needed.", "Check polytropic_work, or cool the gas between casings."
        )
    tip = math.sqrt(work * 1000.0 / (stages * psi))
    diameter = math.sqrt(4.0 * v["suction_flow"] / 3600.0 / (math.pi * v["flow_coefficient"] * tip))
    hot = 1.0 + rise * work / unit
    before_last = 1.0 + rise * work * (stages - 1) / stages / unit
    if math.log(hot) / rise > 200.0:
        raise scope_error(
            CALC_ID, "the pressure ratio has no practical meaning.", "Check polytropic_work and molar_mass."
        )
    mach = tip / math.sqrt(k * unit * 1000.0)
    if mach > 1.0:
        ctx.warn(
            "above_sound",
            "The tips run faster than sound in the suction gas: the range between surge and choke gets narrow.",
        )
    if hot * kelvin - KELVIN > 200.0:
        ctx.warn("hot_discharge", "The gas leaves above 200 °C: cool it between two sections and size each on its own.")
    return {
        "stages": stages,
        "speed": 60.0 * tip / (math.pi * diameter),
        "impeller_diameter": 1000.0 * diameter,
        "tip_speed": tip,
        "mach_number": mach,
        "last_flow_coefficient": v["flow_coefficient"] * before_last ** (1.0 - 1.0 / rise),
        "pressure_ratio": hot ** (1.0 / rise),
        "discharge_temperature": hot * kelvin - KELVIN,
    }


register(
    Calculation(
        id=CALC_ID,
        name="First choice of a centrifugal compressor: stages, speed and diameter",
        version="1.0.0",
        summary="Number of stages, impeller diameter, speed and machine Mach number of a centrifugal compressor from the suction flow, the polytropic work and the coefficients of head and flow, with the flow coefficient of the last stage.",
        keywords=(
            "centrifugal compressor sizing",
            "number of stages",
            "flow coefficient",
            "head coefficient",
            "machine Mach number",
            "tip speed",
            "离心压缩机选型",
            "级数",
            "流量系数",
            "能头系数",
            "机器马赫数",
            "叶轮直径",
        ),
        inputs=(
            Param(
                "suction_flow",
                "Flow at suction conditions.",
                unit="m**3/h",
                symbol="Q_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "polytropic_work",
                "Polytropic work of the whole machine per kilogram.",
                unit="kJ/kg",
                symbol="w_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "head_coefficient",
                "Polytropic work of a stage over the square of the tip speed.",
                symbol="ψ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "flow_coefficient",
                "Flow of the first stage over π/4·D²·u.",
                symbol="φ_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.3,
            ),
            Param(
                "largest_tip_speed",
                "Largest tip speed that the impeller material and the gas allow.",
                unit="m/s",
                symbol="u_max",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=700.0,
            ),
            Param(
                "suction_temperature",
                "Suction temperature.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "molar_mass", "Molar mass of the gas.", unit="g/mol", symbol="M", hard_min=0.0, hard_min_exclusive=True
            ),
            HEAT_RATIO,
            Param(
                "polytropic_efficiency",
                "Polytropic efficiency.",
                symbol="η_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "compressibility",
                "Compressibility factor.",
                symbol="Z",
                required=False,
                default=1.0,
                default_reason="ideal gas",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("stages", "Number of stages.", "1", "i"),
            Output("speed", "Speed.", "rpm", "n"),
            Output("impeller_diameter", "Outer diameter of the impellers.", "mm", "D"),
            Output("tip_speed", "Tip speed.", "m/s", "u"),
            Output("mach_number", "Tip speed over the speed of sound at the suction.", "1", "Ma_u"),
            Output("last_flow_coefficient", "Flow coefficient of the last stage with the same diameter.", "1", "φ_i"),
            Output("pressure_ratio", "Pressure ratio that the work gives.", "1", "Π"),
            Output("discharge_temperature", "Discharge temperature without cooling.", "degC", "t_2"),
        ),
        formulas=(
            "i = ⌈w_p/(ψ·u_max²)⌉, u = √[w_p/(i·ψ)]",
            "D = √[4·Q_1/(π·φ_1·u)], n = u/(π·D)",
            "Ma_u = u/√(k·Z·R·T_1)",
            "m = (k − 1)/(k·η_p), θ = 1 + m·w/(Z·R·T_1), Π = θ^(1/m)",
            "φ_i = φ_1·θ^(1 − 1/m), w = w_p·(i − 1)/i",
        ),
        assumptions=(
            "All stages have the same diameter, head coefficient and efficiency.",
            "The gas is not cooled between the stages.",
            "k and Z do not change along the machine.",
        ),
        limitations=(
            "Head and flow coefficients of real stages come from the maker; the choice of the first one fixes the shape of the impeller.",
            "Strength of the impellers, critical speeds and the number of stages that fit on one shaft are not checked.",
            "The result is a first size, not a design.",
        ),
        sources=(
            SIMILARITY,
            IDEAL_GAS,
        ),
        related=(
            "mechanical/Q-7001",
            "mechanical/Q-7301",
            "mechanical/Q-7009",
        ),
        formula=_formula,
    )
)
