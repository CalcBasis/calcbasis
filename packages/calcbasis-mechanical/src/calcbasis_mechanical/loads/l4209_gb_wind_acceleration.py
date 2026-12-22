"""mechanical/L-4209 — wind-induced acceleration of tall buildings, GB 50009-2012 appendix J."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_wind_sources import gb50009
from .l4003_gb_height_factor import TERRAIN, height_factor
from .l4201_gb_along_wind_factor import KW
from .l4203_gb_gust_factor import TURBULENCE

CALC_ID = "mechanical/L-4209"
ACROSS = ("cross_wind_spectrum", "cross_wind_mode_shape", "cross_wind_damping")


def resonance_factor(x1: float, damping: float) -> float:
    """R of expression (8.4.4-1); 0 to 2.5 % below η_a of Table J.1.2."""
    return math.sqrt(math.pi / (6.0 * damping) * x1**2 / (1.0 + x1**2) ** (4.0 / 3.0))


def _formula(v, ctx):
    rough, wr, b, m, g = (
        v["terrain_roughness"],
        v["wind_pressure"],
        v["width"],
        v["mass_per_height"],
        v["peak_factor"],
    )
    if v["height"] > v["total_height"] * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the height z is above the total height H.", hint="z runs from 0 to H."
        )
    out = {}
    eta = v["fluctuation_factor"]
    if eta is None:
        missing = [n for n in ("natural_frequency", "damping_ratio", "basic_wind_pressure") if v[n] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: without fluctuation_factor, {', '.join(missing)} must be given.",
                hint="Read η_a from Table J.1.2, or give the first frequency, damping ratio and w_0.",
            )
        x1 = 30.0 * v["natural_frequency"] / math.sqrt(KW[rough] * v["basic_wind_pressure"])
        if x1 <= 5.0:
            ctx.warn("x1_not_above_5", f"x_1 = {x1:.2f} is not above 5, the start of Table J.1.2.")
        eta = resonance_factor(x1, v["damping_ratio"])
        out["frequency_parameter"] = x1
        ctx.warn(
            "fluctuation_factor_by_formula",
            "η_a was computed with expression (8.4.4-1), which is up to 2.5 % below Table J.1.2. Use the table value "
            "when the result is close to a limit.",
        )
    mu_z, _ = height_factor(rough, v["height"])
    out["along_wind_acceleration"] = (
        2.0 * g * TURBULENCE[rough][0] * wr * v["shape_factor"] * mu_z * v["background_factor"] * eta * b / m
    )
    out["fluctuation_factor_used"] = eta
    out["height_factor"] = mu_z
    given = [n for n in ACROSS if v[n] is not None]
    if given:
        if len(given) < len(ACROSS):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {', '.join(ACROSS)} go together (expression J.2.1).",
                hint="Give all three, or none for the along-wind result only.",
            )
        mu_h, _ = height_factor(rough, v["total_height"])
        spectrum = math.pi * v["cross_wind_spectrum"] * v["corner_factor"] / (4.0 * v["cross_wind_damping"])
        out["cross_wind_acceleration"] = 2.8 * g * wr * mu_h * b / m * v["cross_wind_mode_shape"] * math.sqrt(spectrum)
    return out


def _positive(name: str, text: str, symbol: str, unit: str | None = None, **more) -> Param:
    units = {} if unit is None else {"unit": unit}
    return Param(name, text, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **units, **more)


register(
    Calculation(
        id=CALC_ID,
        name="Wind-induced acceleration of tall buildings (GB 50009)",
        version="1.0.0",
        summary=(
            "Along-wind acceleration a_D,z of a tall building by GB 50009-2012 appendix J.1 and, when the cross-wind "
            "force spectrum is given, the cross-wind acceleration a_L,z by J.2, for the comfort check under the wind "
            "pressure of a chosen return period."
        ),
        keywords=(
            "GB 50009",
            "wind-induced acceleration",
            "occupant comfort",
            "tall building",
            "cross-wind acceleration",
            "风振加速度",
            "顺风向风振加速度",
            "横风向风振加速度",
            "高层建筑舒适度",
        ),  # fmt: skip
        inputs=(
            TERRAIN,
            _positive("wind_pressure", "Wind pressure of the return period R, often 10 years.", "w_R", "kPa"),
            _positive("shape_factor", "Wind load shape factor of the building.", "μ_s"),
            _positive("background_factor", "Background factor at the height (mechanical/L-4201).", "B_z"),
            _positive("width", "Windward width.", "B", "m"),
            _positive("mass_per_height", "Mass of the structure per unit height.", "m", "t/m"),
            _positive("total_height", "Total height of the building.", "H", "m"),
            Param("height", "Height where the acceleration is wanted.", unit="m", symbol="z", hard_min=0.0),
            _positive(
                "fluctuation_factor",
                "η_a of Table J.1.2 for the damping ratio and x_1. Left out, it is computed from the three inputs below.",
                "η_a",
                required=False,
            ),
            _positive("natural_frequency", "First along-wind frequency.", "f_1", "Hz", required=False),
            _positive("damping_ratio", "Along-wind damping ratio.", "ζ_1", required=False, hard_max=0.2),
            _positive("basic_wind_pressure", "Basic wind pressure for x_1.", "w_0", "kPa", required=False),
            _positive(
                "cross_wind_spectrum", "Cross-wind generalised force spectrum S_FL (H.2.4).", "S_FL", required=False
            ),
            _positive(
                "cross_wind_mode_shape",
                "First cross-wind mode shape at the height.",
                "φ_L1(z)",
                required=False,
                hard_max=1.0,
            ),
            _positive(
                "cross_wind_damping",
                "Structural plus aerodynamic damping ratio of the first cross-wind mode (H.2.4-3).",
                "ζ_1 + ζ_a1",
                required=False,
            ),
            _positive(
                "corner_factor",
                "Corner correction of the cross-wind spectrum (H.2.5).",
                "C_sm",
                default=1.0,
                default_reason="Rectangular plan without cut corners.",
            ),
            _positive("peak_factor", "Peak factor.", "g", default=2.5, default_reason="Value of appendix J."),
        ),
        outputs=(
            Output("along_wind_acceleration", "Along-wind acceleration at the height.", "m/s^2", "a_D,z"),
            Output("cross_wind_acceleration", "Cross-wind acceleration at the height.", "m/s^2", "a_L,z"),
            Output("fluctuation_factor_used", "Fluctuation factor used.", "1", "η_a,used"),
            Output("frequency_parameter", "Frequency parameter.", "1", "x_1", intermediate=True),
            Output("height_factor", "Height variation factor at z.", "1", "μ_z", intermediate=True),
        ),
        formulas=(
            "a_D,z = 2 g I_10 w_R μ_s μ_z B_z η_a B/m",
            "η_a ≈ √{π/(6ζ_1)·x_1²/(1 + x_1²)^(4/3)}, x_1 = 30 f_1/√(k_w w_0)",
            "a_L,z = 2.8 g w_R μ_H B/m · φ_L1(z) √{π S_FL C_sm/[4(ζ_1 + ζ_a1)]}",
        ),
        assumptions=("Shape and mass are uniform over the height; the first mode governs.",),
        limitations=(
            "No comfort limit is applied; it depends on the use of the building and the code for tall buildings.",
            "S_FL, the aerodynamic damping and C_sm of appendix H.2 are inputs; J.2 is for rectangular plans.",
            "The formula for η_a is our substitute for Table J.1.2: compared at eight values of x_1 and all five "
            "damping ratios it lies 0 to 2.5 % below the table.",
        ),
        sources=(
            gb50009(
                "Appendix J.1.1, J.1.2, J.2.1, expressions (J.1.1) and (J.2.1); 8.4.4, expressions (8.4.4-1), (8.4.4-2)",
                "g = 2.5; I_10 = 0.12, 0.14, 0.23, 0.39; mass in t/m gives m/s². Table J.1.2 is not reproduced.",
            ),
        ),
        related=("mechanical/L-4201", "mechanical/L-4003", "mechanical/L-3304"),
        formula=_formula,
    )
)
