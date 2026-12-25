"""mechanical/G-8404 — temperature of insulated steel in fire by the step method, EN 1993-1-2 4.2.5.2."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .g8401_en_fire_temperature_curves import check_steps, nominal
from .g8406_en_steel_thermal_properties import DENSITY, specific_heat

CALC_ID = "mechanical/G-8404"

EN = Source(
    title="EN 1993-1-2:2005, Eurocode 3: Design of steel structures, Part 1-2: Structural fire design",
    publisher="CEN",
    license_status="method_cited",
    section="4.2.5.2 (1) to (4), equation (4.27); 3.2.2; 3.4.1.2",
    note="Δθ_a,t = λ_p·(A_p/V)·(θ_g,t − θ_a,t)/(d_p·c_a·ρ_a·(1 + φ/3))·Δt − (e^(φ/10) − 1)·Δθ_g,t, but Δθ_a,t ≥ 0 "
    "if Δθ_g,t > 0; φ = c_p·ρ_p/(c_a·ρ_a)·d_p·A_p/V; Δt not more than 30 s; A_p is generally the inner surface "
    "area of the protection; c_p is temperature independent; c_a from 3.4.1.2, ρ_a = 7850 kg/m³. Method cited; "
    "text not reproduced. Checked against the public copy (PDF page 42) on 2026-12-19.",
)
EN91 = Source(
    title="EN 1991-1-2:2002, Eurocode 1: Actions on structures, Part 1-2: Actions on structures exposed to fire",
    publisher="CEN",
    license_status="method_cited",
    section="3.2.1 to 3.2.3",
    note="Nominal curves (3.4) to (3.6); see mechanical/G-8401. Checked against the public copy on 2026-12-19.",
)


def heat_up(curve, section_factor, thickness_m, lam_p, c_p, rho_p, duration_min, step_s, initial_c, critical_c=None):
    """Steel temperature of an insulated member by (4.27). Returns (θ_a end, θ_g end, θ_a max, t_cr min or None, φ0)."""
    total = duration_min * 60.0
    check_steps(total, step_s)
    t = 0.0
    theta_a = initial_c
    theta_max = theta_a
    t_cr = 0.0 if critical_c is not None and theta_a >= critical_c else None
    phi0 = c_p * rho_p / (specific_heat(theta_a) * DENSITY) * thickness_m * section_factor
    while t < total - 1e-9:
        dt = min(step_s, total - t)
        g0 = nominal(curve, t / 60.0)
        dg = nominal(curve, (t + dt) / 60.0) - g0
        ca = specific_heat(theta_a)
        phi = c_p * rho_p / (ca * DENSITY) * thickness_m * section_factor
        rise = lam_p * section_factor * (g0 - theta_a) / (thickness_m * ca * DENSITY * (1.0 + phi / 3.0)) * dt
        rise -= (math.exp(phi / 10.0) - 1.0) * dg
        if dg > 0.0 and rise < 0.0:
            rise = 0.0
        new = theta_a + rise
        if t_cr is None and critical_c is not None and new >= critical_c:
            t_cr = (t + dt * (critical_c - theta_a) / (new - theta_a)) / 60.0
        theta_a = new
        theta_max = max(theta_max, theta_a)
        t += dt
    return theta_a, nominal(curve, total / 60.0), theta_max, t_cr, phi0


def _formula(v, ctx):
    theta_a, theta_g, theta_max, t_cr, phi0 = heat_up(
        v["curve"],
        v["section_factor"],
        v["protection_thickness"] / 1000.0,
        v["protection_conductivity"],
        v["protection_specific_heat"],
        v["protection_density"],
        v["duration"],
        v["time_step"],
        v["initial_temperature"],
        v["critical_temperature"],
    )
    out = {
        "steel_temperature": theta_a,
        "gas_temperature": theta_g,
        "max_steel_temperature": theta_max,
        "heat_capacity_ratio": phi0,
        "protection_parameter": v["protection_conductivity"]
        * v["section_factor"]
        / (v["protection_thickness"] / 1000.0),
    }
    if v["critical_temperature"] is not None:
        if t_cr is None:
            ctx.warn(
                "critical_not_reached",
                f"The steel does not reach {v['critical_temperature']:g} °C within {v['duration']:g} min.",
            )
        else:
            out["time_to_critical"] = t_cr
    if theta_a > 1200.0:
        ctx.warn("above_1200", "The steel temperature is above 1200 °C, beyond the EN 1993-1-2 material data.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fire-protected (insulated) steel member temperature, step method (EN 1993-1-2 4.2.5.2)",
        version="1.0.1",
        summary=(
            "Uniform temperature of a steel member insulated by a fire protection material after a given time on "
            "the standard, external or hydrocarbon fire curve, by the step-by-step equation (4.27) of EN 1993-1-2 "
            "4.2.5.2 with the section factor A_p/V, the thickness, conductivity, specific heat and density of the "
            "protection and the temperature-dependent specific heat of steel, and the time at which a critical "
            "temperature is reached."
        ),
        keywords=(
            "protected steel temperature fire",
            "insulated steel member heating",
            "fire protection board spray step method",
            "EN 1993-1-2 4.2.5.2",
            "time to critical temperature protected",
            "欧标",
            "有防火保护钢构件升温",
            "防火涂料",
            "防火板",
            "步进法",
            "火灾",
        ),
        inputs=(
            Param(
                "curve",
                "Fire curve: standard (ISO 834), external or hydrocarbon (EN 1991-1-2 3.2).",
                kind="choice",
                choices=("standard", "external", "hydrocarbon"),
            ),
            Param(
                "section_factor",
                "Section factor A_p/V of the insulated member (see mechanical/G-8402).",
                unit="1/m",
                symbol="A_p/V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "protection_thickness",
                "Thickness of the fire protection material d_p.",
                unit="mm",
                symbol="d_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "protection_conductivity",
                "Thermal conductivity of the fire protection system λ_p (from EN 13381 tests).",
                unit="W/(m*K)",
                symbol="λ_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "protection_specific_heat",
                "Specific heat of the fire protection material c_p (temperature independent).",
                unit="J/(kg*K)",
                symbol="c_p",
                hard_min=0.0,
            ),
            Param(
                "protection_density",
                "Unit mass of the fire protection material ρ_p.",
                unit="kg/m**3",
                symbol="ρ_p",
                hard_min=0.0,
            ),
            Param("duration", "Fire exposure time.", unit="min", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "time_step",
                "Time interval Δt of the step method.",
                unit="s",
                symbol="Δt",
                default=30.0,
                default_reason="largest interval allowed, 4.2.5.2 (3)",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
            ),
            Param(
                "initial_temperature",
                "Steel temperature at the start.",
                unit="degC",
                symbol="θ_a,0",
                default=20.0,
                default_reason="20 °C, the start value of the EN 1991-1-2 curves",
                hard_min=20.0,
            ),
            Param(
                "critical_temperature",
                "Critical temperature θ_a,cr, for the time it is reached (see mechanical/G-8407).",
                unit="degC",
                symbol="θ_a,cr",
                required=False,
                hard_min=20.0,
            ),
        ),
        outputs=(
            Output("steel_temperature", "Steel temperature θ_a at the end of the exposure time.", "degC", "θ_a"),
            Output("time_to_critical", "Time at which θ_a reaches θ_a,cr.", "min", "t_cr"),
            Output("gas_temperature", "Gas temperature θ_g at the end of the exposure time.", "degC", "θ_g"),
            Output(
                "max_steel_temperature",
                "Highest steel temperature during the exposure.",
                "degC",
                "θ_a,max",
                intermediate=True,
            ),
            Output("heat_capacity_ratio", "φ at the start temperature.", "1", "φ_0", intermediate=True),
            Output("protection_parameter", "λ_p·(A_p/V)/d_p.", "W/(m**3*K)", "λ_p(A_p/V)/d_p", intermediate=True),
        ),
        formulas=(
            "Δθ_a,t = λ_p(A_p/V)(θ_g,t − θ_a,t)/[d_p·c_a·ρ_a(1 + φ/3)]·Δt − (e^(φ/10) − 1)Δθ_g,t",
            "Δθ_a,t ≥ 0 if Δθ_g,t > 0,   Δt ≤ 30 s",
            "φ = (c_p·ρ_p)/(c_a·ρ_a)·d_p·A_p/V",
            "c_a = c_a(θ_a) from EN 1993-1-2 3.4.1.2,   ρ_a = 7850 kg/m³",
            "θ_g from EN 1991-1-2 (3.4), (3.5) or (3.6)",
        ),
        assumptions=(
            "Explicit forward steps: θ_g,t, θ_a,t and c_a are taken at the start of each interval and Δθ_g,t is the "
            "rise of the gas temperature over the interval. The time to θ_a,cr is interpolated linearly in the step "
            "in which it is passed.",
            "λ_p, c_p and ρ_p are constant inputs; they must come from EN 13381 assessment of the product.",
        ),
        limitations=(
            "No time delay at 100 °C for moist protection materials (4.2.5.2 (5), ENV 13381-4).",
            "Nominal curves only; parametric fires and external steelwork are not covered.",
            "Intumescent coatings are normally assessed by design tables from ENV 13381-4/-8, not by constant "
            "material properties.",
        ),
        sources=(EN, EN91),
        formula=_formula,
    )
)
