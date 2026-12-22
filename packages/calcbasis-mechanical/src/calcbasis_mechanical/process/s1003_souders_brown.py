"""mechanical/S-1003 — Souders-Brown gas velocity."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GAS_DENSITY, LIQUID_DENSITY, PETROWIKI, SEPARATOR_K, liquid_heavier, positive, share

CALC_ID = "mechanical/S-1003"

FOOT = 0.3048
PSI = 6894.757293168


def york_k(pressure_bar: float) -> float:
    """K value of a mesh pad (m/s) after York; absolute pressure in bar, 1 to 5500 psia."""
    p = pressure_bar * 1e5 / PSI
    if p < 15.0:
        k = 0.1821 + 0.0029 * p + 0.0460 * math.log(p)
    elif p <= 40.0:
        k = 0.35
    else:
        k = 0.430 - 0.023 * math.log(p)
    return k * FOOT


def _formula(v, ctx):
    liquid_heavier(CALC_ID, v["liquid_density"], v["gas_density"])
    if (v["k_factor"] is None) == (v["absolute_pressure"] is None):
        raise CalcError(
            "missing_input" if v["k_factor"] is None else "invalid_value",
            f"{CALC_ID}: give exactly one of k_factor and absolute_pressure.",
            hint="Give the K value of your separator, or the absolute pressure to get the K value of a mesh pad.",
        )
    if v["k_factor"] is not None:
        k = v["k_factor"]
    else:
        k = york_k(v["absolute_pressure"])
        if v["orientation"] == "horizontal":
            k *= 1.25
    root = math.sqrt((v["liquid_density"] - v["gas_density"]) / v["gas_density"])
    allowed = k * v["design_share"] * root
    return {
        "allowable_velocity": allowed,
        "k_value": k,
        "density_term": root,
        "mass_flux": allowed * v["gas_density"],
        "momentum": v["gas_density"] * allowed**2,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Allowable gas velocity by the Souders-Brown equation",
        version="1.0.0",
        summary=(
            "Highest gas velocity in a separator or drum before droplets are carried along, from the K value and "
            "the two densities. The K value is yours, or that of a wire mesh pad as a function of pressure after "
            "York."
        ),
        keywords=(
            "Souders-Brown",
            "K factor separator",
            "allowable gas velocity",
            "mesh pad K value",
            "demister velocity",
            "vapor velocity drum",
            "允许气速",
            "K 值",
            "除沫器气速",
            "分离器气速",
        ),
        inputs=(
            LIQUID_DENSITY,
            GAS_DENSITY,
            positive(
                "k_factor",
                "Souders-Brown K value of the separator. Guide values: mesh pad about 0.1 m/s, vane pack 0.15 to "
                "0.25 m/s. Give this or absolute_pressure.",
                "m/s",
                "K",
                required=False,
                soft_max=0.3,
                range_reason="mesh pads and vane packs work below about 0.25 m/s",
            ),
            Param(
                "absolute_pressure",
                "Absolute pressure in the vessel, to get the K value of a mesh pad. Give this or k_factor.",
                unit="bar",
                symbol="p",
                required=False,
                hard_min=0.0689476,
                hard_max=379.2,
                range_reason="the correlation covers 1 to 5500 psi absolute",
            ),
            Param(
                "orientation",
                "Vessel position; it changes only the K value found from the pressure.",
                kind="choice",
                choices=("vertical", "horizontal"),
                required=False,
                default="vertical",
                default_reason="the K value of the correlation is that of a vertical vessel",
            ),
            share(
                "design_share",
                "Share of the K value used in the design.",
                "x_d",
                required=False,
                default=1.0,
                default_reason="no extra margin",
            ),
        ),
        outputs=(
            Output("allowable_velocity", "Highest gas velocity over the free cross-section.", "m/s", "v_max"),
            Output("k_value", "K value used, before the design share.", "m/s", "K_u"),
            Output("mass_flux", "Gas mass flow per cross-section at that velocity.", "kg/(m**2*s)", "G_g"),
            Output("momentum", "Momentum ρ·v² of the gas at that velocity.", "Pa", "J"),
            Output("density_term", "Root of the density ratio.", "1", "r_ρ", intermediate=True),
        ),
        formulas=(
            "v_max = x_d·K_u·√[(ρ_l − ρ_g)/ρ_g]",
            "K_u = K, or from the absolute pressure P in psi:",
            "K_u = 0.3048·(0.1821 + 0.0029·P + 0.0460·ln P) for P < 15",
            "K_u = 0.3048·0.35 for 15 ≤ P ≤ 40",
            "K_u = 0.3048·(0.430 − 0.023·ln P) for P > 40",
            "K_u is 1.25 times larger in a horizontal vessel",
            "G_g = ρ_g·v_max, J = ρ_g·v_max²",
        ),
        assumptions=(("The gas spreads evenly over the cross-section."),),
        limitations=(
            (
                "The K value from the pressure is for a wire mesh pad. An empty drum needs a smaller one: find it "
                "from the droplet size with mechanical/S-1001 or mechanical/S-1005."
            ),
            ("Foaming, waxy or viscous liquids need a lower K value; follow the maker of the pad."),
        ),
        sources=(
            SEPARATOR_K,
            PETROWIKI,
        ),
        related=(
            "mechanical/S-2001",
            "mechanical/S-1005",
            "mechanical/S-1001",
        ),
        formula=_formula,
    )
)
