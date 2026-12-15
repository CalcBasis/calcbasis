"""mechanical/P-429 — void fraction and slip ratio of a gas-liquid flow."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p423_homogeneous_two_phase import GAS_DENSITY, LIQUID_DENSITY

CALC_ID = "mechanical/P-429"

SLIP_MODELS = Source(
    title="Slip-ratio void fraction models: homogeneous, Zivi (1964), Chisholm (1973), Smith (1969)",
    license_status="method_cited",
    note="All four have the form α = 1/(1 + ((1 − x)/x)·(ρ_g/ρ_l)·S) and differ in the slip ratio S: 1 for "
    "homogeneous flow; (ρ_l/ρ_g)^(1/3) for Zivi's minimum-entropy-production annular flow; "
    "√(1 − x·(1 − ρ_l/ρ_g)) for Chisholm; and K + (1 − K)·√((ρ_l/ρ_g + K·X)/(1 + K·X)) with X = (1 − x)/x and "
    "K = 0.4 for Smith. The original papers were not read; the expressions were compared with the fluids "
    "library (MIT licence), functions homogeneous, Zivi, Chisholm_voidage and Smith, and agree to rounding.",
    url="https://github.com/CalebBell/fluids",
)

METHODS = ("homogeneous", "zivi", "chisholm", "smith")
SMITH_K = 0.4


def slip_ratio(method: str, x: float, rho_l: float, rho_g: float) -> float:
    """Slip ratio S = v_g/v_l of the chosen model."""
    ratio = rho_l / rho_g
    if method == "homogeneous":
        return 1.0
    if method == "zivi":
        return ratio ** (1.0 / 3.0)
    if method == "chisholm":
        return math.sqrt(1.0 - x * (1.0 - ratio))
    big_x = (1.0 - x) / x
    return SMITH_K + (1.0 - SMITH_K) * math.sqrt((ratio + SMITH_K * big_x) / (1.0 + SMITH_K * big_x))


def void_fraction(x: float, rho_l: float, rho_g: float, slip: float) -> float:
    return 1.0 / (1.0 + (1.0 - x) / x * (rho_g / rho_l) * slip)


def _formula(v, ctx):
    x = v["quality"]
    rho_l, rho_g = v["liquid_density"], v["gas_density"]
    if rho_g >= rho_l:
        raise CalcError(
            "invalid_value",
            "The gas density must be lower than the liquid density.",
            hint="Check that the two densities are not swapped.",
        )
    slip = slip_ratio(v["method"], x, rho_l, rho_g)
    alpha = void_fraction(x, rho_l, rho_g, slip)
    alpha_h = void_fraction(x, rho_l, rho_g, 1.0)
    if rho_l / rho_g < 10.0:
        ctx.warn(
            "near_critical_densities",
            "The phase densities are within a factor of 10 of each other (high reduced pressure). The slip "
            "models were built on low-pressure data; the homogeneous value is then usually the better guide.",
        )
    return {
        "void_fraction": alpha,
        "liquid_holdup": 1.0 - alpha,
        "slip_ratio": slip,
        "mixture_density": alpha * rho_g + (1.0 - alpha) * rho_l,
        "homogeneous_void_fraction": alpha_h,
        "homogeneous_density": alpha_h * rho_g + (1.0 - alpha_h) * rho_l,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Void fraction and slip ratio",
        version="1.0.0",
        summary=(
            "Void fraction (gas share of the pipe cross-section), liquid holdup and in-situ mixture density of "
            "a gas-liquid flow from the quality and the phase densities, with the slip ratio of the homogeneous, "
            "Zivi, Chisholm or Smith model. The homogeneous values are given alongside for comparison."
        ),
        keywords=(
            "void fraction",
            "slip ratio",
            "liquid holdup",
            "two-phase mixture density",
            "Zivi Chisholm Smith",
            "空隙率",
            "截面含气率",
            "滑移比",
            "持液率",
        ),
        inputs=(
            Param(
                "quality",
                "Mass fraction of gas or vapour in the total flow, between 0 and 1 (exclusive).",
                symbol="x",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.999999,
            ),
            LIQUID_DENSITY,
            GAS_DENSITY,
            Param(
                "method",
                "Slip model: homogeneous (no slip), zivi, chisholm or smith. No default: the void fraction, and "
                "with it the static head of a vertical line, differs noticeably between them.",
                kind="choice",
                choices=METHODS,
            ),
        ),
        outputs=(
            Output("void_fraction", "Share of the cross-section occupied by gas.", "1", "α"),
            Output("liquid_holdup", "Share of the cross-section occupied by liquid, 1 − α.", "1", "H_l"),
            Output("slip_ratio", "Gas velocity divided by liquid velocity.", "1", "S"),
            Output("mixture_density", "In-situ density α·ρ_g + (1 − α)·ρ_l, for static head.", "kg/m**3", "ρ_m"),
            Output("homogeneous_void_fraction", "Void fraction with no slip.", "1", "α_h", intermediate=True),
            Output(
                "homogeneous_density",
                "No-slip mixture density, as used in mechanical/P-423.",
                "kg/m**3",
                "ρ_h",
                intermediate=True,
            ),
        ),
        formulas=(
            "α = 1/(1 + ((1 − x)/x)·(ρ_g/ρ_l)·S)",
            "S = 1 (homogeneous); S = (ρ_l/ρ_g)^(1/3) (Zivi)",
            "S = √(1 − x·(1 − ρ_l/ρ_g)) (Chisholm)",
            "S = K + (1 − K)·√((ρ_l/ρ_g + K·X)/(1 + K·X)), X = (1 − x)/x, K = 0.4 (Smith)",
            "ρ_m = α·ρ_g + (1 − α)·ρ_l, H_l = 1 − α",
        ),
        assumptions=(
            "Steady one-dimensional flow with each phase at one mean velocity.",
            "The slip ratio depends only on quality and density ratio, not on mass flux, diameter, "
            "inclination or flow regime.",
        ),
        limitations=(
            "Slip-ratio models suit annular and dispersed flow in horizontal or upward lines at moderate to "
            "high mass flux. They do not represent bubbly or slug flow at low velocity, downward flow, or "
            "stratified flow, where drift-flux or regime-specific methods are needed; no drift-flux model is "
            "included here.",
            "Zivi's slip ratio is independent of quality and overstates slip at low quality.",
            "Quality is the flowing mass fraction at this point; with flashing or condensation it changes "
            "along the line.",
        ),
        sources=(SLIP_MODELS,),
        related=("mechanical/P-423", "mechanical/P-424", "mechanical/P-431"),
        formula=_formula,
    )
)
