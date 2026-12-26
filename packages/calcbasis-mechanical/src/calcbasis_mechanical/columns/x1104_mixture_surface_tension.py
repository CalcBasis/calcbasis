"""mechanical/X-1104 — surface tension of a liquid mixture."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import fraction, positive, value_error

CALC_ID = "mechanical/X-1104"


WSD = Source(
    title="An approximate theory of interfacial tensions of multicomponent systems: applications to binary liquid-vapor tensions",
    publisher="P. H. Winterfeld, L. E. Scriven, H. T. Davis, AIChE Journal 24, 1010-1014",
    year=1978,
    license_status="method_cited",
    url="https://doi.org/10.1002/aic.690240610",
    note=("Constants checked against the documentation and the source code of the open-source library chemicals."),
)


def _formula(v, ctx):
    rows = v["components"]
    whole = sum(row["fraction"] for row in rows)
    if abs(whole - 1.0) > 0.005:
        raise value_error(CALC_ID, f"the mole fractions add up to {whole:.4g}, not to 1.", "Check the table.")
    parts = [row["fraction"] / whole for row in rows]
    volumes = [x * row["molar_mass"] / row["density"] for x, row in zip(parts, rows, strict=True)]
    volume = sum(volumes)
    root = sum(w / volume * math.sqrt(row["surface_tension"]) for w, row in zip(volumes, rows, strict=True))
    if any(row["surface_tension"] > 55.0 and x > 0.0 for x, row in zip(parts, rows, strict=True)):
        ctx.warn("water", "A component has a surface tension like water: the rule is not made for aqueous mixtures.")
    return {
        "surface_tension": root * root,
        "molar_mean": sum(x * row["surface_tension"] for x, row in zip(parts, rows, strict=True)),
        "molar_volume": 1000.0 * volume,
        "lowest": min(row["surface_tension"] for row in rows),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Surface tension of a liquid mixture (Winterfeld, Scriven and Davis)",
        version="1.0.0",
        summary=(
            "Surface tension of a mixture of organic liquids from the surface tensions, molar masses and "
            "densities of its components, compared with the simple mean by moles."
        ),
        keywords=(
            "mixture surface tension",
            "Winterfeld-Scriven-Davis",
            "surface tension of a blend",
            "surface tension mixing rule",
            "混合液体表面张力",
            "混合物表面张力",
            "表面张力 混合规则",
            "Winterfeld 方程",
        ),
        inputs=(
            Param(
                "components",
                "The components of the liquid.",
                kind="table",
                min_rows=2,
                max_rows=10,
                fields=(
                    fraction("fraction", "Mole fraction in the liquid.", "x_i"),
                    positive(
                        "surface_tension", "Surface tension of the pure liquid at the same temperature.", "mN/m", "σ_i"
                    ),
                    positive("molar_mass", "Molar mass.", "g/mol", "M_i"),
                    positive("density", "Density of the pure liquid at the same temperature.", "kg/m**3", "ρ_i"),
                ),
            ),
        ),
        outputs=(
            Output("surface_tension", "Surface tension of the mixture.", "mN/m", "σ_M"),
            Output("molar_mean", "Mean weighted with the mole fractions.", "mN/m", "σ_x"),
            Output("molar_volume", "Molar volume of the mixture.", "cm**3/mol", "V_M"),
            Output("lowest", "Lowest surface tension of a component.", "mN/m", "σ_min"),
        ),
        formulas=(
            "V_i = M_i/ρ_i, V_M = Σ x_i·V_i",
            "φ_i = x_i·V_i/V_M",
            "σ_M = Σ_i Σ_j φ_i·φ_j·√(σ_i·σ_j) = (Σ φ_i·√σ_i)^2",
            "σ_x = Σ x_i·σ_i",
        ),
        assumptions=(
            "The volumes of the components add up.",
            "No component gathers at the surface more than the rule allows for.",
        ),
        limitations=(
            (
                "Not for mixtures with water: there a little alcohol or solvent lowers the surface tension far more "
                "than any mean."
            ),
            "Close to the point where the mixture splits into two liquids the rule gets worse.",
        ),
        sources=(WSD,),
        related=(
            "mechanical/X-1101",
            "mechanical/X-1103",
            "mechanical/X-4101",
            "mechanical/S-4001",
        ),
        formula=_formula,
    )
)
