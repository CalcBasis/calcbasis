"""mechanical/X-4102 — height of a transfer unit of a packing (Billet and Schultes)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._billet import HANDBOOK, G, flows, holdup, packing, velocity
from ._common import positive, scope_error

CALC_ID = "mechanical/X-4102"


def _formula(v, ctx):
    a, void = v["packing_area"], v["void_share"]
    rho, mu = v["liquid_density"], v["liquid_viscosity"] / 1000.0
    up = velocity(v["gas_flow"], v["gas_density"], v["column_diameter"])
    down = velocity(v["liquid_flow"], rho, v["column_diameter"])
    held = holdup(down, rho, mu, a, v["holdup_constant"])[0]
    if held >= 0.8 * void:
        raise scope_error(CALC_ID, "the liquid load is far beyond this method.", "Take a wider column.")
    width = 4.0 * void / a
    reynolds = down * width * rho / mu
    weber = down**2 * rho * width / (v["surface_tension"] / 1000.0)
    froude = down**2 / (G * width)
    share = 1.5 / math.sqrt(a * width) * reynolds**-0.2 * weber**0.75 * froude**-0.45
    gas_mu, gas_d = v["gas_viscosity"] / 1000.0, v["gas_diffusivity"]
    reynolds_gas = up * v["gas_density"] / (a * gas_mu)
    schmidt = gas_mu / (v["gas_density"] * gas_d)
    in_gas = (
        math.sqrt((void - held) * 4.0 * void / a**4)
        * reynolds_gas**-0.75
        * schmidt ** (-1.0 / 3.0)
        * up
        / (gas_d * share * v["gas_constant"])
    )
    in_liquid = (
        (1.0 / 12.0) ** (1.0 / 6.0)
        * math.sqrt(4.0 * held * void / (v["liquid_diffusivity"] * a * down))
        * down
        / (a * share * v["liquid_constant"])
    )
    overall = in_gas + v["stripping_factor"] * in_liquid
    if share > 1.5:
        ctx.warn("large_area", "The contact area is more than 1.5 times the surface of the packing: check the inputs.")
    out = {
        "holdup": held,
        "area_ratio": share,
        "contact_area": share * a,
        "gas_unit": in_gas,
        "liquid_unit": in_liquid,
        "overall_unit": overall,
        "liquid_share": v["stripping_factor"] * in_liquid / overall,
        "gas_coefficient": up / in_gas,
        "liquid_coefficient": down / in_liquid,
    }
    if v["transfer_units"] is not None:
        out["bed_height"] = overall * v["transfer_units"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Height of a transfer unit and transfer area of a packing (Billet and Schultes)",
        version="1.0.0",
        summary=(
            "Contact area between gas and liquid in a packing, height of a transfer unit in the gas, in the "
            "liquid and overall, the coefficients per volume, and the height of the bed for a number of transfer "
            "units."
        ),
        keywords=(
            "height of a transfer unit packing",
            "Billet Schultes mass transfer",
            "HOG packing",
            "effective interfacial area packing",
            "HTU gas liquid",
            "传质单元高度",
            "有效传质面积",
            "填料传质系数",
            "比利特传质",
            "填料层高度",
        ),
        inputs=(
            *flows(),
            positive("surface_tension", "Surface tension of the liquid.", "mN/m", "σ"),
            positive("gas_diffusivity", "Diffusion coefficient in the gas.", "m**2/s", "D_V"),
            positive("liquid_diffusivity", "Diffusion coefficient in the liquid.", "m**2/s", "D_L"),
            positive(
                "stripping_factor", "Slope of the equilibrium times gas over liquid in moles, λ = m·V/L.", "1", "λ"
            ),
            positive("column_diameter", "Inside diameter of the column.", "mm", "D"),
            *packing(),
            positive("gas_constant", "Constant of the packing for the transfer in the gas.", "1", "C_V", hard_max=10.0),
            positive(
                "liquid_constant", "Constant of the packing for the transfer in the liquid.", "1", "C_L", hard_max=10.0
            ),
            positive(
                "transfer_units", "Overall transfer units of the gas that are needed.", "1", "N_OG", required=False
            ),
        ),
        outputs=(
            Output("holdup", "Liquid over the volume of the bed.", "1", "h_L"),
            Output("area_ratio", "Contact area over the surface of the packing.", "1", "r_a"),
            Output("contact_area", "Contact area per volume.", "1/m", "a_P"),
            Output("gas_unit", "Height of a transfer unit in the gas.", "m", "H_G"),
            Output("liquid_unit", "The same in the liquid.", "m", "H_L"),
            Output("overall_unit", "The same overall, for the gas.", "m", "H_OG"),
            Output("liquid_share", "Share of the resistance in the liquid.", "1", "s_L"),
            Output("gas_coefficient", "Transfer coefficient in the gas times contact area.", "1/s", "k_Ga"),
            Output("liquid_coefficient", "Transfer coefficient in the liquid times contact area.", "1/s", "k_La"),
            Output("bed_height", "Height of the packing.", "m", "Z"),
        ),
        formulas=(
            "d_h = 4·ε/a",
            "r_a = 1.5·(a·d_h)^(−0.5)·Re_h^(−0.2)·We_h^0.75·Fr_h^(−0.45)",
            "Re_h = u_L·d_h·ρ_L/μ_L, We_h = u_L²·ρ_L·d_h/σ, Fr_h = u_L²/(g·d_h)",
            "H_G = (1/C_V)·(ε − h_L)^0.5·(4·ε/a⁴)^0.5·Re_V^(−3/4)·Sc_V^(−1/3)·u_V·a/(D_V·a_P)",
            "Re_V = u_V·ρ_V/(a·μ_V), Sc_V = μ_V/(ρ_V·D_V)",
            "H_L = (1/C_L)·(1/12)^(1/6)·[4·h_L·ε/(D_L·a·u_L)]^0.5·(u_L/a)·(a/a_P)",
            "H_OG = H_G + λ·H_L, Z = H_OG·N_OG",
            "k_Ga = u_V/H_G, k_La = u_L/H_L",
        ),
        assumptions=(
            "Below the loading point.",
            "h_L as in mechanical/X-4001.",
            "Dilute gas and liquid and a straight equilibrium.",
        ),
        limitations=(
            "The constants belong to the shape, size and material of the packing. They are not included here.",
            "Poor distribution of the liquid raises the height. Add a reserve, and see mechanical/S-4109.",
            "The area can come out larger than the surface of the packing, because drops and splashes count too.",
        ),
        sources=(HANDBOOK,),
        related=(
            "mechanical/S-4107",
            "mechanical/X-5110",
            "mechanical/X-5003",
            "mechanical/X-1105",
            "mechanical/X-1107",
            "mechanical/X-4001",
        ),
        formula=_formula,
    )
)
