"""mechanical/G-8406 — thermal properties of carbon steel at elevated temperature, EN 1993-1-2 3.2.2 and 3.4.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8406"

EN = Source(
    title="EN 1993-1-2:2005, Eurocode 3: Design of steel structures, Part 1-2: Structural fire design",
    publisher="CEN",
    license_status="method_cited",
    section="3.2.2 and 3.4.1.1 to 3.4.1.3, equations (3.1a) to (3.3b)",
    note="Thermal elongation Δl/l = 1.2×10⁻⁵θ + 0.4×10⁻⁸θ² − 2.416×10⁻⁴ (20 ≤ θ < 750 °C), 1.1×10⁻² (750 to 860 °C), "
    "2×10⁻⁵θ − 6.2×10⁻³ (860 < θ ≤ 1200 °C). Specific heat c_a = 425 + 7.73×10⁻¹θ − 1.69×10⁻³θ² + 2.22×10⁻⁶θ³ "
    "(20 ≤ θ < 600), 666 + 13002/(738 − θ) (600 ≤ θ < 735), 545 + 17820/(θ − 731) (735 ≤ θ < 900), 650 J/kgK (900 "
    "to 1200). Thermal conductivity λ_a = 54 − 3.33×10⁻²θ (20 ≤ θ < 800), 27.3 W/mK (800 to 1200). Unit mass ρ_a "
    "= 7850 kg/m³, independent of temperature. Method cited; text not reproduced. Checked against the public copy "
    "(PDF pages 22, 25, 27 and 28) on 2026-12-19.",
)

DENSITY = 7850.0


def elongation(theta):
    """Relative thermal elongation Δl/l of carbon steel (3.1a to 3.1c)."""
    if theta < 750.0:
        return 1.2e-5 * theta + 0.4e-8 * theta**2 - 2.416e-4
    if theta <= 860.0:
        return 1.1e-2
    return 2e-5 * theta - 6.2e-3


def specific_heat(theta):
    """Specific heat c_a of carbon steel in J/kgK (3.2a to 3.2d)."""
    if theta < 600.0:
        return 425.0 + 7.73e-1 * theta - 1.69e-3 * theta**2 + 2.22e-6 * theta**3
    if theta < 735.0:
        return 666.0 + 13002.0 / (738.0 - theta)
    if theta < 900.0:
        return 545.0 + 17820.0 / (theta - 731.0)
    return 650.0


def conductivity(theta):
    """Thermal conductivity λ_a of carbon steel in W/mK (3.3a, 3.3b)."""
    if theta < 800.0:
        return 54.0 - 3.33e-2 * theta
    return 27.3


def _formula(v, ctx):
    theta = v["temperature"]
    if theta > 1200.0 + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {theta:g} °C is above 1200 °C, the end of the EN 1993-1-2 expressions. No result is returned.",
            hint="The expressions of 3.4.1 run from 20 °C to 1200 °C.",
        )
    strain = elongation(theta)
    ca = specific_heat(theta)
    lam = conductivity(theta)
    out = {
        "thermal_elongation": strain,
        "specific_heat": ca,
        "thermal_conductivity": lam,
        "density": DENSITY,
        "thermal_diffusivity": lam / (DENSITY * ca),
        "volumetric_heat_capacity": DENSITY * ca / 1e6,
    }
    if v["length"] is not None:
        out["free_elongation"] = strain * v["length"]
    if 600.0 <= theta < 900.0:
        ctx.warn(
            "phase_change",
            "Between 600 °C and 900 °C the specific heat has its peak (5000 J/kgK at 735 °C) from the change in the "
            "crystal structure of the steel.",
        )
    if 750.0 <= theta <= 860.0:
        ctx.warn("elongation_plateau", "Between 750 °C and 860 °C the thermal elongation stays at 1.1×10⁻².")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal properties of carbon steel in fire: elongation, specific heat, conductivity (EN 1993-1-2 3.4)",
        version="1.0.0",
        summary=(
            "Relative thermal elongation Δl/l, specific heat c_a and thermal conductivity λ_a of carbon steel at a "
            "given temperature from 20 °C to 1200 °C, with the unit mass 7850 kg/m³, the thermal diffusivity and, "
            "when a length is given, the free elongation, to EN 1993-1-2 3.2.2 and 3.4.1."
        ),
        keywords=(
            "steel specific heat elevated temperature",
            "steel thermal conductivity fire",
            "thermal elongation of steel in fire",
            "EN 1993-1-2 3.4",
            "thermal properties carbon steel",
            "欧标",
            "高温下钢材热工参数",
            "比热",
            "导热系数",
            "热膨胀",
            "火灾",
        ),
        inputs=(
            Param("temperature", "Steel temperature θ_a.", unit="degC", symbol="θ_a", hard_min=20.0),
            Param(
                "length",
                "Member length at 20 °C, for the free elongation.",
                unit="mm",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("thermal_elongation", "Relative thermal elongation Δl/l.", "1", "Δl/l"),
            Output("specific_heat", "Specific heat c_a.", "J/(kg*K)", "c_a"),
            Output("thermal_conductivity", "Thermal conductivity λ_a.", "W/(m*K)", "λ_a"),
            Output("free_elongation", "Free elongation Δl = (Δl/l)·l.", "mm", "Δl"),
            Output("density", "Unit mass ρ_a.", "kg/m**3", "ρ_a", intermediate=True),
            Output("thermal_diffusivity", "a = λ_a/(ρ_a·c_a).", "m**2/s", "a", intermediate=True),
            Output("volumetric_heat_capacity", "ρ_a·c_a.", "MJ/(m**3*K)", "ρ_a·c_a", intermediate=True),
        ),
        formulas=(
            "Δl/l = 1.2×10⁻⁵θ_a + 0.4×10⁻⁸θ_a² − 2.416×10⁻⁴   (20 ≤ θ_a < 750 °C)",
            "Δl/l = 1.1×10⁻² (750 ≤ θ_a ≤ 860 °C);   Δl/l = 2×10⁻⁵θ_a − 6.2×10⁻³ (860 < θ_a ≤ 1200 °C)",
            "c_a = 425 + 7.73×10⁻¹θ_a − 1.69×10⁻³θ_a² + 2.22×10⁻⁶θ_a³ J/kgK   (20 ≤ θ_a < 600 °C)",
            "c_a = 666 + 13002/(738 − θ_a)   (600 ≤ θ_a < 735 °C)",
            "c_a = 545 + 17820/(θ_a − 731)   (735 ≤ θ_a < 900 °C);   c_a = 650   (900 ≤ θ_a ≤ 1200 °C)",
            "λ_a = 54 − 3.33×10⁻²θ_a W/mK   (20 ≤ θ_a < 800 °C);   λ_a = 27.3   (800 ≤ θ_a ≤ 1200 °C)",
            "ρ_a = 7850 kg/m³,   a = λ_a/(ρ_a·c_a),   Δl = (Δl/l)·l",
        ),
        assumptions=(
            "Δl/l is measured from the length at 20 °C, so it is close to zero at 20 °C.",
            "The design values equal the characteristic values (γ_M,fi = 1.0, recommended in EN 1993-1-2 2.3 (2)).",
        ),
        limitations=(
            "Carbon steel only: stainless steel properties are in EN 1993-1-2 annex C.",
            "Fire protection materials must be assessed by the test methods of EN 13381 (3.4.3); no values are given.",
            "The free elongation ignores restraint; thermal stresses and forces are not calculated.",
        ),
        sources=(EN,),
        formula=_formula,
    )
)
