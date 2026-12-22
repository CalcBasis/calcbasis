"""mechanical/L-2404 — along-wind displacement and acceleration, ASCE 7-02 commentary C6.5.8."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import FT, asce7_02, warn_edition
from ._asce7_02_wind import DAMPING, DEPTH, EXPOSURE, HEIGHT, TERRAIN, WIDTH, feet, flexible, response

CALC_ID = "mechanical/L-2404"

GRAVITY = 9.80665


def _formula(v, ctx):
    warn_edition(ctx)
    h, b, depth, speed = feet(v, "height", "width", "depth", "wind_speed")
    n1, terrain, mode = v["natural_frequency"], TERRAIN[v["exposure"]], v["mode_exponent"]
    level = v["height"] if v["level"] is None else v["level"]
    if level > v["height"]:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the level is above the building.", hint="Give level up to height."
        )
    if n1 * v["duration"] <= 3.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the period of time covers too few cycles.", hint="Use 600 s to 3600 s."
        )
    modal = v["mass_per_height"] * v["height"] / (2.0 * mode + 1.0)
    wind = flexible(terrain, h, b, depth, n1, v["damping_ratio"], speed)
    # Force over mass in SI: density kg/m³, areas m², mass kg; speeds in ft/s come back as ft, then m.
    x, rms, peak = response(
        terrain,
        h,
        b,
        wind,
        n1,
        speed,
        v["force_coefficient"],
        v["air_density"] * FT**3,
        modal,
        mode,
        level / FT,
        v["duration"],
    )
    return {
        "peak_acceleration": peak * FT,
        "peak_acceleration_g": 1000.0 * peak * FT / GRAVITY,
        "rms_acceleration": rms * FT,
        "maximum_displacement": 1000.0 * x * FT,
        "modal_mass": modal / 1000.0,
        "gust_factor": wind["g"],
        "resonant_response": wind["r"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Along-wind displacement and acceleration of tall buildings (ASCE 7-02)",
        version="1.0.0",
        summary="Maximum along-wind displacement, rms and peak acceleration of a tall building to the commentary of ASCE 7-02, for deflection and occupant comfort checks.",
        keywords=(
            "ASCE 7-02",
            "along-wind acceleration",
            "occupant comfort",
            "tall building acceleration",
            "wind displacement",
            "milli-g",
            "美标风荷载",
            "风致加速度",
            "舒适度",
            "顺风向位移",
        ),
        inputs=(
            EXPOSURE,
            HEIGHT,
            WIDTH,
            DEPTH,
            Param(
                "natural_frequency",
                "Lowest natural frequency in the wind direction.",
                unit="Hz",
                symbol="n_1",
                hard_min=0.01,
                hard_max=20.0,
            ),
            DAMPING,
            Param(
                "wind_speed",
                "Wind speed, 3-second gust at 33 ft in exposure C; for comfort use a short return period.",
                unit="m/s",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mass_per_height",
                "Mass of the building per height, taken as constant.",
                unit="kg/m",
                symbol="m_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "force_coefficient",
                "Mean along-wind force coefficient.",
                symbol="C_fx",
                default=1.3,
                default_reason="Value for the square building in the example of the commentary.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "mode_exponent",
                "Exponent of the mode shape (z/h)^ξ.",
                symbol="ξ",
                default=1.0,
                default_reason="Straight mode shape.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "air_density",
                "Air density.",
                unit="kg/m^3",
                symbol="ρ",
                default=1.225,
                default_reason="Standard air at sea level.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "level",
                "Height at which the response is wanted. Default: the top.",
                unit="m",
                symbol="z",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "duration",
                "Period of time for the peak acceleration.",
                unit="s",
                symbol="T",
                default=3600.0,
                default_reason="One hour, as in the commentary.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("peak_acceleration", "Peak acceleration.", "m/s^2", "a_max"),
            Output("peak_acceleration_g", "Peak acceleration in thousandths of g.", "1", "a_mg"),
            Output("rms_acceleration", "Rms acceleration.", "m/s^2", "σ_a"),
            Output("maximum_displacement", "Maximum displacement, mean part included.", "mm", "X_max"),
            Output("modal_mass", "Modal mass.", "t", "m_1"),
            Output("gust_factor", "Gust effect factor.", "1", "G_f"),
            Output("resonant_response", "Resonant response factor.", "1", "R"),
        ),
        formulas=(
            "m_1 = m_h h/(2 ξ + 1), φ = (z/h)^ξ, K = 1.65^â/(â + ξ + 1)",
            "X_max = φ ρ B h C_fx V̂²/(2 m_1 (2π n_1)²) K G_f, V̂ = b̂ (z_e/33)^â V",
            "σ_a = 0.85 φ ρ B h C_fx V_z²/m_1 I_z K R",
            "a_max = g_a σ_a, g_a = √(2 ln(n_1 T)) + 0.577/√(2 ln(n_1 T))",
        ),
        assumptions=(
            "Mass per height is constant and the mode shape is a power of the height.",
            "G_f, R, I_z and V_z are those of mechanical/L-2009.",
        ),
        limitations=(
            "ASCE 7-02 sets no limit for the acceleration; choose one from a comfort guide.",
            "Across-wind and torsional accelerations often govern for tall slender buildings and are not included.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "Commentary C6.5.8, Eq. C6-10 to C6-12, Tables C6-4 to C6-6; Table 6-2",
                "Along-wind displacement and acceleration with a worked example.",
            ),
        ),
        related=(
            "mechanical/L-2009",
            "mechanical/L-2008",
        ),
        formula=_formula,
    )
)
