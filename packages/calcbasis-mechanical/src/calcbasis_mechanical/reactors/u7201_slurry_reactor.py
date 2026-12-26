"""mechanical/U-7201 — resistances in a slurry reactor."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, own, positive

CALC_ID = "mechanical/U-7201"


def _formula(v, ctx):
    d = v["particle_diameter"] / 1e6
    surface = 6.0 * v["catalyst_loading"] / (v["particle_density"] * d)
    transfer = v["liquid_solid_coefficient"]
    if transfer is None:
        if v["liquid_diffusivity"] is None:
            raise missing(
                CALC_ID,
                "the transfer to the particles is missing.",
                "Give liquid_solid_coefficient or liquid_diffusivity.",
            )
        transfer = 2.0 * v["liquid_diffusivity"] / 1e4 / d
    parts = (
        1.0 / v["gas_liquid_transfer"],
        1.0 / (transfer * surface),
        1.0 / (v["effectiveness"] * v["rate_constant"] * v["catalyst_loading"]),
    )
    total = sum(parts)
    rate = v["solubility"] / total
    out = {
        "rate": rate,
        "share_gas_liquid": parts[0] / total,
        "share_liquid_solid": parts[1] / total,
        "share_reaction": parts[2] / total,
        "liquid_share": (parts[1] + parts[2]) / total,
        "outer_surface": surface,
        "transfer_used": transfer,
        "double_catalyst": total / (parts[0] + (parts[1] + parts[2]) / 2.0),
    }
    if v["volume"] is not None:
        out["gas_flow"] = 3.6 * rate * v["volume"]
    if v["catalyst_loading"] > 0.3 * v["particle_density"]:
        ctx.warn("thick_slurry", "So much catalyst makes a slurry that hardly flows.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Slurry reactor: gas-liquid, liquid-solid and reaction resistance in series",
        version="1.0.0",
        summary=(
            "Rate of a reaction of a dissolved gas on suspended catalyst from the three resistances in series, "
            "the share of each, and what twice the catalyst would bring."
        ),
        keywords=(
            "slurry reactor",
            "three phase reactor rate",
            "gas-liquid mass transfer resistance",
            "suspended catalyst",
            "hydrogenation rate limit",
            "catalyst loading",
            "浆态反应器",
            "三相反应器",
            "阻力串联",
            "悬浮催化剂",
            "催化剂用量",
            "气液传质控制",
        ),
        inputs=(
            positive(
                "solubility", "Concentration of the gas in the liquid at equilibrium with the gas.", "mol/m**3", "C_e"
            ),
            positive(
                "gas_liquid_transfer",
                "Gas-liquid transfer coefficient times surface per volume of slurry (see S-5008).",
                "1/s",
                "k_La",
            ),
            positive("particle_diameter", "Diameter of the catalyst particles.", "um", "d_p"),
            positive("particle_density", "Density of the wet particles.", "kg/m**3", "ρ_p"),
            positive("catalyst_loading", "Mass of catalyst per volume of slurry.", "kg/m**3", "m_s"),
            positive(
                "liquid_solid_coefficient",
                "Transfer coefficient from the liquid to the particles.",
                "m/s",
                "k_c",
                required=False,
                default_reason="from the diffusivity with a Sherwood number of 2, the least value",
            ),
            positive("liquid_diffusivity", "Diffusivity of the gas in the liquid.", "cm**2/s", "D_L", required=False),
            positive("rate_constant", "First order rate constant per mass of catalyst.", "m**3/(kg*s)", "k_m"),
            Param(
                "effectiveness",
                "Internal effectiveness factor (see U-6003).",
                unit="1",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=1.0,
                default_reason="fine powder",
            ),
            positive("volume", "Volume of the slurry.", "m**3", "V", required=False),
        ),
        outputs=(
            Output("rate", "Gas consumed per volume of slurry.", "mol/(m**3*s)", "r_V"),
            Output("gas_flow", "Gas consumed in the reactor.", "kmol/h", "F_g"),
            Output("share_gas_liquid", "Share of the gas-liquid transfer in the resistance.", "1", "f_1"),
            Output("share_liquid_solid", "Share of the liquid-solid transfer.", "1", "f_2"),
            Output("share_reaction", "Share of diffusion and reaction in the particle.", "1", "f_3"),
            Output("liquid_share", "Concentration in the liquid over that at equilibrium.", "1", "y_L"),
            Output("outer_surface", "Surface of the particles per volume of slurry.", "m**2/m**3", "a_s"),
            Output("transfer_used", "Transfer coefficient from the liquid to the particles.", "m/s", "k_u"),
            Output("double_catalyst", "Rate with twice the catalyst over the rate now.", "1", "f_c"),
        ),
        formulas=(
            "a_s = 6·m_s/(ρ_p·d_p), k_u = k_c, or 2·D_L/d_p",
            "R_1 = 1/k_La, R_2 = 1/(k_u·a_s), R_3 = 1/(η·k_m·m_s)",
            "r_V = C_e/(R_1 + R_2 + R_3), f_i = R_i/ΣR",
            "y_L = 1 − f_1, f_c = 1/[f_1 + (f_2 + f_3)/2]",
        ),
        assumptions=(
            (
                "First order in the dissolved gas; the other reactant is in excess. Pure gas, or a gas whose "
                "composition hardly changes."
            ),
            "Every volume of slurry has the same content of gas and catalyst.",
        ),
        limitations=(
            (
                "With a Sherwood number of 2 the particles hang still in the liquid; stirring makes the transfer "
                "several times faster, so this is on the safe side."
            ),
            "Very fast reactions in the film at the bubbles need an enhancement factor.",
        ),
        sources=(
            own(
                "Three resistances in series",
                "The flow of the gas through both films and into the reaction is the same; the concentrations between them cancel.",
            ),
        ),
        related=(
            "mechanical/S-5008",
            "mechanical/U-7202",
            "mechanical/U-6003",
            "mechanical/U-6011",
        ),
        formula=_formula,
    )
)
