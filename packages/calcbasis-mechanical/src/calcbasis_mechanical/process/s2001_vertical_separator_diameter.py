"""mechanical/S-2001 — diameter of a vertical gas-liquid separator."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import (
    GAS_DENSITY,
    GAS_FLOW,
    LIQUID_DENSITY,
    MECHANICS,
    PETROWIKI,
    SEPARATOR_K,
    liquid_heavier,
    positive,
    share,
)

CALC_ID = "mechanical/S-2001"


def _formula(v, ctx):
    liquid_heavier(CALC_ID, v["liquid_density"], v["gas_density"])
    root = math.sqrt((v["liquid_density"] - v["gas_density"]) / v["gas_density"])
    allowed = v["k_factor"] * v["design_share"] * root
    flow = v["gas_flow"] / 3600.0
    area = flow / allowed
    out = {
        "allowable_velocity": allowed,
        "minimum_area": area / v["free_share"],
        "minimum_diameter": 1000.0 * math.sqrt(4.0 * area / (math.pi * v["free_share"])),
    }
    if v["vessel_diameter"] is not None:
        free = v["free_share"] * math.pi * (v["vessel_diameter"] / 1000.0) ** 2 / 4.0
        speed = flow / free
        out["gas_velocity"] = speed
        out["k_actual"] = speed / root
        out["utilization"] = speed / allowed
        out["maximum_gas_flow"] = 3600.0 * allowed * free
        if speed > allowed * (1.0 + 1e-9):
            ctx.warn("carryover", "The gas is faster than allowed; droplets are carried along.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Diameter of a vertical gas-liquid separator",
        version="1.0.0",
        summary=(
            "Smallest inside diameter of an upright separator or knock-out drum for a gas flow, from the K value "
            "and the densities. For a given diameter it returns the gas velocity, the K value reached and the "
            "highest gas flow."
        ),
        keywords=(
            "vertical separator diameter",
            "knock-out drum diameter",
            "KO drum sizing",
            "two-phase separator",
            "scrubber diameter",
            "flash drum diameter",
            "立式分离器直径",
            "气液分离器",
            "分液罐直径",
            "闪蒸罐直径",
        ),
        inputs=(
            GAS_FLOW,
            GAS_DENSITY,
            LIQUID_DENSITY,
            positive(
                "k_factor",
                "Souders-Brown K value (mesh pad about 0.1 m/s; see mechanical/S-1003).",
                "m/s",
                "K",
                soft_max=0.3,
                range_reason="mesh pads and vane packs work below about 0.25 m/s",
            ),
            share(
                "design_share",
                "Share of the K value used in the design.",
                "x_d",
                required=False,
                default=1.0,
                default_reason="no extra margin",
            ),
            share(
                "free_share",
                "Share of the cross-section open to the gas, below 1 with a support ring or a downcomer.",
                "x_A",
                required=False,
                default=1.0,
                default_reason="the whole cross-section is free",
            ),
            positive("vessel_diameter", "Inside diameter of a chosen vessel, to check it.", "mm", "D", required=False),
        ),
        outputs=(
            Output("minimum_diameter", "Smallest inside diameter.", "mm", "D_min"),
            Output("minimum_area", "Smallest cross-section of the vessel.", "m**2", "A_min"),
            Output("allowable_velocity", "Highest gas velocity.", "m/s", "v_max"),
            Output("gas_velocity", "Gas velocity in the chosen vessel.", "m/s", "v"),
            Output("k_actual", "K value reached in the chosen vessel.", "m/s", "K_a"),
            Output("utilization", "Gas velocity over the allowable velocity.", "1", "x_v"),
            Output("maximum_gas_flow", "Highest gas flow of the chosen vessel.", "m**3/h", "Q_max"),
        ),
        formulas=(
            "v_max = x_d·K·√[(ρ_l − ρ_g)/ρ_g]",
            "A_min = Q_g/(x_A·v_max), D_min = √(4·A_min/π)",
            "v = 4·Q_g/(π·x_A·D²), K_a = v·√[ρ_g/(ρ_l − ρ_g)]",
            "x_v = v/v_max, Q_max = x_A·π/4·D²·v_max",
        ),
        assumptions=(("The gas flows straight up and evenly over the free cross-section."),),
        limitations=(
            (
                "The height, the liquid hold-up and the nozzles are separate steps: mechanical/S-1103 and "
                "mechanical/S-1201."
            ),
            ("Use the largest gas flow at the lowest pressure of all operating cases."),
        ),
        sources=(
            MECHANICS,
            SEPARATOR_K,
            PETROWIKI,
        ),
        related=(
            "mechanical/S-1003",
            "mechanical/S-1005",
            "mechanical/S-1103",
            "mechanical/S-1201",
        ),
        formula=_formula,
    )
)
