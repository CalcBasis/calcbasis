"""mechanical/X-4106 — height of the transfer units of random packing (EPA)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import positive, value_error

CALC_ID = "mechanical/X-4106"


EPA_ABSORBER = Source(
    title="EPA Air Pollution Control Cost Manual, section 5.2, chapter 1: Wet Scrubbers for Acid Gas",
    publisher="U.S. Environmental Protection Agency (EPA)",
    year=1995,
    license_status="method_cited",
    url="https://www.epa.gov/sites/default/files/2020-07/documents/cs5-2ch1.pdf",
    note="Equations 1.28 to 1.30, constants of Tables 1.10 and 1.11, worked example in section 1.6.",
)
# α, β, Γ, φ, b, then the ranges of the gas and of the liquid load in lb/(h·ft²)
PACKINGS = {
    "raschig_50": (3.82, 0.41, 0.45, 0.0125, 0.22, (200.0, 800.0), (500.0, 4500.0)),
    "berl_25": (1.97, 0.36, 0.40, 0.00588, 0.28, (200.0, 800.0), (400.0, 4500.0)),
    "berl_38": (5.05, 0.32, 0.45, 0.00625, 0.28, (200.0, 1000.0), (400.0, 4500.0)),
    "tri_packs_50": (1.4, 0.33, 0.40, 0.0031, 0.33, (100.0, 900.0), (500.0, 10000.0)),
    "tri_packs_90": (1.7, 0.33, 0.45, 0.0040, 0.33, (100.0, 2000.0), (500.0, 10000.0)),
}
OWN = ("gas_constant", "gas_exponent", "wetting_exponent", "liquid_constant", "liquid_exponent")
LOAD = 3600.0 * 0.3048**2 / 0.45359237  # kg/(m²·s) to lb/(h·ft²)
THICK = 3.6 * 0.3048 / 0.45359237  # mPa·s to lb/(h·ft)


def _formula(v, ctx):
    gas, liquid = v["gas_load"] * LOAD, v["liquid_load"] * LOAD
    if v["packing"] == "own":
        if any(v[name] is None for name in OWN):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: own constants need {', '.join(OWN)}.",
                hint="Give all five, or choose a packing.",
            )
        a, b, c, d, e = (v[name] for name in OWN)
    else:
        if any(v[name] is not None for name in OWN):
            raise value_error(
                CALC_ID, "own constants belong to packing = own.", "Leave them out or set packing to own."
            )
        a, b, c, d, e, gases, liquids = PACKINGS[v["packing"]]
        if not gases[0] <= gas <= gases[1] or not liquids[0] <= liquid <= liquids[1]:
            ctx.warn(
                "outside_range",
                f"The constants hold for {gases[0] / LOAD:.2f} to {gases[1] / LOAD:.2f} kg/(m²·s) of gas and "
                f"{liquids[0] / LOAD:.2f} to {liquids[1] / LOAD:.2f} kg/(m²·s) of liquid.",
            )
    gas_schmidt = 10.0 * v["gas_viscosity"] / (v["gas_density"] * v["gas_diffusivity"])
    liquid_schmidt = 10.0 * v["liquid_viscosity"] / (v["liquid_density"] * v["liquid_diffusivity"])
    film = 0.3048 * a * gas**b / liquid**c * math.sqrt(gas_schmidt)
    other = 0.3048 * d * (liquid / (v["liquid_viscosity"] * THICK)) ** e * math.sqrt(liquid_schmidt)
    extra = other / v["absorption_factor"] if v["absorption_factor"] is not None else 0.0
    out = {
        "overall_height": film + extra,
        "gas_height": film,
        "liquid_height": other,
        "gas_schmidt": gas_schmidt,
        "liquid_schmidt": liquid_schmidt,
        "liquid_share": 100.0 * extra / (film + extra),
    }
    if v["transfer_units"] is not None:
        out["packing_height"] = v["transfer_units"] * out["overall_height"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Height of a transfer unit in random packing from packing constants (EPA cost manual)",
        version="1.0.0",
        summary=(
            "Heights of the gas film, liquid film and overall transfer unit of a packed absorber from the loads, "
            "the properties of gas and liquid and constants of the packing."
        ),
        keywords=(
            "height of a transfer unit",
            "HTU packing constants",
            "film transfer unit height",
            "EPA packed tower absorber",
            "HOG random packing",
            "传质单元高度",
            "填料常数",
            "气膜传质单元高度",
            "液膜传质单元高度",
            "填料吸收塔 HTU",
        ),
        inputs=(
            positive("gas_load", "Mass flow of the gas for each square metre of the column.", "kg/(m**2*s)", "G"),
            positive("liquid_load", "The same of the liquid.", "kg/(m**2*s)", "L"),
            positive("gas_viscosity", "Dynamic viscosity of the gas.", "mPa*s", "μ_g"),
            positive("gas_density", "Density of the gas.", "kg/m**3", "ρ_g"),
            positive("gas_diffusivity", "Diffusivity of the substance in the gas.", "cm**2/s", "D_g"),
            positive("liquid_viscosity", "Dynamic viscosity of the liquid.", "mPa*s", "μ_l"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_l"),
            positive("liquid_diffusivity", "Diffusivity of the substance in the liquid.", "cm**2/s", "D_l"),
            Param(
                "absorption_factor",
                "Absorption factor L/(m·G) in moles. Leave it out when the liquid holds back nothing, as with a fast reaction.",
                unit="1",
                symbol="A_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "packing",
                "Packing with constants in the source, or own for your own constants.",
                kind="choice",
                choices=(*PACKINGS, "own"),
                default="raschig_50",
                default_reason="packing of the worked example",
            ),
            positive(
                "gas_constant",
                "Own constant α of the gas film, for heights in feet and loads in lb/(h·ft²).",
                "1",
                "α",
                required=False,
            ),
            Param(
                "gas_exponent",
                "Own exponent of the gas load.",
                unit="1",
                symbol="β",
                required=False,
                hard_min=-2.0,
                hard_max=2.0,
            ),
            Param(
                "wetting_exponent",
                "Own exponent of the liquid load in the gas film.",
                unit="1",
                symbol="Γ",
                required=False,
                hard_min=-2.0,
                hard_max=2.0,
            ),
            positive("liquid_constant", "Own constant of the liquid film.", "1", "φ", required=False),
            Param(
                "liquid_exponent",
                "Own exponent of the liquid film.",
                unit="1",
                symbol="b",
                required=False,
                hard_min=-2.0,
                hard_max=2.0,
            ),
            positive(
                "transfer_units",
                "Overall transfer units of the gas, for the height of the packing.",
                "1",
                "N_t",
                required=False,
            ),
        ),
        outputs=(
            Output("overall_height", "Height of an overall transfer unit of the gas.", "m", "H_t"),
            Output("gas_height", "Height of a transfer unit of the gas film.", "m", "H_G"),
            Output("liquid_height", "Height of a transfer unit of the liquid film.", "m", "H_L"),
            Output("gas_schmidt", "Schmidt number of the gas.", "1", "Sc_g"),
            Output("liquid_schmidt", "Schmidt number of the liquid.", "1", "Sc_l"),
            Output("liquid_share", "Share of the liquid film in the overall height.", "%", "s_L"),
            Output("packing_height", "Height of the packing.", "m", "Z"),
        ),
        formulas=(
            "H_G = 0.3048·α·G^β/L^Γ·√Sc_g, G and L in lb/(h·ft²)",
            "H_L = 0.3048·φ·(L/μ_l)^b·√Sc_l, L in lb/(h·ft²), μ_l in lb/(h·ft)",
            "Sc_g = μ_g/(ρ_g·D_g), Sc_l = μ_l/(ρ_l·D_l)",
            "H_t = H_G + H_L/A_f",
            "s_L = 100·H_L/(A_f·H_t), Z = N_t·H_t",
        ),
        assumptions=(
            (
                "Physical absorption of a diluted substance; with a fast reaction in the liquid the second term falls "
                "away."
            ),
        ),
        limitations=(
            "The constants hold for their range of loads only.",
            (
                "The source lists more packings. Left out here are Raschig rings below 50 mm, whose sizes do not "
                "agree between its two tables, and packings with a changed equation of the maker."
            ),
            "The scatter of such constants is large: allow for it or measure.",
        ),
        sources=(EPA_ABSORBER,),
        related=(
            "mechanical/S-4107",
            "mechanical/X-4101",
            "mechanical/X-6101",
        ),
        formula=_formula,
    )
)
