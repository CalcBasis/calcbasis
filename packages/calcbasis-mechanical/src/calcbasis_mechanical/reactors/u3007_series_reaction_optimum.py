"""mechanical/U-3007 — best time for the intermediate of reactions in series."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import exp_or_zero, nonnegative, own, positive

CALC_ID = "mechanical/U-3007"


def _formula(v, ctx):
    k1, k2, c0 = v["rate_constant_first"], v["rate_constant_next"], v["concentration"]
    d = k1 - k2
    best = math.log1p(d / k2) / d if abs(d) > 1e-12 * k2 else 1.0 / k1

    def middle(t):
        """Share of A that is B after the time t."""
        z = abs(d) * t
        spread = 1.0 if z < 1e-12 else -math.expm1(-z) / z
        return k1 * t * exp_or_zero(-min(k1, k2) * t) * spread

    top, converted = middle(best), -math.expm1(-k1 * best)
    root = math.sqrt(k2 / k1)
    out = {
        "best_time": best,
        "best_yield": top,
        "best_conversion": converted,
        "best_concentration": c0 * top,
        "best_selectivity": top / converted,
        "tank_best_time": 1.0 / math.sqrt(k1 * k2),
        "tank_best_yield": (1.0 + root) ** -2,
    }
    t = v["time"]
    if t is not None:
        a, b = exp_or_zero(-k1 * t), middle(t)
        out |= {
            "concentration_a": c0 * a,
            "concentration_b": c0 * b,
            "concentration_c": c0 * max(1.0 - a - b, 0.0),
            "tank_concentration_b": c0 * k1 * t / ((1.0 + k1 * t) * (1.0 + k2 * t)),
        }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reactions in series: best time and highest yield of the intermediate",
        version="1.0.0",
        summary=(
            "Two first order reactions in a row, A to B to C: the time or space time that gives the most B in a "
            "batch or tubular reactor and in a stirred tank, the yield there and the composition at any other "
            "time."
        ),
        keywords=(
            "series reactions optimum time",
            "consecutive reactions intermediate",
            "maximum yield of intermediate",
            "overreaction",
            "optimum space time",
            "连串反应",
            "中间产物最高收率",
            "最佳反应时间",
            "串联反应",
            "过度反应",
        ),
        inputs=(
            positive("rate_constant_first", "Rate constant of A to B.", "1/min", "k_1"),
            positive("rate_constant_next", "Rate constant of B to C.", "1/min", "k_2"),
            positive("concentration", "Concentration of A at the start; B and C are absent.", "mol/L", "C_A0"),
            nonnegative(
                "time", "Time or space time for which the composition is wanted.", "min", "t_g", required=False
            ),
        ),
        outputs=(
            Output("best_time", "Best time of a batch or space time of a tubular reactor.", "min", "t_o"),
            Output("best_yield", "Highest yield of B there, over A fed.", "1", "Y_o"),
            Output("best_conversion", "Conversion of A at the best time.", "1", "X_o"),
            Output("best_concentration", "Concentration of B at the best time.", "mol/L", "C_Bo"),
            Output("best_selectivity", "B over A converted at the best time.", "1", "S_o"),
            Output("tank_best_time", "Best space time of one stirred tank.", "min", "τ_o"),
            Output("tank_best_yield", "Highest yield of B in one stirred tank.", "1", "Y_t"),
            Output("concentration_a", "Concentration of A at the time asked for, batch or tubular.", "mol/L", "C_A"),
            Output("concentration_b", "Concentration of B at that time.", "mol/L", "C_B"),
            Output("concentration_c", "Concentration of C at that time.", "mol/L", "C_C"),
            Output(
                "tank_concentration_b", "Concentration of B in a stirred tank with that space time.", "mol/L", "C_Bt"
            ),
        ),
        formulas=(
            "C_A = C_A0·e^(−k_1·t)",
            "C_B = C_A0·k_1·(e^(−k_1·t) − e^(−k_2·t))/(k_2 − k_1), C_B = C_A0·k_1·t·e^(−k_1·t) for k_1 = k_2",
            "C_C = C_A0 − C_A − C_B",
            "t_o = ln(k_1/k_2)/(k_1 − k_2), t_o = 1/k_1 for k_1 = k_2",
            "Y_o = C_B(t_o)/C_A0 = e^(−k_2·t_o), X_o = 1 − e^(−k_1·t_o), S_o = Y_o/X_o",
            "C_Bt = C_A0·k_1·τ/[(1 + k_1·τ)·(1 + k_2·τ)]",
            "τ_o = 1/√(k_1·k_2), Y_t = 1/(1 + √(k_2/k_1))²",
        ),
        assumptions=("Both reactions are of first order and irreversible, at constant temperature and volume.",),
        limitations=(
            (
                "The ratio of the two rate constants alone sets the highest yield. Another temperature changes it if "
                "the activation energies differ."
            ),
        ),
        sources=(
            own(
                "Two first order reactions in series",
                "Derived by solving the balances of A and B and setting the slope of B to zero.",
            ),
        ),
        related=(
            "mechanical/U-1004",
            "mechanical/U-2004",
            "mechanical/U-3101",
            "mechanical/U-3201",
        ),
        formula=_formula,
    )
)
