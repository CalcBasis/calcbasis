"""mechanical/S-1201 — nozzle size from the momentum limit."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, PETROWIKI, positive

CALC_ID = "mechanical/S-1201"


def _formula(v, ctx):
    qg, ql = v["gas_flow"] / 3600.0, v["liquid_flow"] / 3600.0
    if qg + ql <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the gas flow and the liquid flow are both zero.",
            hint="Give at least one flow.",
        )
    for flow, density in (("gas_flow", "gas_density"), ("liquid_flow", "liquid_density")):
        if v[flow] > 0.0 and v[density] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {density} is needed because {flow} is not zero.",
                hint="Give the density at the pressure and temperature in the nozzle.",
            )
    mass = qg * (v["gas_density"] or 0.0) + ql * (v["liquid_density"] or 0.0)
    rho = mass / (qg + ql)
    limit = math.sqrt(v["momentum_limit"] / rho)
    if v["velocity_limit"] is not None:
        limit = min(limit, v["velocity_limit"])
    area = (qg + ql) / limit
    out = {
        "minimum_diameter": 1000.0 * math.sqrt(4.0 * area / math.pi),
        "mixture_density": rho,
        "allowable_velocity": limit,
    }
    if v["nozzle_diameter"] is not None:
        speed = (qg + ql) / (math.pi * (v["nozzle_diameter"] / 1000.0) ** 2 / 4.0)
        out["velocity"] = speed
        out["momentum"] = rho * speed**2
        out["utilization"] = speed / limit
        if speed > limit * (1.0 + 1e-9):
            ctx.warn("nozzle_too_small", "The nozzle is smaller than the limits allow.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vessel nozzle size from the momentum limit",
        version="1.0.0",
        summary=(
            "Smallest inside diameter of an inlet or outlet nozzle that keeps the momentum ρ·v² of the mixture, "
            "and if you wish its velocity, below a limit. Checks a chosen nozzle as well."
        ),
        keywords=(
            "nozzle sizing separator",
            "inlet momentum",
            "rho v squared",
            "inlet device momentum limit",
            "vessel nozzle velocity",
            "接管口径",
            "进口动量",
            "ρv² 限值",
            "入口装置",
            "分离器进口接管",
        ),
        inputs=(
            Param(
                "gas_flow",
                "Gas flow at the conditions in the nozzle; 0 for a liquid nozzle.",
                unit="m**3/h",
                symbol="Q_g",
                required=False,
                default=0.0,
                default_reason="no gas",
                hard_min=0.0,
            ),
            positive("gas_density", "Density of the gas.", "kg/m**3", "ρ_g", required=False),
            Param(
                "liquid_flow",
                "Liquid flow; 0 for a gas nozzle.",
                unit="m**3/h",
                symbol="Q_l",
                required=False,
                default=0.0,
                default_reason="no liquid",
                hard_min=0.0,
            ),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_l", required=False),
            positive(
                "momentum_limit",
                "Highest ρ·v² allowed, in Pa (= kg/(m·s²)). Guide values for inlets: about 1000 Pa for a plain "
                "pipe, 9000 Pa for a vane inlet; the maker of the inlet device gives the value.",
                "Pa",
                "J_max",
            ),
            positive("velocity_limit", "Highest velocity allowed, if there is one.", "m/s", "v_lim", required=False),
            positive(
                "nozzle_diameter", "Inside diameter of a chosen nozzle, to check it.", "mm", "d_n", required=False
            ),
        ),
        outputs=(
            Output("minimum_diameter", "Smallest inside diameter.", "mm", "d_min"),
            Output("allowable_velocity", "Velocity at the governing limit.", "m/s", "v_max"),
            Output("mixture_density", "Density of the mixture without slip.", "kg/m**3", "ρ_m"),
            Output("velocity", "Velocity in the chosen nozzle.", "m/s", "v"),
            Output("momentum", "Momentum in the chosen nozzle.", "Pa", "J"),
            Output("utilization", "Velocity over the allowable velocity.", "1", "x_v"),
        ),
        formulas=(
            "ρ_m = (Q_g·ρ_g + Q_l·ρ_l)/(Q_g + Q_l)",
            "v_max = √(J_max/ρ_m), at most v_lim",
            "d_min = √[4·(Q_g + Q_l)/(π·v_max)]",
            "v = 4·(Q_g + Q_l)/(π·d_n²), J = ρ_m·v², x_v = v/v_max",
        ),
        assumptions=(("Gas and liquid move with the same velocity."),),
        limitations=(
            (
                "The limit is a rule of thumb that keeps the inlet from shattering droplets; it is not a strength "
                "or erosion check (mechanical/P-430)."
            ),
        ),
        sources=(
            MECHANICS,
            PETROWIKI,
        ),
        related=(
            "mechanical/S-1003",
            "mechanical/S-2001",
            "mechanical/P-430",
        ),
        formula=_formula,
    )
)
