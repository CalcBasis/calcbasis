"""mechanical/H-2204 — depth of freezing or thawing of uniform ground."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import positive, scope_error
from ._ground import AHTT_ICE, BERGGREN, DAY, DURATION, GROUND_OFFSET, INDEX, SOLID_HEAT, UFC_COLD, depth_factor, soil

CALC_ID = "mechanical/H-2204"


def _formula(v, ctx):
    latent, capacity = soil(v["dry_density"], v["water_content"], v["solid_specific_heat"])
    step = v["surface_index"] / v["duration"]
    ratio, fusion = v["ground_offset"] / step, capacity * step / latent
    if fusion > 20.0 or ratio > 200.0:
        raise scope_error(
            CALC_ID, "the ground holds almost no water or the season is too weak.", "Check index and water."
        )
    factor = depth_factor(ratio, fusion)
    simple = math.sqrt(2.0 * v["conductivity"] * v["surface_index"] * DAY / latent)
    return {
        "depth": factor * simple,
        "stefan_depth": simple,
        "depth_factor": factor,
        "fusion_parameter": fusion,
        "thermal_ratio": ratio,
        "surface_difference": step,
        "latent_heat_volume": latent / 1e6,
        "heat_capacity": capacity / 1e6,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Depth of frost or thaw in uniform ground (modified Berggren)",
        version="1.0.0",
        summary=(
            "Greatest depth to which a season freezes or thaws uniform ground, from the index of the surface, the "
            "water in the soil and the mean temperature of the ground, with the share that the heat of the soil "
            "takes off the simple Stefan depth."
        ),
        keywords=(
            "frost depth modified Berggren",
            "frost penetration depth",
            "thaw depth permafrost",
            "active layer thickness",
            "Stefan equation frost",
            "冻结深度",
            "冻深计算",
            "融化深度",
            "修正贝格伦法",
            "多年冻土活动层",
            "冻土深度",
        ),
        inputs=(
            INDEX,
            DURATION,
            GROUND_OFFSET,
            positive(
                "conductivity",
                "Thermal conductivity of the ground in the state it changes to: frozen for frost, thawed for thaw.",
                "W/(m*K)",
                "k",
            ),
            positive("dry_density", "Dry density of the soil.", "kg/m**3", "ρ_d"),
            positive("water_content", "Water that freezes or thaws, over the dry mass.", "1", "w"),
            SOLID_HEAT,
        ),
        outputs=(
            Output("depth", "Depth of freezing or thawing.", "m", "X"),
            Output("stefan_depth", "Depth from latent heat alone.", "m", "X_0"),
            Output("depth_factor", "Factor for the heat stored in the ground.", "1", "λ"),
            Output("fusion_parameter", "Fusion parameter.", "1", "μ"),
            Output("thermal_ratio", "Ground offset over the mean surface temperature of the season.", "1", "α"),
            Output(
                "surface_difference",
                "Mean distance of the surface temperature from 0 °C in the season.",
                "delta_degC",
                "Δt_s",
            ),
            Output("latent_heat_volume", "Latent heat of the ground per volume.", "MJ/m**3", "L"),
            Output("heat_capacity", "Mean heat capacity of frozen and thawed ground.", "MJ/(m**3*K)", "C"),
        ),
        formulas=(
            "L = ρ_d·w·333.3 kJ/kg, C = ρ_d·(c_s + w·(4220 + 2100)/2 J/(kg·K))",
            "Δt_s = I_s/τ, α = Δt_0/Δt_s, μ = C·Δt_s/L",
            "exp(−g²)/erf(g) − α·exp(−g²)/erfc(g) = √π·g/μ, λ = g·√(2/μ)",
            "X_0 = √(2·k·I_s/L), X = λ·X_0",
        ),
        assumptions=(
            "The surface keeps the mean temperature of the season from its first to its last day.",
            (
                "Frozen and thawed ground have the same heat capacity and conductivity in the factor λ; all the water "
                "given changes its phase at 0 °C."
            ),
        ),
        limitations=(
            "Clays keep part of their water unfrozen: count only the water that freezes.",
            "Design depths of foundations follow the national code and local records, which come first.",
            "Ground with layers, pavement or insulation is in mechanical/H-2205.",
        ),
        sources=(
            BERGGREN,
            UFC_COLD,
            AHTT_ICE,
        ),
        related=(
            "mechanical/H-2205",
            "mechanical/H-2206",
            "mechanical/H-2202",
            "mechanical/H-2104",
        ),
        formula=_formula,
    )
)
