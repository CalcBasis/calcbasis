"""mechanical/V-3304 — allowable axial compressive stress of a cylinder, GB/T 150.1-2024 clause 5.4.5."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-3304"
SAFETY_FACTOR = 2.0

GB_545 = Source(
    title="GB/T 150.1-2024 Pressure vessels, Part 1: General requirements, clause 5.4.5 (allowable axial "
    "compressive stress of cylinders), formulas (3) to (14)",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2024 edition and restated here in our own words. The method applies below "
    "the creep range to cylinders with R_o/δ_e from 5 to 800. Elastic critical stress of the ideal cylinder "
    "σ_cr = E·δ_e/(R_o·√(3(1 − ν²))) (3); plasticity parameter β = R_eL/σ_cr (4); shape parameter "
    "ω = L/√(R_o·δ_e) (5) with the two class boundaries ω_E (6) and ω_P (7). Critical stress of the ideal "
    "cylinder: R_eL for β ≤ 0.2 (8); σ_cr(−0.020 + 1.124β − 0.254β²) for 0.2 < β ≤ 1.2 (9); "
    "σ_cr(1.012 + 2.226·e^(−ω/2.220)) for β > 1.2 (10). Knock-down factor ρ: 0.9 for ω ≤ ω_P (11); a straight "
    "line between 0.9 at ω_P and the value of (13) at ω_E for ω_P < ω ≤ ω_E (12); 0.207 + 0.602·e^(−0.067ω) "
    "for ω > ω_E (13). Allowable stress [σ]cr = σ_acr·ρ/2.0 (14), not above the allowable tensile stress "
    "(5.4.5.7). Substituting (3) into (6) and (7) shows that ω = ω_E is the same condition as β = 1.2 and "
    "ω = ω_P the same as β = 0.2, so the three ranges of β and the three ranges of ω always coincide; the "
    "unit tests check this and the continuity of ρ. As printed, formulas (9) and (10) do not meet exactly at "
    "β = 1.2 (0.963·σ_cr against at least 1.012·σ_cr); the printed formulas are used as they are. The 2011 "
    "edition gave the allowable compressive stress through the external-pressure B charts instead; that "
    "method is not reproduced. NB/T 47041 was not read.",
)


def class_limits(length: float, radius: float, modulus: float, yield_strength: float, poisson: float):
    """(ω_P, ω_E) of formulas (7) and (6)."""
    k = math.sqrt(3.0 * (1.0 - poisson**2))
    base = modulus / (k * yield_strength)
    return (length / radius) * math.sqrt(0.2 * base), (length / radius) * math.sqrt(1.2 * base)


def ideal_critical_stress(sigma_cr: float, beta: float, omega: float, yield_strength: float) -> float:
    if beta <= 0.2:
        return yield_strength
    if beta <= 1.2:
        return sigma_cr * (-0.020 + 1.124 * beta - 0.254 * beta**2)
    return sigma_cr * (1.012 + 2.226 * math.exp(-omega / 2.220))


def knock_down(omega: float, omega_p: float, omega_e: float) -> float:
    if omega <= omega_p:
        return 0.9
    if omega <= omega_e:
        at_e = 0.207 + 0.602 * math.exp(-0.067 * omega_e)
        return at_e * (omega - omega_p) / (omega_e - omega_p) + 0.9 * (omega_e - omega) / (omega_e - omega_p)
    return 0.207 + 0.602 * math.exp(-0.067 * omega)


def _formula(v, ctx):
    radius = v["outside_diameter"] / 2.0
    t = v["effective_thickness"]
    slenderness = radius / t
    if slenderness < 5.0 * (1.0 - 1.0e-9) or slenderness > 800.0 * (1.0 + 1.0e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: R_o/δ_e = {slenderness:.4g} is outside 5 to 800.",
            hint="Clause 5.4.5 covers cylinders with R_o/δ_e from 5 to 800.",
        )
    e, rel, nu = v["elastic_modulus"], v["yield_strength"], v["poisson_ratio"]
    sigma_cr = e * t / (radius * math.sqrt(3.0 * (1.0 - nu**2)))
    beta = rel / sigma_cr
    omega = v["length"] / math.sqrt(radius * t)
    omega_p, omega_e = class_limits(v["length"], radius, e, rel, nu)
    sigma_acr = ideal_critical_stress(sigma_cr, beta, omega, rel)
    rho = knock_down(omega, omega_p, omega_e)
    buckling = sigma_acr * rho / SAFETY_FACTOR
    allowable = min(buckling, v["allowable_stress"])
    if buckling > v["allowable_stress"]:
        ctx.warn("tensile_allowable_governs", "The buckling value is above [σ]t, so [σ]t governs.")
    return {
        "allowable_compressive_stress": allowable,
        "buckling_allowable_stress": buckling,
        "elastic_critical_stress": sigma_cr,
        "plasticity_parameter": beta,
        "shape_parameter": omega,
        "ideal_critical_stress": sigma_acr,
        "knock_down_factor": rho,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Allowable axial compressive stress of a cylinder (GB/T 150.1)",
        version="1.0.0",
        summary=(
            "Gives the allowable axial compressive stress of a cylindrical shell by GB/T 150.1-2024 clause "
            "5.4.5: elastic critical stress, plasticity and length classes, knock-down factor and a safety "
            "factor of 2, capped by the allowable tensile stress."
        ),
        keywords=(
            "allowable compressive stress",
            "axial compression",
            "cylinder buckling",
            "knock-down factor",
            "skirt",
            "tower shell",
            "GB/T 150.1 5.4.5",
            "许用轴向压缩应力",
            "许用轴向压应力",
            "轴向失稳",
            "圆筒轴压稳定",
        ),
        inputs=(
            Param(
                "outside_diameter",
                "Outside diameter of the cylinder (R_o is half of it).",
                unit="mm",
                symbol="D_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_thickness",
                "Effective thickness δ_e of the cylinder.",
                unit="mm",
                symbol="δ_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length L of the cylinder.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus E of the material at design temperature.",
                unit="MPa",
                symbol="E^t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength R_eL of the material at design temperature.",
                unit="MPa",
                symbol="R_eL^t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_stress",
                "Allowable tensile stress [σ]t at design temperature, the upper limit of the result.",
                unit="MPa",
                symbol="[σ]^t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio ν of the material.",
                unit="1",
                symbol="ν",
                default=0.3,
                default_reason="usual value for steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("allowable_compressive_stress", "Allowable axial compressive stress.", "MPa", "[σ]_cr^t"),
            Output("buckling_allowable_stress", "σ_acr·ρ/2 before the cap at [σ]t.", "MPa", "σ_acr·ρ/n_ab"),
            Output("elastic_critical_stress", "Elastic critical stress σ_cr.", "MPa", "σ_cr", intermediate=True),
            Output("plasticity_parameter", "β = R_eL/σ_cr.", "1", "β", intermediate=True),
            Output("shape_parameter", "ω = L/√(R_o·δ_e).", "1", "ω", intermediate=True),
            Output("ideal_critical_stress", "Critical stress σ_acr.", "MPa", "σ_acr", intermediate=True),
            Output("knock_down_factor", "Knock-down factor ρ.", "1", "ρ", intermediate=True),
        ),
        formulas=(
            "σ_cr = E·δ_e/(R_o·√(3(1 − ν²))); β = R_eL/σ_cr; ω = L/√(R_o·δ_e)",
            "σ_acr = R_eL (β ≤ 0.2); σ_cr(−0.020 + 1.124β − 0.254β²) (0.2 < β ≤ 1.2); "
            "σ_cr(1.012 + 2.226·e^(−ω/2.220)) (β > 1.2)",
            "ρ = 0.9 (β ≤ 0.2); straight line from 0.9 at ω_P to ρ(ω_E) (0.2 < β ≤ 1.2); "
            "0.207 + 0.602·e^(−0.067ω) (β > 1.2)",
            "[σ]cr = σ_acr·ρ/2.0, not above [σ]t",
        ),
        assumptions=(
            "Design temperature below the creep range of the material.",
            "Fabrication tolerances of GB/T 150.4 are met.",
        ),
        limitations=(
            "Column buckling of a long slender vessel as a whole is not checked.",
            "The 1.2 factor for combinations with wind or earthquake is not applied.",
        ),
        sources=(GB_545,),
        related=("mechanical/V-3301", "mechanical/V-3305", "mechanical/V-6101"),
        formula=_formula,
    )
)
