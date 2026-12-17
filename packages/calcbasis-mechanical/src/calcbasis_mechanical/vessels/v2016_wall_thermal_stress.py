"""mechanical/V-2016 — thermal stress in a cylinder or sphere wall from a steady temperature difference
through the thickness."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p231_fill_pressurizing_volume import ELASTIC_MODULUS

CALC_ID = "mechanical/V-2016"

SHAPES = ("cylinder", "sphere")

THERMAL = Source(
    title="Thermal stresses in a hollow cylinder and a hollow sphere with steady radial heat flow (Timoshenko "
    "and Goodier, Theory of Elasticity, chapter 13; Roark's Formulas for Stress and Strain, chapter on "
    "thermal stresses)",
    license_status="public_domain",
    note="Steady conduction gives a logarithmic temperature through a cylinder wall and a 1/r temperature "
    "through a sphere wall; the surface stresses then have the closed forms listed. The formulas are written "
    "from memory of these two books, which were not opened. They were checked on 2026-12-17 in three ways: "
    "against the general result for a free hollow body with stress-free surfaces, surface stress = "
    "E·α·(T_mean − T_surface)/(1 − ν), with the mean temperature integrated numerically (unit tests); against the thin-wall limit E·α·ΔT/(2·(1 − ν)); and, for the cylinder, against the benchmark "
    "that Autodesk publishes from Roark, 5th edition, section 15.6 case 16 (radii 1 and 2 in, 10 °F, "
    "E = 30e6 psi, α = 6e-6 per °F, ν = 0.3: 1574 psi at the bore and 998 psi at the outside, reproduced in "
    "magnitude; the hotter surface is the one in compression).",
    url="https://help.autodesk.com/cloudhelp/ENU/Fusion-Simulate/files/GUID-7F7FDC95-AE83-455F-BDB1-42833851A911.htm",
)


def cylinder_surface(k: float) -> tuple[float, float]:
    """Hoop (= axial) stress at bore and outside over E·α·(T_i − T_o)/(2·(1 − ν)), K = b/a."""
    ln = math.log(k)
    return (1.0 - 2.0 * k**2 * ln / (k**2 - 1.0)) / ln, (1.0 - 2.0 * ln / (k**2 - 1.0)) / ln


def sphere_surface(k: float) -> tuple[float, float]:
    """Tangential stress at bore and outside over E·α·(T_i − T_o)/(2·(1 − ν)), K = b/a."""
    cube = k**3 - 1.0
    return -k * (k - 1.0) * (1.0 + 2.0 * k) / cube, (k - 1.0) * (2.0 + k) / cube


def _formula(v, ctx):
    d_in, t = v["inside_diameter"], v["thickness"]
    k = (d_in + 2.0 * t) / d_in
    delta = v["inside_temperature"] - v["outside_temperature"]
    if delta == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the two surface temperatures are equal, so there is no thermal stress.",
            hint="Give the metal temperatures of the inside and outside surfaces.",
        )
    thin = v["elastic_modulus"] * 1e3 * v["expansion_coefficient"] * delta / (2.0 * (1.0 - v["poisson_ratio"]))
    f_in, f_out = cylinder_surface(k) if v["shape"] == "cylinder" else sphere_surface(k)
    inside, outside = thin * f_in, thin * f_out
    if k > 1.5:
        ctx.warn(
            "very_thick_wall",
            f"Outside over inside diameter is {k:.3g}: the formulas remain exact for the steady temperature "
            "field, but check that the surface temperatures given are metal temperatures, not fluid temperatures.",
        )
    return {
        "inside_surface_stress": inside,
        "outside_surface_stress": outside,
        "maximum_tensile_stress": max(inside, outside),
        "thin_wall_stress": abs(thin),
        "diameter_ratio": k,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Thermal stress from a temperature difference through the wall",
        version="1.0.0",
        summary=(
            "Thermal stress at the inside and outside surfaces of a cylindrical or spherical shell with steady "
            "heat flow through the wall, from the two surface temperatures: exact thick-wall solution and the "
            "thin-wall value E·α·ΔT/(2·(1 − ν))."
        ),
        keywords=(
            "thermal stress",
            "temperature gradient",
            "through wall temperature difference",
            "radial thermal gradient",
            "heat flux stress",
            "温差应力",
            "热应力",
            "壁厚温差",
            "径向温差",
        ),
        inputs=(
            Param(
                "shape", "Cylinder (ends free to move, away from the ends) or sphere.", kind="choice", choices=SHAPES
            ),
            Param(
                "inside_diameter", "Inside diameter.", unit="mm", symbol="D_i", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("thickness", "Wall thickness.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "inside_temperature",
                "Metal temperature of the inside surface.",
                unit="degC",
                symbol="T_i",
                hard_min=-273.15,
                hard_max=1500.0,
            ),
            Param(
                "outside_temperature",
                "Metal temperature of the outside surface.",
                unit="degC",
                symbol="T_o",
                hard_min=-273.15,
                hard_max=1500.0,
            ),
            ELASTIC_MODULUS,
            Param(
                "expansion_coefficient",
                "Mean coefficient of linear thermal expansion at the wall temperature (mechanical/P-111). No default.",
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
        ),
        outputs=(
            Output(
                "inside_surface_stress",
                "Stress at the inside surface, tangential (and axial for the cylinder); negative is compression.",
                "MPa",
                "σ_i",
            ),
            Output(
                "outside_surface_stress",
                "Stress at the outside surface, tangential (and axial for the cylinder).",
                "MPa",
                "σ_o",
            ),
            Output("maximum_tensile_stress", "The larger of the two, at the colder surface.", "MPa", "σ_max"),
            Output("thin_wall_stress", "Thin-wall value E·α·|ΔT|/(2·(1 − ν)).", "MPa", "σ_thin"),
            Output("diameter_ratio", "Outside over inside diameter.", "", "K", intermediate=True),
        ),
        formulas=(
            "σ_thin = E·α·(T_i − T_o)/(2·(1 − ν)), K = (D_i + 2·t)/D_i",
            "cylinder: σ_i = σ_thin·[1 − 2·K²·ln K/(K² − 1)]/ln K, σ_o = σ_thin·[1 − 2·ln K/(K² − 1)]/ln K",
            "sphere: σ_i = −σ_thin·K·(K − 1)·(1 + 2·K)/(K³ − 1), σ_o = σ_thin·(K − 1)·(2 + K)/(K³ − 1)",
        ),
        assumptions=(
            "Steady heat flow, uniform around and along the shell, constant conductivity; elastic material "
            "with constant E, α and ν.",
            "Cylinder: long, with ends free to move axially (the axial stress then equals the tangential stress "
            "at both surfaces); the radial stress is zero at both surfaces.",
        ),
        limitations=(
            "Not for transients (thermal shock), where the surface stress can approach E·α·ΔT/(1 − ν), twice "
            "the thin-wall steady value.",
            "Not near the ends, supports, nozzles or thickness changes.",
            "The result is a secondary stress to be added to the pressure stresses; this calculation makes "
            "no code check.",
        ),
        sources=(THERMAL,),
        related=("mechanical/V-2001", "mechanical/V-2004", "mechanical/V-7103", "mechanical/P-602"),
        formula=_formula,
    )
)
