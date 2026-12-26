"""mechanical/X-5109 — hollow fibre membrane contactor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import inner_fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-5109"


NPTEL = Source(
    title="Mass Transfer Operation 1, module 3, lecture 4: mass transfer coefficient correlations",
    publisher="National Programme on Technology Enhanced Learning (NPTEL)",
    license_status="method_cited",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103035/module3/lec4.pdf",
    note="Equation 3.50: liquid in the fibres, Sh = 1.62·(Pe·d/L)^(1/3) for Re below 2100.",
)
THEORY = own(
    "Resistances of a hollow fibre and balance of the module",
    "Liquid, wall and gas in series, each with its own surface; exponential decay along the fibres.",
)


def _formula(v, ctx):
    inside, outside = v["inner_diameter"] / 1000.0, v["outer_diameter"] / 1000.0
    if outside <= inside:
        raise value_error(CALC_ID, "the outside diameter must be larger than the inside diameter.", "Check both.")
    flow = v["liquid_flow"] / 3600.0
    velocity = 4.0 * flow / (v["fibers"] * math.pi * inside**2)
    reynolds = velocity * inside / v["kinematic_viscosity"]
    if reynolds > 2100.0:
        raise scope_error(
            CALC_ID, f"the Reynolds number in the fibres is {reynolds:.0f}, above 2100.", "Take more fibres."
        )
    graetz = velocity * inside**2 / (v["liquid_diffusivity"] * v["length"])
    liquid = 1.62 * graetz ** (1.0 / 3.0) * v["liquid_diffusivity"] / inside
    wall = 2.0 * v["gas_diffusivity"] * v["porosity"] / (v["tortuosity"] * (outside - inside))
    mean = (outside - inside) / math.log(outside / inside)
    resistance = 1.0 / liquid + inside / (v["partition"] * mean * wall)
    if v["gas_coefficient"] is not None:
        resistance += inside / (v["partition"] * outside * v["gas_coefficient"])
    area = v["fibers"] * math.pi * inside * v["length"]
    units = area / (resistance * flow)
    if graetz < 20.0:
        ctx.warn("long_fiber", "The Graetz number is below 20: the module removes more than calculated.")
    return {
        "liquid_coefficient": liquid,
        "wall_coefficient": wall,
        "overall_coefficient": 1.0 / resistance,
        "inner_area": area,
        "transfer_units": units,
        "removal": -100.0 * math.expm1(-units),
        "liquid_share": 100.0 / (resistance * liquid),
        "reynolds": reynolds,
        "graetz": graetz,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hollow fibre membrane contactor: mass transfer and gas removed from a liquid",
        version="1.0.0",
        summary=(
            "Module with hollow fibres whose pores hold gas: the resistances of the liquid in the fibres, of the "
            "wall and of the gas outside, and the share of a dissolved gas that a sweep gas or vacuum removes."
        ),
        keywords=(
            "membrane contactor",
            "hollow fiber module",
            "degassing membrane",
            "membrane stripping",
            "Leveque equation",
            "中空纤维 膜接触器",
            "膜脱气",
            "膜吸收",
            "疏水膜 传质",
            "中空纤维 传质系数",
        ),
        inputs=(
            positive("liquid_flow", "Liquid flow through the module, inside the fibres.", "m**3/h", "Q_l"),
            positive("fibers", "Number of fibres.", "1", "n", whole=True, hard_max=1e8),
            positive("inner_diameter", "Inside diameter of a fibre.", "mm", "d_i"),
            positive("outer_diameter", "Outside diameter of a fibre.", "mm", "d_o"),
            positive("length", "Length of the fibres that takes part.", "m", "l"),
            positive("liquid_diffusivity", "Diffusion coefficient of the gas in the liquid.", "m**2/s", "D_l"),
            positive("gas_diffusivity", "Diffusion coefficient of the gas in the pores.", "m**2/s", "D_g"),
            inner_fraction("porosity", "Porosity of the wall.", "ε"),
            Param("tortuosity", "Tortuosity of the pores.", unit="1", symbol="τ", hard_min=1.0, hard_max=20.0),
            positive(
                "partition",
                "Concentration in the gas over that in the liquid at equilibrium (Henry constant without dimension).",
                "1",
                "H_c",
            ),
            positive(
                "gas_coefficient",
                "Mass transfer coefficient of the gas outside the fibres; without it this resistance is left out.",
                "m/s",
                "k_g",
                required=False,
            ),
            positive("kinematic_viscosity", "Kinematic viscosity of the liquid.", "m**2/s", "ν"),
        ),
        outputs=(
            Output("liquid_coefficient", "Mass transfer coefficient of the liquid in the fibres.", "m/s", "k_l"),
            Output("wall_coefficient", "Mass transfer coefficient of the pores, for the gas.", "m/s", "k_m"),
            Output("overall_coefficient", "Overall coefficient for the liquid and the inner surface.", "m/s", "K_l"),
            Output("inner_area", "Inner surface of all fibres.", "m**2", "A_i"),
            Output("transfer_units", "Transfer units of the module.", "1", "N_l"),
            Output("removal", "Dissolved gas removed when the gas outside stays free of it.", "%", "η_R"),
            Output("liquid_share", "Share of the liquid in the whole resistance.", "%", "r_L"),
            Output("reynolds", "Reynolds number in the fibres.", "1", "Re"),
            Output("graetz", "Peclet number times diameter over length.", "1", "Gz"),
        ),
        formulas=(
            "u = 4·Q_l/(n·π·d_i²), Re = u·d_i/ν, Gz = u·d_i²/(D_l·l)",
            "k_l = 1.62·Gz^(1/3)·D_l/d_i",
            "k_m = 2·D_g·ε/[τ·(d_o − d_i)]",
            "1/K_l = 1/k_l + d_i/(H_c·d_m·k_m) + d_i/(H_c·d_o·k_g), d_m = (d_o − d_i)/ln(d_o/d_i)",
            "A_i = n·π·d_i·l, N_l = K_l·A_i/Q_l",
            "η_R = 100·(1 − e^(−N_l)), r_L = 100·K_l/k_l",
        ),
        assumptions=(
            "The pores hold gas only, and all fibres take the same flow.",
            "The gas outside carries the removed gas away: its content there is near zero.",
        ),
        limitations=(
            (
                "For laminar flow in the fibres up to a Reynolds number of 2100. Below Gz = 20 the equation for the "
                "liquid gives too little and errs to the safe side."
            ),
            (
                "Liquid in the pores, which comes with fouling or surfactants, raises the resistance of the wall many "
                "times."
            ),
        ),
        sources=(
            NPTEL,
            THEORY,
        ),
        related=(
            "mechanical/X-5104",
            "mechanical/X-5102",
            "mechanical/X-6301",
            "mechanical/X-6303",
        ),
        formula=_formula,
    )
)
