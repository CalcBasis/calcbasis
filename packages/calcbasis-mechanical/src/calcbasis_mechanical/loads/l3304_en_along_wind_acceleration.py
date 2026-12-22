"""mechanical/L-3304 — along-wind acceleration, EN 1991-1-4 Annex B.4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_wind import DENSITY, en1991_1_4, length

CALC_ID = "mechanical/L-3304"
AVERAGING_TIME = 600.0  # s


def mode_coefficient(exponent: float, height_ratio: float) -> float:
    """K_x of expression (B.12); height_ratio = z_s/z_0."""
    ln = math.log(height_ratio)
    a = exponent + 1.0
    return (2.0 * exponent + 1.0) * (a * (ln + 0.5) - 1.0) / (a**2 * ln)


def peak_factor(frequency: float) -> float:
    """k_p of expression (B.4) for T = 600 s, not below 3."""
    cycles = frequency * AVERAGING_TIME
    if cycles <= 1.0:
        return 3.0
    root = math.sqrt(2.0 * math.log(cycles))
    return max(3.0, root + 0.6 / root)


def _formula(v, ctx):
    z, h = v["height"], v["structure_height"]
    if z > h * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: z ({z:g} m) is above the structure height h ({h:g} m).",
            hint="z runs from the ground to the top, 0 to h.",
        )
    ratio = v["reference_height"] / v["roughness_length"]
    if ratio < 10.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: z_s/z_0 = {ratio:.3g} is below 10, where Figure B.4 starts.",
            hint="Check the reference height and the roughness length.",
        )
    kx = mode_coefficient(v["mode_exponent"], ratio)
    phi = (z / h) ** v["mode_exponent"]
    sigma = (
        v["force_coefficient"]
        * v["air_density"]
        * v["width"]
        * v["turbulence_intensity"]
        * v["mean_velocity"] ** 2
        / v["equivalent_mass"]
        * v["resonance_response"]
        * kx
        * phi
    )
    kp = peak_factor(v["natural_frequency"])
    return {
        "peak_acceleration": kp * sigma,
        "standard_deviation": sigma,
        "peak_factor": kp,
        "mode_coefficient": kx,
        "mode_shape": phi,
    }


def _positive(name: str, text: str, symbol: str, unit: str | None = None, **more) -> Param:
    units = {} if unit is None else {"unit": unit}
    return Param(name, text, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **units, **more)


register(
    Calculation(
        id=CALC_ID,
        name="Along-wind acceleration of a structure (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Standard deviation and characteristic peak of the along-wind acceleration at a height of a building, "
            "tower or chimney by EN 1991-1-4 Annex B.4, from the force coefficient, turbulence, mean velocity, "
            "equivalent mass, resonant response R and the mode shape (z/h)^ζ."
        ),
        keywords=(
            "EN 1991-1-4",
            "along-wind acceleration",
            "wind comfort",
            "serviceability",
            "peak acceleration",
            "Annex B",
            "顺风向加速度 欧标",
            "风致加速度",
            "舒适度",
        ),  # fmt: skip
        inputs=(
            _positive("force_coefficient", "Force coefficient of the structure (Section 7).", "c_f"),
            length("width", "Width b of the structure across the wind.", "b"),
            length("structure_height", "Height h of the structure.", "h"),
            length("height", "Height z of the point where the acceleration is wanted.", "z", zero=True),
            length("reference_height", "Reference height z_s of Figure 6.1, 0.6 h for a vertical structure.", "z_s"),
            length("roughness_length", "Roughness length z_0 of the terrain (Table 4.1).", "z_0"),
            _positive("turbulence_intensity", "Turbulence intensity at z_s (mechanical/L-3004).", "I_v", hard_max=1.0),
            _positive("mean_velocity", "Mean wind velocity at z_s.", "v_m", "m/s"),
            _positive("equivalent_mass", "Along-wind equivalent mass per unit length (Annex F.4).", "m_1,x", "kg/m"),
            _positive("resonance_response", "Square root R of the resonant response (Annex B.2(5)).", "R"),
            _positive("natural_frequency", "Along-wind fundamental frequency (mechanical/L-3305).", "n_1,x", "Hz"),
            Param(
                "mode_exponent",
                "Exponent of the mode shape (Annex F.3): 0.6 slender frames, 1.0 buildings with a core, 1.5 slender "
                "cantilevers, 2.0 towers and chimneys, 2.5 lattice steel towers.",
                symbol="ζ",
                hard_min=0.5,
                hard_max=2.5,
            ),
            DENSITY,
        ),
        outputs=(
            Output("peak_acceleration", "Characteristic peak acceleration at z.", "m/s^2", "a_max"),
            Output("standard_deviation", "Standard deviation of the acceleration at z.", "m/s^2", "σ_a,x"),
            Output("peak_factor", "Peak factor for T = 600 s.", "1", "k_p"),
            Output("mode_coefficient", "Non-dimensional coefficient.", "1", "K_x"),
            Output("mode_shape", "Mode shape value at z.", "1", "Φ_1,x"),
        ),
        formulas=(
            "σ_a,x = c_f ρ b I_v v_m²/m_1,x · R K_x Φ_1,x",
            "K_x = (2ζ + 1){(ζ + 1)[ln(z_s/z_0) + 0.5] − 1}/[(ζ + 1)² ln(z_s/z_0)]",
            "k_p = max{√(2 ln(600 n_1,x)) + 0.6/√(2 ln(600 n_1,x)), 3}",
            "a_max = k_p σ_a,x, Φ_1,x = (z/h)^ζ",
        ),
        assumptions=("Flat terrain (c_o = 1) and a mode shape (z/h)^ζ, the conditions of expression (B.12).",),
        limitations=(
            "R is an input; it must belong to the same wind velocity as v_m.",
            "Cross-wind and torsional accelerations are not covered, and no comfort limit is applied.",
            "The result has the return period of v_m; comfort checks often use a shorter one.",
        ),
        sources=(
            en1991_1_4(
                "Annex B.4(2) to (4), expressions (B.10) to (B.12); B.2(3) and (4), expression (B.4); Annex F.3",
                "k_p is not below 3 and uses the natural frequency as up-crossing frequency with T = 600 s.",
            ),
        ),
        related=("mechanical/L-3305", "mechanical/L-3301", "mechanical/L-4209"),
        formula=_formula,
    )
)
