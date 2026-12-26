"""mechanical/U-6009 — Mears criteria."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GAS_CONSTANT, ZERO, missing, positive, temperature
from ._particles import DIFFUSION_CHAPTER

CALC_ID = "mechanical/U-6009"


def _formula(v, ctx):
    load = v["observed_rate"] * v["bulk_density"] * v["radius"] / 1000.0
    mass = load * v["order"] / (v["transfer_coefficient"] * v["concentration"])
    out = {"mass_number": mass, "mass_ratio": mass / 0.15}
    if mass >= 0.15:
        ctx.warn("mass_transfer", "The mass transfer to the particles cannot be neglected.")
    names = ("reaction_enthalpy", "activation_energy", "heat_coefficient", "temperature")
    given = [n for n in names if v[n] is not None]
    if given and len(given) < 4:
        raise missing(
            CALC_ID, "the heat transfer needs four values.", "Give " + ", ".join(n for n in names if v[n] is None) + "."
        )
    if given:
        kelvin = v["temperature"] + ZERO
        heat = abs(v["reaction_enthalpy"]) * 1000.0 * load * v["activation_energy"] * 1000.0
        heat /= v["heat_coefficient"] * kelvin**2 * GAS_CONSTANT
        out.update(heat_number=heat, heat_ratio=heat / 0.15)
        if heat >= 0.15:
            ctx.warn("heat_transfer", "The surface of the particles differs in temperature from the fluid.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mears criteria for outer mass and heat transfer at catalyst particles",
        version="1.0.0",
        summary=(
            "Mears criteria from a measured rate, which tell whether the transfer of mass or heat between the "
            "fluid and the catalyst particles can be neglected."
        ),
        keywords=(
            "Mears criterion",
            "external mass transfer check",
            "external heat transfer catalyst",
            "film temperature difference",
            "interphase transport",
            "米尔斯判据",
            "外扩散判据",
            "外扩散是否消除",
            "颗粒表面温差",
            "外部传热",
        ),
        inputs=(
            positive("observed_rate", "Measured rate per mass of catalyst.", "mol/(kg*s)", "r_m"),
            positive("bulk_density", "Mass of catalyst per volume of bed.", "kg/m**3", "ρ_b"),
            positive("radius", "Radius of the particle.", "mm", "R"),
            Param(
                "order",
                "Order of the reaction.",
                unit="1",
                symbol="n",
                hard_min=0.0,
                hard_max=5.0,
                required=False,
                default=1.0,
                default_reason="first order",
            ),
            positive(
                "transfer_coefficient",
                "Mass transfer coefficient from the fluid to the particles (see U-6011).",
                "m/s",
                "k_c",
            ),
            positive("concentration", "Concentration in the fluid.", "mol/m**3", "C_b"),
            Param(
                "reaction_enthalpy",
                "Heat of reaction per mole of A: negative if heat is released.",
                unit="kJ/mol",
                symbol="Δ H",
                hard_min=-10000.0,
                hard_max=10000.0,
                required=False,
            ),
            positive("activation_energy", "Activation energy.", "kJ/mol", "E_a", required=False),
            positive(
                "heat_coefficient",
                "Heat transfer coefficient from the particles to the fluid (see H-3304).",
                "W/(m**2*K)",
                "h",
                required=False,
            ),
            temperature("temperature", "Temperature of the fluid.", "t", required=False),
        ),
        outputs=(
            Output("mass_number", "Mears number for the mass transfer.", "1", "N_m"),
            Output("heat_number", "Mears number for the heat transfer.", "1", "N_h"),
            Output("mass_ratio", "Mass transfer number over its limit of 0.15.", "1", "f_m"),
            Output("heat_ratio", "Heat transfer number over its limit of 0.15.", "1", "f_h"),
        ),
        formulas=(
            "N_m = r_m·ρ_b·R·n/(k_c·C_b) < 0.15",
            "N_h = |ΔH|·r_m·ρ_b·R·E_a/(h·T²·R_g) < 0.15",
            "f_m = N_m/0.15, f_h = N_h/0.15",
        ),
        assumptions=(
            ("Below the limits the concentration and the temperature at the surface are close to those of the fluid."),
        ),
        limitations=("The criteria say nothing about the inside of the particle; use U-6008 for it.",),
        sources=(DIFFUSION_CHAPTER,),
        related=(
            "mechanical/U-6008",
            "mechanical/U-6007",
            "mechanical/U-6011",
            "mechanical/H-3304",
        ),
        formula=_formula,
    )
)
