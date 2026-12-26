"""mechanical/X-4101 — wetted area and transfer coefficients after Onda."""

from __future__ import annotations

from calcbasis import Calculation, Output, Source, register

from ._billet import flows, velocity
from ._common import positive
from ._onda import AIR_STRIPPING, REVIEW, material, overall, transfer

CALC_ID = "mechanical/X-4101"


PERRY = Source(
    title="Perry's Chemical Engineers' Handbook, 8th edition, table 5-24-C",
    publisher="McGraw-Hill",
    license_status="method_cited",
    url="https://www.gruppotpp.it/wp-content/uploads/2015/10/Mass-Transfer-Correlations-da-Perrys-8th-ed.pdf",
    note="Critical surface tensions, and the same equations.",
)


def _formula(v, ctx):
    up = velocity(v["gas_flow"], v["gas_density"], v["column_diameter"])
    down = velocity(v["liquid_flow"], v["liquid_density"], v["column_diameter"])
    parts = transfer(CALC_ID, v, up, down)
    if v["packing_size"] * 8.0 > v["column_diameter"]:
        ctx.warn("coarse_packing", "The packing is coarse for this column: much of the liquid runs down the wall.")
    if v["henry_constant"] is not None:
        whole, share = overall(parts, v["henry_constant"])
        parts["overall_coefficient"] = whole * parts["wetted_area"]
        parts["liquid_share"] = share
        parts["transfer_unit"] = down / parts["overall_coefficient"]
    return parts


register(
    Calculation(
        id=CALC_ID,
        name="Wetted area and mass transfer coefficients of random packing (Onda)",
        version="1.0.0",
        summary=(
            "Wetted surface of a random packing and the mass transfer coefficients of liquid and gas after Onda, "
            "with the overall coefficient and the height of a transfer unit when a Henry constant is given."
        ),
        keywords=(
            "Onda correlation",
            "wetted area random packing",
            "kL kG packed column",
            "mass transfer coefficient packing",
            "KLa air stripper",
            "critical surface tension packing",
            "恩田关联式",
            "有效润湿面积",
            "填料传质系数",
            "液膜传质系数",
            "气膜传质系数",
        ),
        inputs=(
            *flows(),
            positive("surface_tension", "Surface tension of the liquid.", "mN/m", "σ"),
            positive("gas_diffusivity", "Diffusion coefficient in the gas.", "m**2/s", "D_V"),
            positive("liquid_diffusivity", "Diffusion coefficient in the liquid.", "m**2/s", "D_L"),
            positive("column_diameter", "Inside diameter of the column.", "mm", "D"),
            positive(
                "packing_area", "Surface of the dry packing per volume, from the maker.", "1/m", "a", hard_max=2000.0
            ),
            *material(),
            positive(
                "henry_constant",
                "Henry constant as concentration in the gas over concentration in the liquid.",
                "1",
                "H",
                required=False,
            ),
        ),
        outputs=(
            Output("reynolds", "Reynolds number of the liquid.", "1", "Re_L"),
            Output("wetted_share", "Wetted over dry surface.", "1", "r_w"),
            Output("wetted_area", "Wetted surface per volume.", "1/m", "a_w"),
            Output("liquid_coefficient", "Transfer coefficient of the liquid.", "m/s", "k_L"),
            Output("gas_coefficient", "Transfer coefficient of the gas, on concentrations.", "m/s", "k_G"),
            Output("overall_coefficient", "Overall coefficient on the liquid, times the wetted surface.", "1/s", "K_a"),
            Output("liquid_share", "Share of the resistance in the liquid.", "1", "s_L"),
            Output("transfer_unit", "Height of an overall transfer unit of the liquid.", "m", "H_OL"),
        ),
        formulas=(
            "Re_L = u_L·ρ_L/(a·μ_L), Fr_L = u_L²·a/g, We_L = u_L²·ρ_L/(σ·a)",
            "r_w = 1 − exp[−1.45·(σ_c/σ)^0.75·Re_L^0.1·Fr_L^(−0.05)·We_L^0.2], a_w = r_w·a",
            "k_L = 0.0051·[u_L·ρ_L/(a_w·μ_L)]^(2/3)·Sc_L^(−1/2)·(a·d_n)^0.4·(μ_L·g/ρ_L)^(1/3)",
            "k_G = c·[u_V·ρ_V/(a·μ_V)]^0.7·Sc_V^(1/3)·(a·d_n)^(−2)·a·D_V, c = 5.23 above 15 mm, else 2.0",
            "K_a = a_w/[1/k_L + 1/(H·k_G)], H_OL = u_L/K_a",
        ),
        assumptions=(
            "Sc_L = μ_L/(ρ_L·D_L), Sc_V = μ_V/(ρ_V·D_V); u_L and u_V are velocities over the empty column.",
            (
                "σ_c in mN/m: ceramic 61, steel 75, polyethylene 33, PVC 40, carbon 56 (Perry, 8th edition, table "
                "5-24-C)."
            ),
        ),
        limitations=(
            "The sources give a scatter of 20 % for the wetted area and the liquid and 30 % for the gas.",
            "For random packing below loading. For structured packing take mechanical/X-4102.",
            "For gas coefficients on partial pressure divide k_G by R·T.",
        ),
        sources=(
            REVIEW,
            AIR_STRIPPING,
            PERRY,
        ),
        related=(
            "mechanical/X-4102",
            "mechanical/X-6301",
            "mechanical/S-4107",
            "mechanical/X-1105",
            "mechanical/X-1107",
        ),
        formula=_formula,
    )
)
