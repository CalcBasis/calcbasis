"""mechanical/L-3308 — number of load cycles from vortex shedding, EN 1991-1-4 E.1.5.2.6."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._en_wind import FREQUENCY, en1991_1_4

CALC_ID = "mechanical/L-3308"
SECONDS_PER_YEAR = 3.2e7
MINIMUM_CYCLES = 1e4


def _formula(v, ctx):
    v0 = 0.2 * v["mean_velocity"]
    ratio = v["critical_velocity"] / v0
    seconds = SECONDS_PER_YEAR * v["design_life"]
    cycles = 2.0 * seconds * v["natural_frequency"] * v["bandwidth_factor"] * ratio**2 * math.exp(-(ratio**2))
    if cycles < MINIMUM_CYCLES:
        ctx.warn(
            "minimum_cycles", "Expression (E.10) gives fewer than 10⁴ cycles; the recommended minimum 10⁴ is used."
        )
    return {
        "load_cycles": max(cycles, MINIMUM_CYCLES),
        "calculated_cycles": cycles,
        "reference_velocity": v0,
        "velocity_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Load cycles from vortex shedding (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Number of stress cycles that vortex-excited vibration causes in the design life, "
            "N = 2 T n_y ε_0 (v_crit/v_0)² exp[−(v_crit/v_0)²] by EN 1991-1-4 E.1.5.2.6, not below 10⁴, for the "
            "fatigue check of chimneys, masts and similar members."
        ),
        keywords=(
            "EN 1991-1-4",
            "vortex shedding fatigue",
            "number of load cycles",
            "stress cycles",
            "chimney fatigue",
            "涡振循环次数",
            "涡激振动疲劳",
            "应力循环次数 风",
        ),  # fmt: skip
        inputs=(
            FREQUENCY,
            Param(
                "critical_velocity",
                "Critical wind velocity of vortex shedding (mechanical/L-3306).",
                unit="m/s",
                symbol="v_crit",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mean_velocity",
                "Characteristic mean wind velocity at the height where vortex shedding occurs.",
                unit="m/s",
                symbol="v_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_life",
                "Expected lifetime in years.",
                symbol="T_life",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=200.0,
            ),
            Param(
                "bandwidth_factor",
                "Bandwidth factor: 0.3 in general, 0.15 with the second approach (E.1.5.3(7)).",
                symbol="ε_0",
                hard_min=0.1,
                hard_max=0.3,
                default=0.3,
                default_reason="Value of Note 3 to E.1.5.2.6.",
            ),
        ),
        outputs=(
            Output("load_cycles", "Number of load cycles to use.", "1", "N"),
            Output("calculated_cycles", "Result of expression (E.10) before the minimum.", "1", "N_calc"),
            Output("reference_velocity", "√2 times the modal value of the wind velocity.", "m/s", "v_0"),
            Output("velocity_ratio", "Critical over reference velocity.", "1", "v_crit/v_0"),
        ),
        formulas=(
            "T = 3.2·10⁷ T_life",
            "v_0 = 0.2 v_m",
            "N = 2 T n_y ε_0 (v_crit/v_0)² exp[−(v_crit/v_0)²] ≥ 10⁴",
        ),
        assumptions=("Weibull-distributed wind velocity with v_0 taken as 20 % of the characteristic mean velocity.",),
        limitations=(
            "One mode at a time; the stress range comes from the vortex shedding amplitude.",
            "Gust-induced cycles (Annex B.3) are separate.",
        ),
        sources=(
            en1991_1_4(
                "Annex E.1.5.2.6, expression (E.10), Notes 1 to 3; E.1.5.3(7)",
                "Lifetime 3.2·10⁷ s per year, N ≥ 10⁴, v_0 = 20 % of v_m, ε_0 = 0.3 (range 0.1 to 0.3) or 0.15.",
            ),
        ),
        related=("mechanical/L-3306", "mechanical/L-3305"),
        formula=_formula,
    )
)
