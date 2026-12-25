"""mechanical/G-8403 — temperature of unprotected steel in fire by the step method, EN 1993-1-2 4.2.5.1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .g8401_en_fire_temperature_curves import ALPHA_C, check_steps, heat_flux, nominal
from .g8406_en_steel_thermal_properties import DENSITY, specific_heat

CALC_ID = "mechanical/G-8403"

EN = Source(
    title="EN 1993-1-2:2005, Eurocode 3: Design of steel structures, Part 1-2: Structural fire design",
    publisher="CEN",
    license_status="method_cited",
    section="4.2.5.1, equations (4.25), (4.26a), (4.26b); 2.2 (2); 3.2.2; 3.4.1.2",
    note="Δθ_a,t = k_sh·(A_m/V)/(c_a·ρ_a)·h_net,d·Δt with Δt ≤ 5 s and A_m/V not less than 10 m⁻¹; h_net,d from "
    "EN 1991-1-2 with ε_f = 1.0 and ε_m = 0.7 for carbon steel; c_a from 3.4.1.2; ρ_a = 7850 kg/m³; k_sh = "
    "0.9[A_m/V]_b/[A_m/V] for I-sections under nominal fire actions, else [A_m/V]_b/[A_m/V], k_sh = 1 for convex "
    "sections and conservative when ignored. Method cited; text not reproduced. Checked against the public copy "
    "(PDF pages 39 and 40) on 2026-12-19.",
)
EN91 = Source(
    title="EN 1991-1-2:2002, Eurocode 1: Actions on structures, Part 1-2: Actions on structures exposed to fire",
    publisher="CEN",
    license_status="method_cited",
    section="3.1 and 3.2",
    note="Net heat flux (3.1) to (3.3) and the nominal curves (3.4) to (3.6) with their convection coefficients; see "
    "mechanical/G-8401. Checked against the public copy on 2026-12-19.",
)


def heat_up(curve, section_factor, ksh, duration_min, step_s, emissivity, phi, initial_c, critical_c=None):
    """Explicit step-by-step steel temperature. Returns (θ_a end, θ_g end, θ_a max, time to θ_cr in min or None)."""
    alpha = ALPHA_C[curve]
    factor = ksh * section_factor / DENSITY
    total = duration_min * 60.0
    check_steps(total, step_s)
    t = 0.0
    theta_a = initial_c
    theta_max = theta_a
    t_cr = 0.0 if critical_c is not None and theta_a >= critical_c else None
    while t < total - 1e-9:
        dt = min(step_s, total - t)
        theta_g = nominal(curve, t / 60.0)
        conv, rad = heat_flux(alpha, theta_g, theta_a, emissivity, phi)
        new = theta_a + factor / specific_heat(theta_a) * (conv + rad) * dt
        if t_cr is None and critical_c is not None and new >= critical_c:
            t_cr = (t + dt * (critical_c - theta_a) / (new - theta_a)) / 60.0
        theta_a = new
        theta_max = max(theta_max, theta_a)
        t += dt
    return theta_a, nominal(curve, total / 60.0), theta_max, t_cr


def _formula(v, ctx):
    am_v = v["section_factor"]
    if am_v < 10.0:
        ctx.warn("section_factor_floor", f"A_m/V = {am_v:g} m⁻¹ is below 10 m⁻¹; 10 m⁻¹ is used (4.2.5.1 (5)).")
        am_v = 10.0
    ksh = v["shadow_factor"]
    theta_a, theta_g, theta_max, t_cr = heat_up(
        v["curve"],
        am_v,
        ksh,
        v["duration"],
        v["time_step"],
        v["member_emissivity"],
        v["configuration_factor"],
        v["initial_temperature"],
        v["critical_temperature"],
    )
    out = {
        "steel_temperature": theta_a,
        "gas_temperature": theta_g,
        "max_steel_temperature": theta_max,
        "effective_section_factor": ksh * am_v,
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
        name="Unprotected steel member temperature in fire, step method (EN 1993-1-2 4.2.5.1)",
        version="1.0.1",
        summary=(
            "Uniform temperature of an unprotected steel member after a given time on the standard, external or "
            "hydrocarbon fire curve, by the step-by-step method of EN 1993-1-2 4.2.5.1 with the section factor "
            "A_m/V, the shadow factor k_sh, the temperature-dependent specific heat and the EN 1991-1-2 net heat "
            "flux, and the time at which a critical temperature is reached."
        ),
        keywords=(
            "unprotected steel temperature fire",
            "step method steel heating",
            "EN 1993-1-2 4.2.5.1",
            "time to critical temperature",
            "section factor Am/V heating",
            "欧标",
            "无防火保护钢构件升温",
            "步进法",
            "钢构件升温",
            "火灾",
            "耐火时间",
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
                "Section factor A_m/V of the unprotected member (see mechanical/G-8402).",
                unit="1/m",
                symbol="A_m/V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shadow_factor",
                "Correction factor for the shadow effect k_sh (4.26a or 4.26b).",
                symbol="k_sh",
                default=1.0,
                default_reason="k_sh = 1, convex section or shadow effect ignored (conservative, 4.2.5.1 NOTE)",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param("duration", "Fire exposure time.", unit="min", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "time_step",
                "Time interval Δt of the step method.",
                unit="s",
                symbol="Δt",
                default=5.0,
                default_reason="largest interval allowed, 4.2.5.1 (4)",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "member_emissivity",
                "Surface emissivity of the member ε_m.",
                symbol="ε_m",
                default=0.7,
                default_reason="carbon steel, EN 1993-1-2 2.2 (2)",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "configuration_factor",
                "Configuration factor Φ.",
                symbol="Φ",
                default=1.0,
                default_reason="EN 1991-1-2 3.1 (7) when no specific data",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "initial_temperature",
                "Steel and gas temperature at the start.",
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
            Output("effective_section_factor", "k_sh·A_m/V.", "1/m", "k_sh·A_m/V", intermediate=True),
        ),
        formulas=(
            "Δθ_a,t = k_sh·(A_m/V)/(c_a·ρ_a)·h_net,d·Δt,   Δt ≤ 5 s,   A_m/V ≥ 10 m⁻¹",
            "h_net,d = α_c(θ_g − θ_a) + Φ·ε_m·ε_f·σ[(θ_g + 273)⁴ − (θ_a + 273)⁴],   ε_f = 1.0",
            "k_sh = 0.9[A_m/V]_b/[A_m/V] (I-sections, nominal fire);   [A_m/V]_b/[A_m/V] (other)",
            "c_a = c_a(θ_a) from EN 1993-1-2 3.4.1.2,   ρ_a = 7850 kg/m³",
            "θ_g from EN 1991-1-2 (3.4), (3.5) or (3.6) with α_c = 25, 25 or 50 W/m²K",
        ),
        assumptions=(
            "Explicit forward steps: θ_g, h_net,d and c_a are taken at the start of each interval. The time to θ_a,cr "
            "is interpolated linearly within the step in which it is passed.",
            "The member is fully engulfed (θ_r = θ_g); the steel temperature is uniform over the cross-section.",
            "k_sh is an input: G-8402 returns it for I-sections; 1.0 is conservative.",
        ),
        limitations=(
            "Nominal curves only; parametric curves (EN 1991-1-2 annex A) and protected members (4.2.5.2) are not "
            "covered.",
            "Internal steelwork only: external steelwork (4.2.5.4) and members in hollow encasement are not covered.",
            "Results above 1200 °C are outside the material data of EN 1993-1-2.",
        ),
        sources=(EN, EN91),
        formula=_formula,
    )
)
