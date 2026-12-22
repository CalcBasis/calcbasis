"""mechanical/V-9309 — falling-film evaporation: film coefficient (Chun-Seban) and minimum wetting rate."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9309"
G = 9.80665

CHUN_SEBAN = Source(
    title="Chun, K. R. and Seban, R. A., Heat transfer to evaporating liquid films, Journal of Heat Transfer 93 "
    "(1971); Nusselt film theory",
    license_status="public_domain_theory",
    note="With Re = 4Γ/μ and h* = h·(ν²/g)^(1/3)/k: smooth laminar film h* = 1.10·Re^(-1/3) (Nusselt); wavy-laminar "
    "h* = 0.822·Re^(-0.22); turbulent h* = 0.0038·Re^0.4·Pr^0.65; transition to turbulent at Re = "
    "5800·Pr^(-1.06). The paper was not read. The turbulent expression and the definition of Re were checked "
    "against the quotation in Shmerler and Mudawar (1988, Purdue public copy); the wavy-laminar constants and "
    "the transition were found on 2026-12-22 quoted in a public paper from Chalmers University of Technology, "
    "and they are mutually consistent: the two expressions cross at Re = 5838·Pr^(-1.05).",
)
WETTING = Source(
    title="Hartley, D. E. and Murgatroyd, W., Criteria for the break-up of thin liquid layers flowing "
    "isothermally over solid surfaces, Int. J. Heat Mass Transfer 7 (1964)",
    license_status="public_domain_theory",
    note="Force-balance criterion for a stable dry patch: Γ_min = 1.69·(μ·ρ/g)^(1/5)·[σ·(1 - cos θ)]^(3/5). The "
    "paper was not read; on 2026-12-22 the formula was read as equation (1) of Simon and Hsu, Effect of "
    "contact angle hysteresis on moving liquid film integrity (NASA technical memorandum, NTRS 19720019641), "
    "who add that experiments do not always confirm it. Evaporation thins the film down the tube, so the "
    "criterion is applied at the bottom, where the flow is smallest.",
)


def film_number(reynolds: float, prandtl: float) -> tuple[float, str]:
    """Dimensionless coefficient h* and the regime."""
    if reynolds >= 5800.0 * prandtl**-1.06:
        return 0.0038 * reynolds**0.4 * prandtl**0.65, "turbulent"
    return 0.822 * reynolds**-0.22, "wavy_laminar"


def _formula(v, ctx):
    d = v["tube_id"] / 1000.0
    perimeter = v["tube_count"] * math.pi * d
    rho, mu, k = v["density"], v["viscosity"], v["conductivity"]
    prandtl = v["specific_heat"] * mu / k
    gamma = v["mass_flow"] / perimeter
    reynolds = 4.0 * gamma / mu
    if reynolds < 30.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: film Reynolds number {reynolds:.1f} is below 30, where the film is smooth and usually "
            "does not wet the tube.",
            hint="Raise the feed per tube or use fewer tubes.",
        )
    length_scale = ((mu / rho) ** 2 / G) ** (1.0 / 3.0)
    number, regime = film_number(reynolds, prandtl)
    out = {
        "film_coefficient": number * k / length_scale,
        "wetting_rate": gamma,
        "film_reynolds": reynolds,
        "prandtl_number": prandtl,
        "transition_reynolds": 5800.0 * prandtl**-1.06,
        "nusselt_film_coefficient": 1.10 * reynolds ** (-1.0 / 3.0) * k / length_scale,
    }
    ctx.warn("film_regime", f"Film regime: {regime.replace('_', ' ')} (Re = {reynolds:.0f}).")
    evaporated = v["evaporated_fraction"]
    bottom = gamma * (1.0 - evaporated)
    out["bottom_wetting_rate"] = bottom
    sigma, angle = v["surface_tension"], v["contact_angle"]
    if (sigma is None) != (angle is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the minimum wetting rate needs the surface tension and the contact angle together.",
            hint="Give both, or leave both out.",
        )
    if sigma is not None:
        minimum = 1.69 * (mu * rho / G) ** 0.2 * (sigma * (1.0 - math.cos(math.radians(angle)))) ** 0.6
        out["minimum_wetting_rate"] = minimum
        out["wetting_ratio"] = bottom / minimum
        if bottom < minimum * (1.0 - 1.0e-9):
            ctx.warn(
                "film_breakdown",
                f"The film at the bottom carries {bottom:.4f} kg/(m·s), below the minimum wetting rate of "
                f"{minimum:.4f} kg/(m·s): dry patches and fouling are likely.",
            )
    return out


def _positive(name: str, text: str, unit: str, symbol: str, **kw) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Falling-film evaporation: film coefficient and minimum wetting rate",
        version="1.0.0",
        summary=(
            "Film-side heat transfer coefficient of an evaporating falling film inside vertical tubes by the "
            "Chun-Seban correlations, with the wetting rate per unit perimeter and the Hartley-Murgatroyd "
            "minimum wetting rate at the bottom of the tubes."
        ),
        keywords=(
            "falling film evaporator",
            "Chun-Seban",
            "minimum wetting rate",
            "film Reynolds number",
            "film coefficient",
            "降膜蒸发",
            "最小润湿率",
            "降膜蒸发器",
        ),
        inputs=(
            _positive("mass_flow", "Liquid fed to the top of the tubes.", "kg/s", "m"),
            Param("tube_count", "Number of tubes.", unit="1", symbol="N", whole=True, hard_min=1.0),
            _positive("tube_id", "Tube inside diameter.", "mm", "d_i"),
            _positive("density", "Liquid density.", "kg/m**3", "ρ"),
            _positive("viscosity", "Liquid dynamic viscosity.", "Pa*s", "μ"),
            _positive("conductivity", "Liquid thermal conductivity.", "W/(m*K)", "k"),
            _positive("specific_heat", "Liquid specific heat.", "J/(kg*K)", "c_p"),
            Param(
                "evaporated_fraction",
                "Fraction of the feed evaporated by the bottom of the tubes.",
                unit="1",
                symbol="x",
                default=0.0,
                default_reason="no evaporation counted; enter the fraction to check wetting at the bottom",
                hard_min=0.0,
                hard_max=0.99,
            ),
            _positive("surface_tension", "Surface tension (optional).", "N/m", "σ", required=False),
            Param(
                "contact_angle",
                "Contact angle of the liquid on the tube wall (optional).",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=180.0,
            ),
        ),
        outputs=(
            Output("film_coefficient", "Film-side heat transfer coefficient.", "W/(m**2*K)", "h"),
            Output("wetting_rate", "Feed per unit tube perimeter at the top.", "kg/(m*s)", "Γ"),
            Output("film_reynolds", "Film Reynolds number at the top.", "1", "Re"),
            Output("wetting_ratio", "Bottom wetting rate over the minimum.", "1", "Γ_b/Γ_min"),
            Output("minimum_wetting_rate", "Minimum wetting rate.", "kg/(m*s)", "Γ_min"),
            Output("bottom_wetting_rate", "Wetting rate at the bottom.", "kg/(m*s)", "Γ_b"),
            Output("prandtl_number", "Liquid Prandtl number.", "1", "Pr", intermediate=True),
            Output(
                "transition_reynolds", "Reynolds number of transition to turbulent.", "1", "Re_t", intermediate=True
            ),
            Output(
                "nusselt_film_coefficient",
                "Smooth laminar film (Nusselt) for comparison.",
                "W/(m**2*K)",
                "h_Nu",
                intermediate=True,
            ),
        ),
        formulas=(
            "Γ = m/(N·π·d_i), Re = 4·Γ/μ, Pr = c_p·μ/k",
            "h = 0.822·Re^(-0.22)·k·(g/ν²)^(1/3) for Re < 5800·Pr^(-1.06)",
            "h = 0.0038·Re^0.4·Pr^0.65·k·(g/ν²)^(1/3) above",
            "Γ_min = 1.69·(μ·ρ/g)^(1/5)·[σ·(1 - cos θ)]^(3/5)",
        ),
        assumptions=(
            "Evaporation takes place at the film surface without nucleate boiling; vapour shear is negligible.",
            "The liquid is spread evenly over all tubes.",
            "Properties are those of the liquid at saturation.",
        ),
        limitations=(
            "The coefficient is evaluated at the top-of-tube flow; for large evaporated fractions evaluate "
            "sections separately.",
            "The correlations were fitted to water on a vertical tube (Re up to about 21 000, Pr 1.8 to 5.7); "
            "viscous products fall outside.",
            "The contact angle depends strongly on the surface condition; vendors often use fixed minimum "
            "wetting rates from experience instead.",
        ),
        sources=(CHUN_SEBAN, WETTING),
        related=("mechanical/V-9301", "mechanical/V-9304", "mechanical/V-9008"),
        formula=_formula,
    )
)
