"""mechanical/X-1203 — activity coefficients of two components."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._activity import ACTIVITY, CONSTANTS, MODEL, check_constants, log_gammas, splits
from ._common import fraction, positive

CALC_ID = "mechanical/X-1203"


def _formula(v, ctx):
    model, a12, a21, x = v["model"], v["constant_12"], v["constant_21"], v["liquid_fraction"]
    check_constants(CALC_ID, model, a12, a21)
    if (v["vapor_pressure_1"] is None) != (v["vapor_pressure_2"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the equilibrium needs both vapour pressures.", hint="Give both or none."
        )
    log1, log2 = log_gammas(model, a12, a21, x)
    g1, g2 = math.exp(log1), math.exp(log2)
    out = {
        "gamma_1": g1,
        "gamma_2": g2,
        "dilute_gamma_1": math.exp(log_gammas(model, a12, a21, 0.0)[0]),
        "dilute_gamma_2": math.exp(log_gammas(model, a12, a21, 1.0)[1]),
        "excess_energy": x * log1 + (1.0 - x) * log2,
    }
    if v["vapor_pressure_1"] is not None:
        first, second = g1 * v["vapor_pressure_1"], g2 * v["vapor_pressure_2"]
        total = x * first + (1.0 - x) * second
        out.update(bubble_pressure=total, vapor_fraction=x * first / total, relative_volatility=first / second)
    if splits(model, a12, a21):
        ctx.warn("two_liquids", "With these constants the mixture splits into two liquids over part of the range.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Activity coefficients of a binary mixture: Margules, van Laar, Wilson",
        version="1.0.0",
        summary=(
            "Activity coefficients of two components at a composition and at infinite dilution, the excess Gibbs "
            "energy and, with the vapour pressures, the bubble pressure, the vapour composition and the relative "
            "volatility."
        ),
        keywords=(
            "Margules equation",
            "van Laar equation",
            "Wilson equation",
            "activity coefficient binary mixture",
            "non-ideal vapour liquid equilibrium",
            "infinite dilution activity coefficient",
            "excess Gibbs energy",
            "活度系数",
            "马居尔方程",
            "范拉尔方程",
            "威尔逊方程",
            "无限稀释活度系数",
            "非理想溶液汽液平衡",
        ),
        inputs=(
            MODEL,
            *CONSTANTS,
            fraction("liquid_fraction", "Mole fraction of component 1 in the liquid.", "x_1"),
            positive(
                "vapor_pressure_1",
                "Vapour pressure of pure component 1 at the temperature.",
                "kPa",
                "p_1",
                required=False,
            ),
            positive(
                "vapor_pressure_2",
                "Vapour pressure of pure component 2 at the temperature.",
                "kPa",
                "p_2",
                required=False,
            ),
        ),
        outputs=(
            Output("gamma_1", "Activity coefficient of component 1.", "1", "γ_1"),
            Output("gamma_2", "Activity coefficient of component 2.", "1", "γ_2"),
            Output("dilute_gamma_1", "Activity coefficient of component 1 at infinite dilution.", "1", "γ_1d"),
            Output("dilute_gamma_2", "Activity coefficient of component 2 at infinite dilution.", "1", "γ_2d"),
            Output("excess_energy", "Excess Gibbs energy over R·T.", "1", "g_E"),
            Output("bubble_pressure", "Total pressure over the boiling liquid.", "kPa", "P"),
            Output("vapor_fraction", "Mole fraction of component 1 in the vapour.", "1", "y_1"),
            Output("relative_volatility", "Volatility of component 1 relative to component 2.", "1", "α"),
        ),
        formulas=(
            "margules: ln γ_1 = x_2²·[A_12 + 2·(A_21 − A_12)·x_1], ln γ_2 = x_1²·[A_21 + 2·(A_12 − A_21)·x_2]",
            (
                "van_laar: ln γ_1 = A_12·[A_21·x_2/(A_12·x_1 + A_21·x_2)]², ln γ_2 = A_21·[A_12·x_1/(A_12·x_1 + "
                "A_21·x_2)]²"
            ),
            (
                "wilson: s_1 = x_1 + Λ_12·x_2, s_2 = x_2 + Λ_21·x_1, ln γ_1 = x_2·(Λ_12/s_1 − Λ_21/s_2) − ln s_1, ln "
                "γ_2 = −x_1·(Λ_12/s_1 − Λ_21/s_2) − ln s_2"
            ),
            "g_E = x_1·ln γ_1 + x_2·ln γ_2, x_2 = 1 − x_1",
            "P = x_1·γ_1·p_1 + x_2·γ_2·p_2, y_1 = x_1·γ_1·p_1/P",
            "α = γ_1·p_1/(γ_2·p_2)",
        ),
        assumptions=(
            "The vapour is an ideal gas, the pressure low enough that it does not act on the liquid.",
            "The constants hold for the temperature of the liquid.",
        ),
        limitations=(
            (
                "Constants of one model cannot be used in another; those of Wilson are often given as energies and "
                "have to be converted first."
            ),
            "Wilson never gives two liquid phases, even for mixtures that split.",
            (
                "Constants found at one temperature drift with temperature, for margules and van_laar more than for "
                "wilson."
            ),
        ),
        sources=(ACTIVITY,),
        related=(
            "mechanical/X-1207",
            "mechanical/X-1213",
            "mechanical/X-1401",
        ),
        formula=_formula,
    )
)
