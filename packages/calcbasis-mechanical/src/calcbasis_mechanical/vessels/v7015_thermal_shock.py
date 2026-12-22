"""mechanical/V-7015 — surface stress from a sudden change of fluid temperature (thermal shock)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p231_fill_pressurizing_volume import ELASTIC_MODULUS

CALC_ID = "mechanical/V-7015"

RESTRAINED = Source(
    title="Thermal stress of a fully restrained surface layer (thermoelasticity; Timoshenko and Goodier, "
    "Theory of Elasticity, chapter 13)",
    license_status="public_domain",
    note="A thin surface layer that suddenly takes a temperature ΔT different from the bulk of the wall is "
    "kept from straining in its own plane, which gives the equal biaxial stress σ_0 = E·α·ΔT/(1 − ν): "
    "tension when the surface is cooled, compression when heated. This is the upper bound, reached only "
    "with a very high heat transfer coefficient.",
)
MANSON = Source(
    title="Manson, Behavior of materials under conditions of thermal stress, NACA Technical Note 2933 (1953)",
    license_status="public_domain",
    note="For a plate of half-thickness a cooled or heated on both faces with a heat transfer coefficient h, "
    "the largest surface stress is the fraction 1/(1.5 + 3.25/Bi − 0.5·e^(−16/Bi)) of σ_0, with the Biot "
    "number Bi = h·a/k. Manson's fit to the exact series solution, first written from memory and checked on "
    "2026-12-22 in NACA TN 2933 (equation 8, β = a·h/k with a the half thickness; NASA Technical Reports "
    "Server). On 2026-12-17 it was compared with a finite-difference solution of the transient conduction "
    "problem (surface stress = E·α·(T_mean − T_surface)/(1 − ν), largest over time): agreement within 5 % "
    "for Biot numbers from 0.2 to 50. A wall shocked on one face with the other face insulated behaves as "
    "half of such a plate only for temperature; it can bow, so the plate value is then an upper estimate "
    "unless the wall is held flat, as the wall of a cylinder is.",
)


def reduction(biot: float) -> float:
    return 1.0 / (1.5 + 3.25 / biot - 0.5 * math.exp(-16.0 / biot))


def _formula(v, ctx):
    step = v["temperature_step"]
    if step == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the temperature step is zero.",
            hint="Give the sudden change of the fluid temperature; negative for cooling.",
        )
    sigma_0 = v["elastic_modulus"] * 1e3 * v["expansion_coefficient"] * abs(step) / (1.0 - v["poisson_ratio"])
    out = {"restrained_stress": sigma_0}
    h, k, a = v["heat_transfer_coefficient"], v["thermal_conductivity"], v["characteristic_thickness"]
    given = [x is not None for x in (h, k, a)]
    if all(given):
        biot = h * a / 1e3 / k
        factor = reduction(biot)
        out.update(biot_number=biot, stress_fraction=factor, surface_stress=sigma_0 * factor)
        if biot < 0.1:
            ctx.warn(
                "low_biot_number",
                f"Bi = {biot:.3g} is below 0.1: the wall follows the fluid almost uniformly and the shock stress "
                "is small; the fit is outside the range in which it was checked (0.2 to 50).",
            )
        elif biot > 50.0:
            ctx.warn(
                "high_biot_number",
                f"Bi = {biot:.3g} is above 50, outside the range in which the fit was checked; the stress "
                "approaches the fully restrained value.",
            )
    elif any(given):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the reduction for a finite heat transfer coefficient needs heat_transfer_coefficient, "
            "thermal_conductivity and characteristic_thickness together.",
            hint="Give all three, or none for the fully restrained upper bound alone.",
        )
    else:
        out["surface_stress"] = sigma_0
        ctx.warn(
            "upper_bound_only",
            "No heat transfer data were given: the surface stress is the fully restrained upper bound, which "
            "assumes the surface takes the new temperature instantly.",
        )
    ctx.warn(
        "stress_sign",
        "The surface stress is tensile (cracking risk)."
        if step < 0.0
        else "The surface stress is compressive; the tension is in the interior and smaller.",
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal shock stress from a sudden temperature change",
        version="1.0.0",
        summary=(
            "Largest surface stress in a wall when the fluid temperature changes suddenly: the fully restrained "
            "upper bound E·α·ΔT/(1 − ν) and, with the heat transfer coefficient, conductivity and thickness, "
            "the reduced value for a finite Biot number."
        ),
        keywords=(
            "thermal shock",
            "sudden temperature change",
            "transient thermal stress",
            "quench",
            "Biot number",
            "cold water injection",
            "热冲击",
            "温度突变",
            "瞬态热应力",
            "急冷",
            "骤冷",
        ),
        inputs=(
            Param(
                "temperature_step",
                "Sudden change of the fluid temperature at the surface: negative for cooling (cold shock), "
                "positive for heating.",
                unit="delta_degC",
                symbol="ΔT",
                hard_min=-2000.0,
                hard_max=2000.0,
            ),
            ELASTIC_MODULUS,
            Param(
                "expansion_coefficient",
                "Coefficient of linear thermal expansion at the wall temperature (mechanical/P-111). No default.",
                unit="1/K",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=5e-6,
                soft_max=3e-5,
                range_reason="Expansion coefficients of metals lie between about 8e-6 and 24e-6 per kelvin.",
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.49,
            ),
            Param(
                "heat_transfer_coefficient",
                "Heat transfer coefficient between fluid and surface during the shock (optional, with the next "
                "two). No default: it ranges from tens of W/(m²·K) for gases to tens of thousands for boiling "
                "or condensing water.",
                unit="W/(m**2*K)",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thermal_conductivity",
                "Thermal conductivity of the wall material (optional): carbon steel about 45 to 50, austenitic "
                "stainless steel about 15 to 20 W/(m·K).",
                unit="W/(m*K)",
                symbol="k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "characteristic_thickness",
                "Depth the heat has to travel (optional): the full wall thickness when one face is shocked and "
                "the other is insulated or in still air; half the thickness when both faces are shocked.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "surface_stress",
                "Largest surface stress during the transient (magnitude; equal in both surface directions).",
                "MPa",
                "σ_max",
            ),
            Output("restrained_stress", "Fully restrained upper bound.", "MPa", "σ_0"),
            Output("stress_fraction", "Surface stress over the upper bound.", "", "σ_max/σ_0"),
            Output("biot_number", "Biot number h·a/k.", "", "Bi"),
        ),
        formulas=(
            "σ_0 = E·α·|ΔT|/(1 − ν)",
            "Bi = h·a/k",
            "σ_max = σ_0/(1.5 + 3.25/Bi − 0.5·e^(−16/Bi))",
        ),
        assumptions=(
            "Step change of the fluid temperature on a wall at uniform temperature; constant properties; "
            "elastic material.",
            "The wall cannot bend or bow (a plate shocked on both faces, or the wall of a cylinder or sphere "
            "that is thin against its radius).",
        ),
        limitations=(
            "An estimate for screening. Geometry (nozzle corners, thickness changes), a ramp instead of a step, "
            "and temperature-dependent properties need a transient analysis.",
            "The stress is a peak thermal stress: it matters for fatigue and brittle fracture, not for "
            "plastic collapse. No code check is made.",
            "The reduction formula is Manson's fit (NACA TN 2933, equation 8); it was also checked numerically for Biot "
            "numbers 0.2 to 50.",
        ),
        sources=(RESTRAINED, MANSON),
        related=("mechanical/V-2016", "mechanical/V-7103", "mechanical/P-602"),
        formula=_formula,
    )
)
