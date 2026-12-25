"""mechanical/G-1107 — physical constants of structural steel as the design codes take them."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1107"
KSI = 6.894757293168361  # MPa per ksi
LB_FT3 = 16.018463373960138  # kg/m³ per lb/ft³

# standard: (E MPa, G MPa, Poisson's ratio, density kg/m³, expansion 1/K, where each value is stated)
CONSTANTS = {
    "AISC_360": (
        29000.0 * KSI,
        11200.0 * KSI,
        0.3,
        490.0 * LB_FT3,
        6.5e-6 * 1.8,
        "E = 29,000 ksi and G = 11,200 ksi are stated in the Specification; Poisson's ratio 0.3, the density "
        "490 lb/ft³ and the expansion 6.5 × 10⁻⁶ per °F are the values of the Commentary and the Manual.",
    ),
    "EN_1993_1_1": (
        210000.0,
        81000.0,
        0.3,
        7850.0,
        12.0e-6,
        "E, G, Poisson's ratio and the expansion (up to 100 °C) are the design values of clause 3.2.6; the "
        "density 7850 kg/m³ is 77.0 kN/m³, the lower value of EN 1991-1-1 table A.4 (77.0 to 78.5 kN/m³).",
    ),
    "GB_50017": (
        206000.0,
        79000.0,
        0.3,
        7850.0,
        12.0e-6,
        "E, G, the expansion and the density are the values of the physical-properties table 4.4.8; "
        "the table does not list Poisson's ratio, and 0.3 is the value in common use.",
    ),
}

AISC = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings",
    publisher="AISC",
    license_status="method_cited",
    note="Modulus of elasticity and shear modulus of steel as used throughout the Specification. E = 29,000 "
    "ksi and G = 11,200 ksi checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in "
    "January 2025) on 2026-12-25; the density and the coefficient of thermal expansion are AISC Manual "
    "values that were not read.",
)
EN = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="3.2.6 (2005 edition)",
    note="Design values of material coefficients. E, G, ν and α checked against the text of EN 1993-1-1:2005 (BS EN "
    "copy with the corrigenda) on 2026-12-18; the density range was checked against table A.4 of EN 1991-1-1:2002.",
)
GB = Source(
    title="GB 50017-2017, Standard for design of steel structures",
    publisher="MOHURD",
    license_status="method_cited",
    section="table 4.4.8",
    note="E, G, the thermal expansion and the density checked against a public online copy of the text of "
    "GB 50017-2017 on 2026-12-18.",
)


def _formula(v, ctx):
    e, g, nu, rho, alpha, _ = CONSTANTS[v["standard"]]
    return {
        "elastic_modulus": e,
        "shear_modulus": g,
        "poisson_ratio": nu,
        "density": rho,
        "thermal_expansion": alpha,
        "shear_modulus_isotropic": e / (2.0 * (1.0 + nu)),
        "unit_weight": rho * 9.80665 / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Physical constants of structural steel by design code",
        version="1.1.0",
        summary=(
            "Modulus of elasticity, shear modulus, Poisson's ratio, density and coefficient of thermal expansion "
            "of structural carbon steel as AISC 360, EN 1993-1-1 and GB 50017 take them in design. The three "
            "codes use slightly different moduli (about 200, 210 and 206 GPa), which matters when a buckling or "
            "deflection result is compared across codes. Room-temperature values; they do not apply to stainless "
            "steel or to elevated temperature."
        ),
        keywords=(
            "steel modulus of elasticity",
            "Young's modulus steel",
            "shear modulus",
            "Poisson ratio",
            "steel density",
            "thermal expansion steel",
            "29000 ksi",
            "210000 MPa",
            "206000",
            "钢材弹性模量",
            "剪切模量",
            "泊松比",
            "钢材密度",
            "线膨胀系数",
            "物理性能",
        ),
        inputs=(
            Param(
                "standard",
                "Design code whose values are wanted. No default: use the values of the code the design follows.",
                kind="choice",
                choices=tuple(CONSTANTS),
            ),
        ),
        outputs=(
            Output("elastic_modulus", "Modulus of elasticity.", "MPa", "E"),
            Output("shear_modulus", "Shear modulus as the code states it.", "MPa", "G"),
            Output("poisson_ratio", "Poisson's ratio.", "1", "ν"),
            Output("density", "Density.", "kg/m**3", "ρ"),
            Output("thermal_expansion", "Coefficient of linear thermal expansion.", "1/K", "α"),
            Output(
                "shear_modulus_isotropic",
                "E / (2 · (1 + ν)), for comparison with the stated shear modulus.",
                "MPa",
                intermediate=True,
            ),
            Output("unit_weight", "Weight per unit volume, ρ · g.", "kN/m**3", "γ", intermediate=True),
        ),
        formulas=(
            "E, G, ν, ρ, α = values of the chosen code",
            "G_iso = E / (2 · (1 + ν))",
            "γ = ρ · g",
        ),
        assumptions=("Structural carbon and low-alloy steel at room temperature.",),
        limitations=(
            "Not for stainless steel, cast iron or aluminium, and not for elevated temperature or fire design.",
            "The AISC density and the US thermal expansion coefficient are written from memory and have "
            "not been compared with a text; the other values were checked on 2026-12-18.",
        ),
        sources=(AISC, EN, GB),
        related=("mechanical/G-2101", "mechanical/G-2202", "mechanical/G-2302"),
        formula=_formula,
    )
)
