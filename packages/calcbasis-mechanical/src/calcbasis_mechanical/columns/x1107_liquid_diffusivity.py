"""mechanical/X-1107 — diffusion coefficient in a dilute liquid."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._common import ZERO, positive, temperature, value_error

CALC_ID = "mechanical/X-1107"


WILKE_CHANG = Source(
    title="Measurement and prediction of the liquid-phase diffusion coefficient, equations 2.55 and 2.56",
    publisher="NPTEL, Indian Institute of Technology Guwahati, Mass Transfer Operation I",
    license_status="method_cited",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103035/module2/lec5.pdf",
    note="Open lecture notes.",
)


def _formula(v, ctx):
    t, viscosity = v["temperature"] + ZERO, v["viscosity"] / 1000.0
    names = ("solvent_molar_mass", "association_factor", "molar_volume")
    measured = ("known_diffusivity", "known_temperature", "known_viscosity")
    given = [name for name in names if v[name] is not None]
    known = [name for name in measured if v[name] is not None]
    if bool(given) == bool(known):
        raise CalcError(
            "invalid_value" if given else "missing_input",
            f"{CALC_ID}: give solvent and solute, or one measured value.",
            hint=f"Either {', '.join(names)} or {', '.join(measured)}.",
        )
    if max(len(given), len(known)) < 3:
        need = names if given else measured
        raise CalcError("missing_input", f"{CALC_ID}: {', '.join(need)} belong together.", hint="Give all three.")
    if t <= 0.0:
        raise value_error(CALC_ID, "the temperature is absolute zero.", "Check the temperature.")
    if given:
        solvent, volume = v["association_factor"] * v["solvent_molar_mass"], v["molar_volume"] / 1000.0
        value = 1.173e-16 * math.sqrt(solvent) * t / (viscosity * volume**0.6)
    else:
        start = v["known_temperature"] + ZERO
        if start <= 0.0:
            raise value_error(CALC_ID, "the measured value lies at absolute zero.", "Check its temperature.")
        value = v["known_diffusivity"] * t / start * v["known_viscosity"] / v["viscosity"]
    out = {"diffusivity": value, "mobility_group": value * viscosity / t}
    if v["density"] is not None:
        out["schmidt"] = viscosity / (v["density"] * value)
    if v["viscosity"] > 20.0:
        ctx.warn("viscous", "In viscous solvents small molecules diffuse faster than the equation tells.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Diffusion coefficient in a liquid (Wilke-Chang)",
        version="1.0.0",
        summary=(
            "Diffusion coefficient of a dissolved substance in a dilute liquid from the viscosity of the solvent "
            "and the molar volume of the solute, or converted from a measured value, with the Schmidt number."
        ),
        keywords=(
            "Wilke-Chang equation",
            "liquid phase diffusion coefficient",
            "diffusivity of a dissolved gas in water",
            "association factor solvent",
            "Schmidt number of a liquid",
            "Stokes-Einstein temperature correction",
            "液相扩散系数",
            "威尔基-张公式",
            "溶质在水中的扩散系数",
            "缔合参数",
            "液体扩散系数换算",
            "液相施密特数",
        ),
        inputs=(
            temperature("temperature", "Temperature.", "t"),
            positive("viscosity", "Dynamic viscosity of the solvent at the temperature.", "mPa*s", "μ"),
            positive("solvent_molar_mass", "Molar mass of the solvent.", "g/mol", "M_s", required=False),
            positive(
                "association_factor",
                "Association factor of the solvent: 2.26 for water, 1.9 for methanol, 1.5 for ethanol, 1 for liquids that do not associate.",
                "1",
                "φ",
                required=False,
                hard_max=5.0,
            ),
            positive(
                "molar_volume",
                "Molar volume of the solute as a liquid at its normal boiling point.",
                "cm**3/mol",
                "V_A",
                required=False,
            ),
            positive(
                "known_diffusivity",
                "Measured diffusion coefficient; replaces the three inputs above.",
                "m**2/s",
                "D_1",
                required=False,
            ),
            temperature("known_temperature", "Temperature of the measured value.", "t_1", required=False),
            positive(
                "known_viscosity", "Viscosity of the solvent at that temperature.", "mPa*s", "μ_1", required=False
            ),
            positive("density", "Density of the liquid, for the Schmidt number.", "kg/m**3", "ρ", required=False),
        ),
        outputs=(
            Output("diffusivity", "Diffusion coefficient at infinite dilution.", "m**2/s", "D"),
            Output("schmidt", "Schmidt number.", "1", "Sc"),
            Output("mobility_group", "D·μ/T, which stays the same when the temperature changes.", "N/K", "D_μ"),
        ),
        formulas=(
            "D = 1.173·10^−16·(φ·M_s)^(1/2)·T/(μ·V_A^0.6), T in K, μ in Pa·s, V_A in m³/kmol, D in m²/s",
            "from a measured value: D = D_1·(T/T_1)·μ_1/μ",
            "Sc = μ/(ρ·D), D_μ = D·μ/T",
        ),
        assumptions=(
            "A dilute solution of a substance that does not split into ions.",
            "D·μ/T is constant for one pair of substances (Stokes and Einstein).",
        ),
        limitations=(
            "The error is 10 to 20 % in water and organic solvents, more in viscous liquids.",
            "Salts and acids need the mobilities of their ions instead.",
            "In concentrated solutions the coefficient changes with the composition.",
        ),
        sources=(WILKE_CHANG,),
        related=(
            "mechanical/X-1105",
            "mechanical/X-1101",
            "mechanical/X-5203",
            "mechanical/X-5102",
        ),
        formula=_formula,
    )
)
