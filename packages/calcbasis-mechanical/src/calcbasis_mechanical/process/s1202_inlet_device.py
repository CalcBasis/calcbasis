"""mechanical/S-1202 — choice of the inlet device of a separator."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, register

from ._common import INLET_DEVICES, MECHANICS, positive

CALC_ID = "mechanical/S-1202"

# lower and upper end of the greatest usual momentum in Pa
LIMITS = {
    "deflector": (1500.0, 2000.0),
    "half_pipe": (3000.0, 3500.0),
    "vane": (5000.0, 7000.0),
    "cyclone": (8000.0, 10000.0),
}


def _formula(v, ctx):
    qg, ql = v["gas_flow"] / 3600.0, v["liquid_flow"] / 3600.0
    flow = qg + ql
    if flow <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the gas flow and the liquid flow are both zero.",
            hint="Give at least one flow.",
        )
    rho = (qg * v["gas_density"] + ql * v["liquid_density"]) / flow
    speed = flow / (math.pi * (v["nozzle_diameter"] / 1000.0) ** 2 / 4.0)
    momentum = rho * speed**2
    out = {"momentum": momentum, "velocity": speed, "mixture_density": rho}
    for name, (low, _) in LIMITS.items():
        out[f"{name}_diameter"] = 1000.0 * math.sqrt(4.0 * flow / math.pi / math.sqrt(low / rho))
        out[f"{name}_use"] = momentum / low
    if momentum > LIMITS["cyclone"][0] * (1.0 + 1e-9):
        ctx.warn("nozzle_too_small", "The momentum is above the usual range of every device: take a larger nozzle.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Inlet device of a separator by momentum",
        version="1.0.0",
        summary=(
            "Momentum of the feed in the inlet nozzle and the devices that suit it: deflector plate, half pipe, "
            "vane inlet or inlet cyclones. With the smallest nozzle for each."
        ),
        keywords=(
            "separator inlet device",
            "half-pipe inlet",
            "vane inlet device",
            "inlet cyclone",
            "deflector plate",
            "schoepentoeter",
            "inlet momentum limit",
            "入口装置选择",
            "半管入口",
            "叶片式入口分布器",
            "旋流入口",
            "进口挡板",
            "入口动量",
        ),
        inputs=(
            Param("gas_flow", "Gas flow at the conditions in the nozzle.", unit="m**3/h", symbol="Q_g", hard_min=0.0),
            positive("gas_density", "Density of the gas.", "kg/m**3", "ρ_g"),
            Param("liquid_flow", "Liquid flow.", unit="m**3/h", symbol="Q_l", hard_min=0.0),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_l"),
            positive("nozzle_diameter", "Inside diameter of the inlet nozzle.", "mm", "d_n"),
        ),
        checks=(
            Check(
                "liquid_heavier",
                "hard",
                "The liquid must be denser than the gas",
                lambda v: v["liquid_density"] > v["gas_density"],
                hint="Check whether the two densities were swapped.",
            ),
        ),
        outputs=(
            Output("momentum", "Momentum of the mixture in the nozzle.", "Pa", "J"),
            Output("velocity", "Velocity in the nozzle.", "m/s", "v"),
            Output("mixture_density", "Density of the mixture without slip.", "kg/m**3", "ρ_m"),
            Output("deflector_use", "Momentum over the usual limit of a deflector plate.", "1", "x_1"),
            Output("half_pipe_use", "Momentum over the usual limit of a half pipe.", "1", "x_2"),
            Output("vane_use", "Momentum over the usual limit of a vane inlet.", "1", "x_3"),
            Output("cyclone_use", "Momentum over the usual limit of inlet cyclones.", "1", "x_4"),
            Output("deflector_diameter", "Smallest nozzle for a deflector plate.", "mm", "d_1"),
            Output("half_pipe_diameter", "Smallest nozzle for a half pipe.", "mm", "d_2"),
            Output("vane_diameter", "Smallest nozzle for a vane inlet.", "mm", "d_3"),
            Output("cyclone_diameter", "Smallest nozzle for inlet cyclones.", "mm", "d_4"),
        ),
        formulas=(
            "ρ_m = (Q_g·ρ_g + Q_l·ρ_l)/(Q_g + Q_l)",
            "v = 4·(Q_g + Q_l)/(π·d_n²), J = ρ_m·v²",
            "J_i = 1500, 3000, 5000, 8000 Pa (deflector, half pipe, vane, cyclone)",
            "x_i = J/J_i, d_i = √[4·(Q_g + Q_l)/(π·√(J_i/ρ_m))]",
        ),
        assumptions=(
            ("Gas and liquid move with the same velocity."),
            (
                "The lower end of each range is used: 1500 to 2000 Pa, 3000 to 3500 Pa, 5000 to 7000 Pa and 8000 "
                "to 10,000 Pa."
            ),
        ),
        limitations=(
            ("The ranges are usual values. The maker of the device gives the binding limit."),
            ("Slugs, sand, foam and the space in the vessel decide as well."),
        ),
        sources=(
            INLET_DEVICES,
            MECHANICS,
        ),
        related=(
            "mechanical/S-1201",
            "mechanical/S-2002",
            "mechanical/S-1005",
        ),
        formula=_formula,
    )
)
