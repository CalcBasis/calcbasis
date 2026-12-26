"""mechanical/U-2006 — rate of an enzyme reaction with inhibition."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import missing, nonnegative, own, positive

CALC_ID = "mechanical/U-2006"


def _formula(v, ctx):
    top, s0, inhibitor = v["highest_rate"], v["substrate"], v["inhibitor"]
    if inhibitor > 0.0 and v["competitive_constant"] is None and v["uncompetitive_constant"] is None:
        raise missing(
            CALC_ID, "the inhibitor needs its constant.", "Give competitive_constant or uncompetitive_constant."
        )
    a, b = v["michaelis_constant"], 1.0
    if v["competitive_constant"] is not None:
        a *= 1.0 + inhibitor / v["competitive_constant"]
    if v["uncompetitive_constant"] is not None:
        b += inhibitor / v["uncompetitive_constant"]
    c = 0.0 if v["substrate_constant"] is None else 1.0 / v["substrate_constant"]

    def rate(s: float) -> float:
        return top * s / (a + b * s + c * s * s)

    out = {"rate": rate(s0), "rate_share": rate(s0) / top, "apparent_highest_rate": top / b, "apparent_constant": a / b}
    if c > 0.0:
        out["best_substrate"] = math.sqrt(a / c)
        if s0 > out["best_substrate"]:
            ctx.warn("too_much_substrate", "The substrate slows the reaction: less of it would react faster.")
    x = v["conversion"]
    if x is not None:
        out["batch_time"] = (-a * math.log1p(-x) + b * s0 * x + c * s0**2 * x * (2.0 - x) / 2.0) / top
        out["tank_time"] = s0 * x / rate(s0 * (1.0 - x))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Enzyme reaction: Michaelis-Menten rate with inhibition, batch time and tank volume",
        version="1.0.0",
        summary=(
            "Rate of an enzyme reaction by the Michaelis-Menten equation with competitive, uncompetitive, mixed "
            "or substrate inhibition, the time of a batch and the space time of a tank for a conversion."
        ),
        keywords=(
            "Michaelis-Menten",
            "enzyme kinetics",
            "competitive inhibition",
            "uncompetitive inhibition",
            "substrate inhibition",
            "enzyme reactor batch time",
            "米氏方程",
            "酶催化动力学",
            "竞争性抑制",
            "底物抑制",
            "酶反应器",
            "米氏常数",
        ),
        inputs=(
            positive("highest_rate", "Highest rate with the enzyme there, without inhibition.", "mol/(L*min)", "V_m"),
            positive(
                "michaelis_constant", "Michaelis constant: concentration at half the highest rate.", "mol/L", "K_M"
            ),
            positive("substrate", "Concentration of the substrate at the start or in the feed.", "mol/L", "S_0"),
            nonnegative(
                "inhibitor",
                "Concentration of the inhibitor.",
                "mol/L",
                "I_h",
                required=False,
                default=0.0,
                default_reason="no inhibitor",
            ),
            positive(
                "competitive_constant",
                "Inhibition constant with the free enzyme (competitive).",
                "mol/L",
                "K_c",
                required=False,
            ),
            positive(
                "uncompetitive_constant",
                "Inhibition constant with the complex (uncompetitive). Give both for mixed, both equal for noncompetitive inhibition.",
                "mol/L",
                "K_u",
                required=False,
            ),
            positive(
                "substrate_constant",
                "Constant of the inhibition by the substrate itself.",
                "mol/L",
                "K_s",
                required=False,
            ),
            Param(
                "conversion",
                "Wanted conversion, for the times.",
                unit="1",
                symbol="X",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.999999,
                required=False,
            ),
        ),
        outputs=(
            Output("rate", "Rate at the start.", "mol/(L*min)", "r_S"),
            Output("rate_share", "Rate over the highest rate.", "1", "f_V"),
            Output("apparent_highest_rate", "Highest rate that a test with the inhibitor shows.", "mol/(L*min)", "V_a"),
            Output("apparent_constant", "Michaelis constant that a test with the inhibitor shows.", "mol/L", "K_a"),
            Output(
                "best_substrate",
                "Concentration with the highest rate, with inhibition by the substrate.",
                "mol/L",
                "S_b",
            ),
            Output("batch_time", "Time of a batch, or space time of a plug flow reactor.", "min", "t"),
            Output("tank_time", "Space time of a stirred tank.", "min", "τ"),
        ),
        formulas=(
            "r_S = V_m·S/(a + b·S + S²/K_s), a = K_M·(1 + I_h/K_c), b = 1 + I_h/K_u",
            "V_a = V_m/b, K_a = a/b, S_b = √(a·K_s)",
            "V_m·t = −a·ln(1 − X) + b·S_0·X + S_0²·[1 − (1 − X)²]/(2·K_s)",
            "τ = S_0·X/r_S(S), S = S_0·(1 − X)",
        ),
        assumptions=(
            "Quasi-steady state of the complex of enzyme and substrate, constant volume, temperature and pH.",
            "The inhibitor is not used up and the reaction does not run backwards.",
        ),
        limitations=(
            "Inhibition by the product and the decay of the enzyme over the batch are not covered.",
            "Enzyme fixed on particles is slower by diffusion: see the effectiveness factor.",
        ),
        sources=(
            own(
                "Rate law of an enzyme with inhibitors",
                "From the balance of the enzyme over its free and bound forms, integrated in closed form; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-3001",
            "mechanical/U-3101",
            "mechanical/U-2201",
        ),
        formula=_formula,
    )
)
