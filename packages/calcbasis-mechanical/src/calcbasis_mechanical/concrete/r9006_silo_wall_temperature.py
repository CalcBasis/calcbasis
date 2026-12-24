"""mechanical/R-9006 — Temperature forces in a concrete silo wall (GB 50077)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._prestress import signed
from ._silo import SCOPE_SILO, gb50077

CALC_ID = "mechanical/R-9006"


def _formula(v, ctx):
    h, e = v["thickness"], 1000.0 * v["concrete_modulus"]
    layer = v["goods_layer"] / v["goods_conductivity"] if v["goods_layer"] > 0.0 else 0.0
    inside = 1.0 / v["inner_transfer"] if v["inner_transfer"] is not None else 0.0
    wall = h / 1000.0 / v["wall_conductivity"]
    whole = inside + layer + wall + 1.0 / v["outer_transfer"]
    gradient = (v["goods_temperature"] - v["air_temperature"]) / whole * wall
    sun = 0.5 * v["sun_difference"] * math.cos(math.radians(v["sun_angle"]))
    full = gradient - sun if gradient * sun < 0.0 else gradient
    share, ratio, alpha = v["gradient_factor"], v["poisson"], v["expansion"]
    stress = share * alpha * full * e / (2.0 * (1.0 - ratio))
    moment = stress * h**2 / 6.0 / 1000.0
    push = v["season_factor"] * alpha * v["season_difference"] * e * h
    if abs(stress) > v["tensile_strength"]:
        ctx.warn(
            "cracks",
            "The stress is above the tensile strength of the concrete, so the wall cracks. Use a factor for the cracked wall, and check the crack width.",
        )
    return {
        "difference": gradient,
        "used_difference": full,
        "moment": abs(moment),
        "stress": abs(stress),
        "sun_part": sun,
        "season_force": push,
        "season_stress": push / h,
        "utilization": 100.0 * abs(stress) / v["tensile_strength"],
        "resistance": whole,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Temperature forces in a concrete silo wall (GB 50077)",
        version="1.0.0",
        summary="Temperature difference through the wall of a round concrete silo with hot goods, with the sun on it, or in a new season, and the moments, stresses and forces that it causes, to GB 50077.",
        keywords=(
            "silo wall temperature",
            "hot goods",
            "cement silo",
            "sun on the wall",
            "thermal moment",
            "筒仓",
            "温度作用",
            "热贮料",
            "日照温差",
            "季节温差",
            "GB 50077",
        ),
        inputs=(
            positive("thickness", "Thickness of the wall.", "mm", "h"),
            signed("goods_temperature", "Temperature of the goods.", "degC", "T_s"),
            signed("air_temperature", "Temperature of the air outside.", "degC", "T_a"),
            positive("concrete_modulus", "Elastic modulus of the concrete.", "GPa", "E"),
            positive("tensile_strength", "Characteristic tensile strength of the concrete.", "MPa", "f_tk"),
            zero(
                "goods_layer",
                "Thickness of a layer of goods at rest on the wall that keeps the heat in.",
                "m",
                "h_1",
                "no such layer",
            ),
            Param(
                "goods_conductivity",
                "Thermal conductivity of the goods.",
                unit="W/(m*K)",
                symbol="λ_1",
                default=0.3,
                default_reason="dry powder; use the value of your goods",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_conductivity",
                "Thermal conductivity of the wall.",
                unit="W/(m*K)",
                symbol="λ_2",
                default=1.74,
                default_reason="reinforced concrete, GB 50176",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive(
                "inner_transfer",
                "Heat transfer factor between goods and wall. The goods touch the wall if left out.",
                "W/(m**2*K)",
                "α_i",
                False,
            ),
            Param(
                "outer_transfer",
                "Heat transfer factor from the wall to the air.",
                unit="W/(m**2*K)",
                symbol="α_k",
                default=23.0,
                default_reason="wall in the open in winter, GB 50176",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            zero(
                "sun_difference",
                "Temperature difference of the sunny side from the sun. It counts only if it makes the difference in the wall larger.",
                "delta_degC",
                "Δ T_a",
                "no sun",
            ),
            Param(
                "sun_angle",
                "Angle of the point on the wall from the direction of the sun.",
                unit="deg",
                symbol="φ",
                default=0.0,
                default_reason="the sunniest point",
                hard_min=0.0,
                hard_max=90.0,
            ),
            signed(
                "season_difference",
                "Mean temperature of the wall now less that at the time of building.",
                "delta_degC",
                "Δ T_m",
                0.0,
                "left out",
            ),
            Param(
                "expansion",
                "Thermal expansion of concrete.",
                unit="1/K",
                symbol="α_t",
                default=1e-05,
                default_reason="GB/T 50010, 4.1.8",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "poisson",
                "Poisson ratio of concrete.",
                unit="1",
                symbol="μ_c",
                default=0.2,
                default_reason="GB/T 50010, 4.1.8",
                hard_min=0.0,
                hard_max=0.3,
            ),
            Param(
                "gradient_factor",
                "Stiffness left for the difference through the wall.",
                unit="1",
                symbol="k_1",
                default=0.65,
                default_reason="GB 50077, 4.3.1",
                hard_min=0.1,
                hard_max=1.0,
            ),
            Param(
                "season_factor",
                "Stiffness left for the seasons.",
                unit="1",
                symbol="k_2",
                default=0.5,
                default_reason="GB 50077, 4.3.1: 0.20 to 0.50",
                hard_min=0.1,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output(
                "difference",
                "Temperature difference between the two faces from the goods and the air.",
                "delta_degC",
                "T_D",
            ),
            Output("used_difference", "Temperature difference that was used for the moment.", "delta_degC", "Δ T"),
            Output("moment", "Moment in both directions. The cold face is pulled.", "kN*m/m", "M_z"),
            Output("stress", "Largest stress of the uncracked wall from it.", "MPa", "σ_max"),
            Output("sun_part", "Part of the sun at this point.", "delta_degC", "t_φ"),
            Output(
                "season_force",
                "Force in a fully held wall from the season. Positive when the wall is pushed.",
                "kN/m",
                "p_c",
            ),
            Output("season_stress", "Stress from this force.", "MPa", "σ_c"),
            Output("utilization", "Stress over the tensile strength.", "percent", "η"),
            Output("resistance", "Thermal resistance from the goods to the air.", "m**2*K/W", "R_0"),
        ),
        formulas=(
            "T_D = (T_s − T_a)/R_0·h/λ_2",
            "R_0 = 1/α_i + h_1/λ_1 + h/λ_2 + 1/α_k",
            "t_φ = 0.5·Δ T_a·cos(φ)",
            "σ_max = k_1·α_t·Δ T·E/[2·(1 − μ_c)]",
            "M_z = σ_max·h²/6, the same in both directions",
            "p_c = k_2·α_t·Δ T_m·E·h",
            "η = σ_max/f_tk",
        ),
        assumptions=(
            "The heat flow is steady and goes straight through the wall.",
            "The wall cannot turn, as in a closed ring far from its edges. Hoop moment and vertical moment are the same there, as the note of 4.3.6 allows.",
            "The sun warms the outer face. So it adds to the difference only when the goods are colder than the air.",
        ),
        limitations=(
            SCOPE_SILO,
            "Near the roof and the bottom the wall also bends as a shell. That needs more study.",
            "The factor for the seasons is for a fully held wall. Only the lower part of the wall is held like that.",
            "Add the pressure of the goods to these forces (R-9001).",
        ),
        sources=(gb50077("4.3.1 to 4.3.7", "Temperature differences and forces in the walls of silos."),),
        related=(
            "mechanical/R-9001",
            "mechanical/R-9103",
            "mechanical/R-9004",
        ),
        formula=_formula,
    )
)
