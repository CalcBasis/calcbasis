"""mechanical/X-1101 — density and viscosity of a liquid mixture."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, own, positive, value_error

CALC_ID = "mechanical/X-1101"


MIXING = own(
    "Mixing rules for liquids",
    "Volumes add up; the rules for the viscosity are weighted means of the logarithm (Arrhenius) and of the cubic root "
    "(Kendall and Monroe).",
)


def _formula(v, ctx):
    rows = v["components"]
    whole = sum(row["fraction"] for row in rows)
    if abs(whole - 1.0) > 0.005:
        raise value_error(CALC_ID, f"the shares add up to {whole:.4g}, not to 1.", "Check the table.")
    masses = [row["molar_mass"] for row in rows]
    parts = [row["fraction"] / whole for row in rows]
    if v["basis"] == "mole":
        moles, mean = parts, sum(x * m for x, m in zip(parts, masses, strict=True))
        shares = [x * m / mean for x, m in zip(parts, masses, strict=True)]
    else:
        shares, mean = parts, 1.0 / sum(w / m for w, m in zip(parts, masses, strict=True))
        moles = [w / m * mean for w, m in zip(parts, masses, strict=True)]
    density = 1.0 / sum(w / row["density"] for w, row in zip(shares, rows, strict=True))
    logs = [math.log(row["viscosity"]) for row in rows]
    first = math.exp(sum(x * log for x, log in zip(moles, logs, strict=True)))
    out = {
        "density": density,
        "molar_mass": mean,
        "molar_volume": mean / density * 1000.0,
        "viscosity": first,
        "viscosity_mass": math.exp(sum(w * log for w, log in zip(shares, logs, strict=True))),
        "viscosity_cubic": sum(x * math.exp(log / 3.0) for x, log in zip(moles, logs, strict=True)) ** 3,
        "kinematic_viscosity": first / density * 1000.0,
    }
    out.update({f"mole_fraction_{i}": x for i, x in enumerate(moles, 1)})
    out.update({f"mass_fraction_{i}": w for i, w in enumerate(shares, 1)})
    values = (out["viscosity"], out["viscosity_mass"], out["viscosity_cubic"])
    if max(values) > 1.3 * min(values):
        ctx.warn("rules_differ", "The mixing rules differ by more than 30 %: a measured value is worth the effort.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Density and viscosity of a liquid mixture from its components",
        version="1.0.0",
        summary=(
            "Density, molar mass and viscosity of a mixture of up to eight liquids: volumes added, and three "
            "common mixing rules for the viscosity side by side to show how far they agree."
        ),
        keywords=(
            "viscosity of a liquid mixture",
            "viscosity blending rule",
            "logarithmic mixing rule",
            "Arrhenius viscosity mixing",
            "cubic root mixing rule",
            "density of a solvent mixture",
            "ideal mixing of liquids",
            "混合液体粘度",
            "混合溶剂粘度",
            "对数混合规则",
            "混合液体密度",
            "混合物平均分子量",
            "粘度加和",
        ),
        inputs=(
            Param(
                "basis",
                "Whether the shares are shares of the moles or of the mass.",
                kind="choice",
                choices=("mole", "mass"),
            ),
            Param(
                "components",
                "The liquids of the mixture.",
                kind="table",
                min_rows=2,
                max_rows=8,
                fields=(
                    fraction("fraction", "Share in the mixture.", "z_i"),
                    positive("molar_mass", "Molar mass.", "g/mol", "M_i"),
                    positive("density", "Density at the temperature of the mixture.", "kg/m**3", "ρ_i"),
                    positive("viscosity", "Dynamic viscosity at the temperature of the mixture.", "mPa*s", "μ_i"),
                ),
            ),
        ),
        outputs=(
            Output("density", "Density of the mixture.", "kg/m**3", "ρ_m"),
            Output("molar_mass", "Mean molar mass.", "g/mol", "M_m"),
            Output("molar_volume", "Molar volume.", "cm**3/mol", "V_m"),
            Output("viscosity", "Viscosity, logarithms weighted with the mole fractions.", "mPa*s", "μ_x"),
            Output("viscosity_mass", "Viscosity, logarithms weighted with the shares of the mass.", "mPa*s", "μ_w"),
            Output("viscosity_cubic", "Viscosity, cubic roots weighted with the mole fractions.", "mPa*s", "μ_3"),
            Output("kinematic_viscosity", "Kinematic viscosity from the first value.", "mm**2/s", "ν_m"),
            *(Output(f"mole_fraction_{i}", f"Mole fraction of liquid {i}.", "1", f"x_{i}") for i in range(1, 9)),
            *(Output(f"mass_fraction_{i}", f"Share of liquid {i} in the mass.", "1", f"w_{i}") for i in range(1, 9)),
        ),
        formulas=(
            "x_i = (w_i/M_i)/Σ(w_j/M_j), M_m = Σ x_i·M_i",
            "ρ_m = 1/Σ(w_i/ρ_i), V_m = M_m/ρ_m",
            "ln μ_x = Σ x_i·ln μ_i",
            "ln μ_w = Σ w_i·ln μ_i",
            "μ_3 = (Σ x_i·μ_i^(1/3))^3",
            "ν_m = μ_x/ρ_m",
        ),
        assumptions=(
            "No change of volume on mixing.",
            "All values of the pure liquids belong to the temperature of the mixture.",
            "The liquids are Newtonian and form one phase.",
        ),
        limitations=(
            (
                "Mixtures of water with alcohols, acids or amines can be several times more viscous than any rule "
                "tells: measure them."
            ),
            "Polymer solutions, emulsions and suspensions are not covered.",
        ),
        sources=(MIXING,),
        related=(
            "mechanical/X-1008",
            "mechanical/X-1107",
            "mechanical/S-4010",
        ),
        formula=_formula,
    )
)
