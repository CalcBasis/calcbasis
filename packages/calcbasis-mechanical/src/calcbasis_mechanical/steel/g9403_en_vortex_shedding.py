"""mechanical/G-9403 — vortex shedding of a cantilevered circular cylinder, EN 1991-1-4 Annex E approach 1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9403"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
ST = 0.18  # Table E.1, circular cylinder, all Re
NU_AIR = 15e-6  # m²/s, E.1.3.4
K_CANTILEVER = 0.13  # Table E.5, row 1

EN_ANNEX_E = Source(
    title="EN 1991-1-4:2005+A1:2010 Eurocode 1 — Actions on structures, part 1-4: Wind actions, Annex E",
    publisher="CEN",
    license_status="method_cited",
    section="E.1.2, E.1.3.1 to E.1.3.4, E.1.4, E.1.5.2.1 to E.1.5.2.6; Tables E.1, E.3, E.4, E.5; Figure E.2",
    note="v_crit = b·n/St (E.2), St = 0.18 for circular cylinders (Table E.1); Sc = 2δ_s·m_e/(ρ·b²) (E.4), ρ = "
    "1.25 kg/m³ recommended; Re = b·v_crit/ν, ν ≈ 15·10⁻⁶ m²/s (E.5); y_F,max/b = K·K_w·c_lat/(St²·Sc) (E.7); "
    "c_lat = c_lat,0 for v_crit/v_m ≤ 0.83, (3 − 2.4·v_crit/v_m)·c_lat,0 up to 1.25, 0 beyond (Table E.3); "
    "L_j/b = 6, 4.8 + 12·y_F/b, 12 for y_F/b < 0.1, 0.1 to 0.6, > 0.6 (Table E.4); cantilever: K_w = 3·(L_j/b)/λ·"
    "[1 − (L_j/b)/λ + (1/3)((L_j/b)/λ)²] ≤ 0.6, K = 0.13, λ = ℓ/b (Table E.5); F_w = m·(2πn)²·y_F,max (E.6); "
    "N = 2·T·n·ε_0·(v_crit/v_0)²·exp(−(v_crit/v_0)²), T = 3.2·10⁷ s per year, ε_0 = 0.3, v_0 = 0.2·v_m, N ≥ 10⁴ "
    "recommended (E.10). Investigate when ℓ/b > 6 (E.1.2(1)); not needed when v_crit > 1.25·v_m (E.1). Read from the "
    "standard's page images on 2026-12-20.",
)
FIG_E2 = Source(
    title="EN 1991-1-4 Figure E.2, read off the graph",
    publisher="CEN",
    license_status="own_derivation",
    note="c_lat,0 for circular cylinders read from the figure: 0.7 up to Re = 3·10⁵, falling to 0.2 at 5·10⁵, 0.2 up "
    "to 5·10⁶, rising to 0.3 at 10⁷ and 0.3 beyond; straight lines on the logarithmic Re axis between these points. "
    "The break points are a reading of the graph, not values printed in the standard.",
)
_FIG = ((3e5, 0.7), (5e5, 0.2), (5e6, 0.2), (1e7, 0.3))


def basic_lateral_coefficient(re: float) -> float:
    """c_lat,0 of a circular cylinder from Figure E.2 (log-linear between read points)."""
    if re <= _FIG[0][0]:
        return _FIG[0][1]
    for (r1, c1), (r2, c2) in zip(_FIG, _FIG[1:], strict=False):
        if re <= r2:
            return c1 + (c2 - c1) * math.log10(re / r1) / math.log10(r2 / r1)
    return _FIG[-1][1]


def lateral_coefficient(c0: float, ratio: float) -> float:
    """Table E.3: c_lat from c_lat,0 and v_crit/v_m."""
    if ratio <= 0.83:
        return c0
    if ratio < 1.25:
        return (3.0 - 2.4 * ratio) * c0
    return 0.0


def correlation_length(yb: float) -> float:
    """Table E.4: L_j/b from y_F/b."""
    if yb < 0.1:
        return 6.0
    if yb <= 0.6:
        return 4.8 + 12.0 * yb
    return 12.0


def cantilever_kw(lj_b: float, lam: float) -> float:
    """Table E.5 row 1, K_w ≤ 0.6."""
    x = min(lj_b, lam) / lam
    return min(3.0 * x * (1.0 - x + x * x / 3.0), 0.6)


def _formula(v, ctx):
    b, h, n, me = v["diameter"], v["height"], v["natural_frequency"], v["equivalent_mass"]
    ds, vm, rho = v["log_decrement"], v["mean_wind_velocity"], v["air_density"]
    lam = h / b
    if lam <= 6.0:
        ctx.warn("short_cylinder", f"ℓ/b = {lam:.1f} is not above 6: E.1.2(1) does not ask for a vortex check.")
    vcrit = b * n / ST
    sc = 2.0 * ds * me / (rho * b * b)
    re = b * vcrit / NU_AIR
    c0 = basic_lateral_coefficient(re)
    ratio = vcrit / vm
    clat = lateral_coefficient(c0, ratio)
    yb, lj, kw = 0.0, 6.0, cantilever_kw(6.0, lam)
    for _ in range(100):
        lj = correlation_length(yb)
        kw = cantilever_kw(lj, lam)
        new = K_CANTILEVER * kw * clat / (ST**2 * sc)
        if abs(new - yb) < 1e-12:
            break
        yb = new
    else:
        raise CalcError("out_of_scope", "The amplitude iteration on the correlation length did not converge.",
                        hint="Check the Scruton number; very low damping gives lock-in amplitudes outside E.7.")  # fmt: skip
    y = yb * b
    out = {
        "critical_velocity": vcrit,
        "velocity_ratio": ratio,
        "scruton_number": sc,
        "reynolds_number": re,
        "basic_lateral_coefficient": c0,
        "lateral_coefficient": clat,
        "correlation_length_ratio": lj,
        "correlation_factor": kw,
        "amplitude": y * 1e3,
        "amplitude_ratio": yb,
        "inertia_force": me * (2.0 * math.pi * n) ** 2 * y * 1e-3,
        "check_needed": 1.0 if vcrit <= 1.25 * vm else 0.0,
    }
    if vcrit > 1.25 * vm:
        ctx.warn("no_check_needed", f"v_crit = {vcrit:.1f} m/s exceeds 1.25·v_m = {1.25 * vm:.1f} m/s: (E.1) says the "
                 "vortex effect need not be investigated.")  # fmt: skip
    if v["design_life"] is not None:
        t = 3.2e7 * v["design_life"]
        v0 = 0.2 * vm
        cycles = 2.0 * t * n * v["bandwidth_factor"] * (vcrit / v0) ** 2 * math.exp(-((vcrit / v0) ** 2))
        out["load_cycles"] = max(cycles, 1e4)
        out["load_cycles_formula"] = cycles
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vortex shedding of a circular chimney, mast or pole (EN 1991-1-4 Annex E)",
        version="1.0.0",
        summary=(
            "Critical wind velocity, Scruton number and cross-wind amplitude of a cantilevered circular cylinder "
            "vibrating in its first mode by approach 1 of EN 1991-1-4 Annex E, with the inertia force at the top "
            "and, if a design life is given, the number of load cycles for fatigue."
        ),
        keywords=(
            "vortex shedding",
            "vortex induced vibration",
            "critical wind velocity",
            "Scruton number",
            "chimney cross-wind amplitude",
            "EN 1991-1-4 Annex E",
            "涡激振动",
            "涡振 临界风速",
            "烟囱 横风向振动",
            "斯特劳哈尔数",
        ),
        inputs=(
            Param(
                "diameter",
                "Outer diameter b at the top region where vortex shedding occurs.",
                unit="m",
                symbol="b",
                **_POS,
            ),
            Param("height", "Height ℓ of the cantilever.", unit="m", symbol="ℓ", **_POS),
            Param("natural_frequency", "First cross-wind natural frequency.", unit="Hz", symbol="n", **_POS),
            Param(
                "equivalent_mass",
                "Equivalent mass per unit length m_e (F.4: mass over the top third for a chimney).",
                unit="kg/m",
                symbol="m_e",
                **_POS,
            ),
            Param(
                "log_decrement",
                "Structural damping as logarithmic decrement δ_s (Table F.2).",
                unit="1",
                symbol="δ_s",
                **_POS,
            ),
            Param(
                "mean_wind_velocity",
                "Characteristic 10-minute mean wind velocity v_m at the top region.",
                unit="m/s",
                symbol="v_m",
                **_POS,
            ),
            Param(
                "air_density",
                "Air density.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1.25,
                default_reason="EN 1991-1-4 E.1.3.3 Note, recommended value.",
                **_POS,
            ),
            Param(
                "design_life",
                "Design life for the number of load cycles; leave empty to skip.",
                unit="1",
                symbol="years",
                required=False,
                **_POS,
            ),
            Param(
                "bandwidth_factor",
                "Bandwidth factor ε_0.",
                unit="1",
                symbol="ε_0",
                required=False,
                default=0.3,
                default_reason="E.1.5.2.6 Note 3.",
                hard_min=0.1,
                hard_max=0.3,
            ),
        ),  # fmt: skip
        outputs=(
            Output("critical_velocity", "Critical wind velocity.", "m/s", "v_crit"),
            Output("amplitude", "Largest cross-wind displacement at the top.", "mm", "y_F,max"),
            Output("inertia_force", "Cross-wind inertia force per unit length at the top.", "kN/m", "F_w"),
            Output("check_needed", "1 when v_crit ≤ 1.25·v_m (vortex check needed), else 0.", "1", "check"),
            Output("load_cycles", "Number of load cycles, not less than 10⁴.", "1", "N"),
            Output("scruton_number", "Scruton number.", "1", "Sc", intermediate=True),
            Output("reynolds_number", "Reynolds number at v_crit.", "1", "Re", intermediate=True),
            Output("velocity_ratio", "v_crit/v_m.", "1", "v_crit/v_m", intermediate=True),
            Output("basic_lateral_coefficient", "c_lat,0 from Figure E.2.", "1", "c_lat,0", intermediate=True),
            Output("lateral_coefficient", "c_lat from Table E.3.", "1", "c_lat", intermediate=True),
            Output("correlation_length_ratio", "L_j/b from Table E.4.", "1", "L_j/b", intermediate=True),
            Output("correlation_factor", "K_w.", "1", "K_w", intermediate=True),
            Output("amplitude_ratio", "y_F,max/b.", "1", "y_F/b", intermediate=True),
            Output("load_cycles_formula", "N from (E.10) before the 10⁴ floor.", "1", "N_E.10", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "v_crit = b·n/St,   St = 0.18",
            "Sc = 2δ_s·m_e/(ρ·b²),   Re = b·v_crit/ν",
            "y_F,max/b = K·K_w·c_lat/(St²·Sc),   K = 0.13",
            "K_w = 3(L_j/b)/λ·[1 − (L_j/b)/λ + ((L_j/b)/λ)²/3] ≤ 0.6",
            "F_w = m_e·(2πn)²·y_F,max",
            "N = 2T·n·ε_0·(v_crit/v_0)²·exp(−(v_crit/v_0)²)",
        ),
        assumptions=(
            "Single cantilevered circular cylinder vibrating in its first mode; correlation length at the top; "
            "v_0 = 0.2·v_m.",
        ),
        limitations=(
            "Approach 2 (E.1.5.3), grouped or in-line cylinders, ovalling, galloping and the GB 50009 method are "
            "not covered.",
        ),
        sources=(EN_ANNEX_E, FIG_E2),
        related=("mechanical/G-9505",),
        formula=_formula,
    )
)
