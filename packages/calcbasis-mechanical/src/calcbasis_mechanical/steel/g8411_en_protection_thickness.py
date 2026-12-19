"""mechanical/G-8411 — required fire protection thickness for a critical temperature, by EN 1993-1-2 4.2.5.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g8404_en_protected_steel_heating import heat_up

CALC_ID = "mechanical/G-8411"
D_MIN = 0.1e-3
D_MAX = 200e-3

EN = Source(
    title="EN 1993-1-2:2005, Eurocode 3: Design of steel structures, Part 1-2: Structural fire design",
    publisher="CEN",
    license_status="method_cited",
    section="4.2.5.2 (1) to (4), equation (4.27)",
    note="The steel temperature for each trial thickness is found with (4.27) as in mechanical/G-8404 (Δt ≤ 30 s). "
    "Checked against the public copy (PDF page 42) on 2026-12-19.",
)
OWN = Source(
    title="Inverse use of EN 1993-1-2 (4.27) by bisection (procedure of this calculation)",
    license_status="own_derivation",
    section="Thickness search",
    note="The thickness d_p is found by bisection between 0.1 mm and 200 mm so that the steel temperature at the "
    "required fire resistance time equals the critical temperature, within 0.01 mm. This search is a procedure of "
    "this calculation, not a rule of the standard.",
)


def _temp(v, d):
    return heat_up(
        v["curve"],
        v["section_factor"],
        d,
        v["protection_conductivity"],
        v["protection_specific_heat"],
        v["protection_density"],
        v["required_time"],
        v["time_step"],
        20.0,
    )[0]


def required_thickness(v):
    """Thickness in m giving θ_a(t_req) = θ_a,cr; None if 200 mm is not enough; D_MIN if 0.1 mm already suffices."""
    crit = v["critical_temperature"]
    if _temp(v, D_MIN) <= crit:
        return D_MIN
    if _temp(v, D_MAX) > crit:
        return None
    lo, hi = D_MIN, D_MAX
    while hi - lo > 1e-5:
        mid = 0.5 * (lo + hi)
        if _temp(v, mid) > crit:
            lo = mid
        else:
            hi = mid
    return hi


def _formula(v, ctx):
    d = required_thickness(v)
    if d is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: even 200 mm of this material keeps the steel below {v['critical_temperature']:g} °C for less "
            f"than {v['required_time']:g} min. No result is returned.",
            hint="Use a material with lower λ_p, a smaller A_p/V, a shorter time or a higher critical temperature.",
        )
    if d == D_MIN:
        ctx.warn(
            "no_protection_needed",
            "0.1 mm of protection already keeps the steel at or below the critical temperature; check the member "
            "unprotected with mechanical/G-8403.",
        )
    temp = _temp(v, d)
    return {
        "required_thickness": d * 1000.0,
        "steel_temperature": temp,
        "protection_parameter": v["protection_conductivity"] * v["section_factor"] / d,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Required fire protection thickness for a fire resistance time and critical temperature "
        "(EN 1993-1-2 4.2.5.2)",
        version="1.0.0",
        summary=(
            "Thickness of a fire protection material that keeps an insulated steel member at or below its critical "
            "temperature for the required fire resistance time on the standard, external or hydrocarbon curve, found "
            "by bisection on the step-by-step equation (4.27) of EN 1993-1-2 4.2.5.2."
        ),
        keywords=(
            "required fire protection thickness",
            "insulation thickness steel fire resistance",
            "fire board thickness for R60 R90",
            "EN 1993-1-2 4.2.5.2 inverse",
            "欧标",
            "防火保护层厚度",
            "所需防火保护厚度反算",
            "防火涂料厚度",
            "耐火时间",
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
                "required_time",
                "Required fire resistance time t_fi,requ.",
                unit="min",
                symbol="t_fi,requ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "critical_temperature",
                "Critical steel temperature θ_a,cr (see mechanical/G-8407).",
                unit="degC",
                symbol="θ_a,cr",
                hard_min=20.0,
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
        ),
        outputs=(
            Output("required_thickness", "Required protection thickness d_p.", "mm", "d_p"),
            Output(
                "steel_temperature",
                "Steel temperature at t_fi,requ with the thickness found.",
                "degC",
                "θ_a",
                intermediate=True,
            ),
            Output(
                "protection_parameter",
                "λ_p·(A_p/V)/d_p with the thickness found.",
                "W/(m**3*K)",
                "λ_p(A_p/V)/d_p",
                intermediate=True,
            ),
        ),
        formulas=(
            "find d_p with θ_a(t_fi,requ; d_p) = θ_a,cr   (bisection, 0.1 ≤ d_p ≤ 200 mm, to 0.01 mm)",
            "Δθ_a,t = λ_p(A_p/V)(θ_g,t − θ_a,t)/[d_p·c_a·ρ_a(1 + φ/3)]·Δt − (e^(φ/10) − 1)Δθ_g,t",
            "φ = (c_p·ρ_p)/(c_a·ρ_a)·d_p·A_p/V,   Δθ_a,t ≥ 0 if Δθ_g,t > 0,   Δt ≤ 30 s",
        ),
        assumptions=(
            "The steel temperature at the required time falls as d_p grows, so the bisection finds the single d_p "
            "at which it equals θ_a,cr. The result is rounded up to within 0.01 mm.",
            "The steel starts at 20 °C; λ_p, c_p and ρ_p are constant inputs from EN 13381 assessment.",
        ),
        limitations=(
            "Products assessed by design tables or flow charts (4.2.5.2 (6), ENV 13381-4), including most "
            "intumescent coatings, must use the manufacturer's assessed data, not this calculation.",
            "No moisture delay at 100 °C; nominal curves only.",
            "The thickness is the theoretical minimum: product minimum thicknesses and application tolerances are "
            "not applied.",
        ),
        sources=(EN, OWN),
        formula=_formula,
    )
)
