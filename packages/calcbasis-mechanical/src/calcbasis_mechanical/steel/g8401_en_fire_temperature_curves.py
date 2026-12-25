"""mechanical/G-8401 — fire gas temperature curves and net heat flux, EN 1991-1-2 3.1, 3.2 and annex A."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8401"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN = Source(
    title="EN 1991-1-2:2002, Eurocode 1: Actions on structures, Part 1-2: Actions on structures exposed to fire",
    publisher="CEN",
    license_status="method_cited",
    section="3.1 (equations 3.1 to 3.3), 3.2.1 to 3.2.3 (equations 3.4 to 3.6), 3.3.1.1 (3) and annex A",
    note="Standard curve θ_g = 20 + 345·log10(8t + 1), α_c = 25 W/m²K; external curve θ_g = 660(1 − 0.687e^(−0.32t) "
    "− 0.313e^(−3.8t)) + 20, α_c = 25; hydrocarbon curve θ_g = 1080(1 − 0.325e^(−0.167t) − 0.675e^(−2.5t)) + 20, "
    "α_c = 50 (t in minutes). Simple fire models use α_c = 35. Net heat flux h_net = α_c(θ_g − θ_m) + "
    "Φ·ε_m·ε_f·σ[(θ_r + 273)⁴ − (θ_m + 273)⁴], σ = 5.67×10⁻⁸ W/m²K⁴. Annex A parametric curve: equations A.1, A.2a, "
    "A.2b, A.6 to A.12 with the limits 100 ≤ b ≤ 2200, 0.02 ≤ O ≤ 0.20, 50 ≤ q_t,d ≤ 1000 MJ/m² and t_lim = 25, 20 "
    "or 15 min for slow, medium or fast fire growth. Method cited; text not reproduced. Checked against the public "
    "copy (PDF pages 25 to 27 and 32 to 34) on 2026-12-19.",
)
EN12 = Source(
    title="EN 1993-1-2:2005, Eurocode 3: Design of steel structures, Part 1-2: Structural fire design",
    publisher="CEN",
    license_status="method_cited",
    section="2.2 (2) and 4.2.5.1 (3)",
    note="Surface emissivity of carbon steel ε_m = 0.7 (0.4 for stainless steel); h_net,d is taken from EN 1991-1-2 "
    "with ε_f = 1.0. Checked against the public copy on 2026-12-19.",
)

SIGMA = 5.67e-8
ALPHA_C = {"standard": 25.0, "external": 25.0, "hydrocarbon": 50.0, "parametric": 35.0}
T_LIM_H = {"slow": 25.0 / 60.0, "medium": 20.0 / 60.0, "fast": 15.0 / 60.0}
_B_REF = 0.04 / 1160.0


MAX_STEPS = 100_000


def check_steps(total_s: float, step_s: float) -> None:
    """Refuse a time step so small that the fire would take more than MAX_STEPS steps."""
    if total_s / step_s > MAX_STEPS:
        raise CalcError(
            "invalid_value",
            f"time_step = {step_s:g} s gives more than {MAX_STEPS} steps over {total_s / 60.0:g} min.",
            hint=f"Use a time step of at least {total_s / MAX_STEPS:.3g} s.",
        )


def nominal(curve, t_min):
    """Gas temperature in °C of a nominal curve (standard, external or hydrocarbon) at t minutes."""
    if curve == "standard":
        return 20.0 + 345.0 * math.log10(8.0 * t_min + 1.0)
    if curve == "external":
        return 660.0 * (1.0 - 0.687 * math.exp(-0.32 * t_min) - 0.313 * math.exp(-3.8 * t_min)) + 20.0
    return 1080.0 * (1.0 - 0.325 * math.exp(-0.167 * t_min) - 0.675 * math.exp(-2.5 * t_min)) + 20.0


def _heating(t_star):
    return 20.0 + 1325.0 * (
        1.0 - 0.324 * math.exp(-0.2 * t_star) - 0.204 * math.exp(-1.7 * t_star) - 0.472 * math.exp(-19.0 * t_star)
    )


def parametric(t_min, opening, b, q_td, growth):
    """Annex A parametric curve. Returns a dict with θ_g (°C, not below 20), Γ, t_max (h), θ_max and flags."""
    t = t_min / 60.0
    gamma = (opening / b) ** 2 / _B_REF**2
    t_lim = T_LIM_H[growth]
    t_vent = 0.2e-3 * q_td / opening
    fuel = t_lim >= t_vent
    t_max = max(t_vent, t_lim)
    if fuel:
        o_lim = 0.1e-3 * q_td / t_lim
        gamma_heat = (o_lim / b) ** 2 / _B_REF**2
        if opening > 0.04 and q_td < 75.0 and b < 1160.0:
            gamma_heat *= 1.0 + ((opening - 0.04) / 0.04) * ((q_td - 75.0) / 75.0) * ((1160.0 - b) / 1160.0)
    else:
        gamma_heat = gamma
    theta_max = _heating(t_max * gamma_heat)
    t_star_max = t_vent * gamma  # (A.12)
    x = t_lim * gamma / t_star_max if fuel else 1.0
    if t <= t_max:
        theta = _heating(t * gamma_heat)
        phase = "heating"
    else:
        ts = t * gamma
        if t_star_max <= 0.5:
            theta = theta_max - 625.0 * (ts - t_star_max * x)
        elif t_star_max < 2.0:
            theta = theta_max - 250.0 * (3.0 - t_star_max) * (ts - t_star_max * x)
        else:
            theta = theta_max - 250.0 * (ts - t_star_max * x)
        phase = "cooling"
    floored = theta < 20.0
    return {
        "theta": max(theta, 20.0),
        "gamma": gamma,
        "gamma_heat": gamma_heat,
        "t_max": t_max,
        "theta_max": theta_max,
        "fuel": fuel,
        "phase": phase,
        "floored": floored,
    }


def heat_flux(alpha_c, theta_g, theta_m, emissivity, phi):
    """(h_net,c, h_net,r) in W/m² with ε_f = 1 and θ_r = θ_g (fully engulfed member)."""
    conv = alpha_c * (theta_g - theta_m)
    rad = phi * emissivity * 1.0 * SIGMA * ((theta_g + 273.0) ** 4 - (theta_m + 273.0) ** 4)
    return conv, rad


def _formula(v, ctx):
    curve = v["curve"]
    t_min = v["time"]
    out = {}
    if curve == "parametric":
        missing = [n for n in ("opening_factor", "thermal_inertia", "fire_load_density") if v[n] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the parametric curve needs {', '.join(missing)}. No result is returned.",
                hint="Give O = A_v·√h_eq/A_t, b = √(ρcλ) of the enclosure and q_t,d related to A_t.",
            )
        p = parametric(t_min, v["opening_factor"], v["thermal_inertia"], v["fire_load_density"], v["fire_growth"])
        theta_g = p["theta"]
        out["opening_gamma"] = p["gamma"]
        out["max_temperature_time"] = p["t_max"] * 60.0
        out["max_temperature"] = p["theta_max"]
        ctx.warn(
            "fuel_controlled" if p["fuel"] else "ventilation_controlled",
            "The fire is fuel controlled: t_max = t_lim and the heating phase uses Γ_lim (A.2b)."
            if p["fuel"]
            else "The fire is ventilation controlled: t_max = 0.2×10⁻³·q_t,d/O.",
        )
        if p["phase"] == "cooling":
            ctx.warn("cooling_phase", "The time is after t_max: the cooling branch (A.11) is used.")
        if p["floored"]:
            ctx.warn(
                "ambient_reached",
                "The cooling branch has fallen below 20 °C; the gas temperature is held at 20 °C.",
            )
    else:
        theta_g = nominal(curve, t_min)
    alpha = ALPHA_C[curve]
    out["gas_temperature"] = theta_g
    out["convection_coefficient"] = alpha
    if v["surface_temperature"] is not None:
        conv, rad = heat_flux(
            alpha, theta_g, v["surface_temperature"], v["member_emissivity"], v["configuration_factor"]
        )
        out["convective_flux"] = conv
        out["radiative_flux"] = rad
        out["net_heat_flux"] = conv + rad
        if conv + rad < 0.0:
            ctx.warn("member_hotter", "The member is hotter than the gas: the net heat flux is negative (cooling).")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fire temperature-time curves (ISO 834 standard, external, hydrocarbon, parametric) and net heat flux "
        "(EN 1991-1-2)",
        version="1.0.0",
        summary=(
            "Gas temperature at a given time of fire exposure on the EN 1991-1-2 standard (ISO 834), external or "
            "hydrocarbon curve, or on the annex A parametric curve from the opening factor, thermal inertia of the "
            "enclosure and fire load density, with the convection coefficient and, when the member surface "
            "temperature is given, the net convective and radiative heat flux to the member."
        ),
        keywords=(
            "standard fire curve ISO 834",
            "hydrocarbon fire curve",
            "external fire curve",
            "parametric fire curve annex A",
            "net heat flux fire",
            "EN 1991-1-2",
            "欧标",
            "标准升温曲线",
            "碳氢升温曲线",
            "参数化火灾曲线",
            "火灾",
            "净热流",
        ),
        inputs=(
            Param(
                "curve",
                "standard (3.4), external (3.5), hydrocarbon (3.6) or parametric (annex A).",
                kind="choice",
                choices=("standard", "external", "hydrocarbon", "parametric"),
            ),
            Param("time", "Time from the start of the fire.", unit="min", symbol="t", hard_min=0.0),
            Param(
                "opening_factor",
                "Opening factor O = A_v·√h_eq/A_t (parametric curve).",
                unit="m**0.5",
                symbol="O",
                required=False,
                hard_min=0.02,
                hard_max=0.20,
            ),
            Param(
                "thermal_inertia",
                "b = √(ρcλ) of the enclosure boundary (parametric curve).",
                unit="J/(m**2*s**0.5*K)",
                symbol="b",
                required=False,
                hard_min=100.0,
                hard_max=2200.0,
            ),
            Param(
                "fire_load_density",
                "Design fire load density q_t,d related to the total enclosure area A_t (parametric curve).",
                unit="MJ/m**2",
                symbol="q_t,d",
                required=False,
                hard_min=50.0,
                hard_max=1000.0,
            ),
            Param(
                "fire_growth",
                "Fire growth rate for t_lim (parametric curve): slow 25 min, medium 20 min, fast 15 min.",
                kind="choice",
                choices=("slow", "medium", "fast"),
                default="medium",
                default_reason="medium growth, t_lim = 20 min (EN 1991-1-2 annex A (10))",
            ),
            Param(
                "surface_temperature",
                "Member surface temperature θ_m, for the net heat flux.",
                unit="degC",
                symbol="θ_m",
                required=False,
                hard_min=0.0,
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
        ),
        outputs=(
            Output("gas_temperature", "Gas temperature θ_g.", "degC", "θ_g"),
            Output("convection_coefficient", "Coefficient of heat transfer by convection α_c.", "W/(m**2*K)", "α_c"),
            Output("net_heat_flux", "Net heat flux h_net = h_net,c + h_net,r.", "W/m**2", "h_net"),
            Output("convective_flux", "h_net,c = α_c(θ_g − θ_m).", "W/m**2", "h_net,c", intermediate=True),
            Output(
                "radiative_flux",
                "h_net,r = Φ·ε_m·ε_f·σ[(θ_r + 273)⁴ − (θ_m + 273)⁴].",
                "W/m**2",
                "h_net,r",
                intermediate=True,
            ),
            Output("opening_gamma", "Γ = (O/b)²/(0.04/1160)².", "1", "Γ", intermediate=True),
            Output(
                "max_temperature_time", "t_max, time of the peak gas temperature.", "min", "t_max", intermediate=True
            ),
            Output(
                "max_temperature",
                "θ_max, peak gas temperature of the parametric curve.",
                "degC",
                "θ_max",
                intermediate=True,
            ),
        ),
        formulas=(
            "standard: θ_g = 20 + 345·log10(8t + 1),   α_c = 25 W/m²K   (t in min)",
            "external: θ_g = 660(1 − 0.687e^(−0.32t) − 0.313e^(−3.8t)) + 20,   α_c = 25 W/m²K",
            "hydrocarbon: θ_g = 1080(1 − 0.325e^(−0.167t) − 0.675e^(−2.5t)) + 20,   α_c = 50 W/m²K",
            "heating: θ_g = 20 + 1325(1 − 0.324e^(−0.2t*) − 0.204e^(−1.7t*) − 0.472e^(−19t*))",
            "t* = t·Γ,   Γ = (O/b)²/(0.04/1160)²   (t in h)",
            "t_max = max(0.2×10⁻³·q_t,d/O; t_lim);   if t_max = t_lim: t* = t·Γ_lim",
            "Γ_lim = (O_lim/b)²/(0.04/1160)²,   O_lim = 0.1×10⁻³·q_t,d/t_lim",
            "Γ_lim × k   if O > 0.04, q_t,d < 75 and b < 1160",
            "k = 1 + (O/0.04 − 1)(q_t,d/75 − 1)(1 − b/1160)",
            "cooling: θ_g = θ_max − 625(t* − t*_max·x)   for t*_max ≤ 0.5",
            "θ_g = θ_max − 250(3 − t*_max)(t* − t*_max·x)   for 0.5 < t*_max < 2",
            "θ_g = θ_max − 250(t* − t*_max·x)   for t*_max ≥ 2",
            "t*_max = (0.2×10⁻³·q_t,d/O)·Γ;   x = 1 if t_max > t_lim, else x = t_lim·Γ/t*_max",
            "h_net = α_c(θ_g − θ_m) + Φ·ε_m·ε_f·σ[(θ_r + 273)⁴ − (θ_m + 273)⁴],   σ = 5.67×10⁻⁸",
        ),
        assumptions=(
            "The member is fully engulfed: θ_r = θ_g (EN 1991-1-2 3.1 (8)); ε_f = 1.0 (EN 1993-1-2 4.2.5.1 (3)).",
            "Parametric curve: α_c = 35 W/m²K, the value for simple fire models (3.3.1.1 (3)); θ_max is A.1 at t_max "
            "with the Γ of the heating phase (Γ_lim when the fire is fuel controlled).",
            "Parametric cooling branch: once it falls below 20 °C the gas temperature is held at 20 °C (annex A does "
            "not say; this is an assumption of this calculation).",
        ),
        limitations=(
            "Annex A applies to compartments up to 500 m² floor area, without roof openings and at most 4 m high, "
            "with the fire load completely burnt out; mainly cellulosic fire loads when q_f,d does not consider the "
            "combustion behaviour. These are not checked.",
            "b is one value: layered boundaries (A.3, A.4) and different walls, ceiling and floor (A.5) must be "
            "combined by the user beforehand. q_t,d = q_f,d·A_f/A_t must be calculated from annex E.",
            "Localised fires, zone models, external members (annex B) and the unexposed side of separating members "
            "are not covered.",
        ),
        sources=(EN, EN12),
        formula=_formula,
    )
)
