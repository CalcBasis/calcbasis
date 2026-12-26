"""mechanical/U-2007 — autocatalytic reaction."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive
from ._kinetics import CONCENTRATION

CALC_ID = "mechanical/U-2007"


def _formula(v, ctx):
    k, a0, p0 = v["rate_constant"], v["concentration"], v["product_concentration"]
    total = a0 + p0

    def rate(x: float) -> float:
        return k * a0 * (1.0 - x) * (p0 + a0 * x)

    def time(x: float) -> float:
        return (math.log1p(a0 * x / p0) - math.log1p(-x)) / (k * total)

    best = max(0.0, (a0 - p0) / (2.0 * a0))
    out = {"fastest_conversion": best, "highest_rate": rate(best), "start_rate": rate(0.0), "time_fastest": time(best)}
    if best == 0.0:
        ctx.warn("falls_from_start", "There is so much product at the start that the rate only falls.")
    x = v["conversion"]
    if x is not None:
        out["tube_time"], out["tank_time"] = time(x), a0 * x / rate(x)
        out["combined_time"] = out["tank_time"] if x <= best else a0 * best / rate(best) + time(x) - time(best)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Autocatalytic reaction: fastest point and best reactor",
        version="1.0.0",
        summary=(
            "Conversion at which a reaction that its own product speeds up runs fastest, the time until then, and "
            "the space times of a batch or tube, a stirred tank, and a tank followed by a tube for a conversion."
        ),
        keywords=(
            "autocatalytic reaction",
            "maximum rate conversion",
            "induction period",
            "self accelerating reaction",
            "tank followed by plug flow",
            "自催化反应",
            "最大速率点",
            "诱导期",
            "产物催化",
            "釜加管组合",
        ),
        inputs=(
            positive("rate_constant", "Rate constant of r = k·C_A·C_P.", "L/(mol*min)", "k_2"),
            CONCENTRATION,
            positive(
                "product_concentration", "Concentration of the product at the start or in the feed.", "mol/L", "C_P0"
            ),
            Param(
                "conversion",
                "Wanted conversion of A, for the times.",
                unit="1",
                symbol="X",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.999999,
                required=False,
            ),
        ),
        outputs=(
            Output(
                "fastest_conversion", "Conversion at the highest rate; 0 if the rate falls from the start.", "1", "X_m"
            ),
            Output("highest_rate", "Highest rate.", "mol/(L*min)", "r_m"),
            Output("start_rate", "Rate at the start.", "mol/(L*min)", "r_0"),
            Output("time_fastest", "Time of a batch until the highest rate.", "min", "t_m"),
            Output("tube_time", "Time of a batch, or space time of a tube, for the conversion.", "min", "t"),
            Output("tank_time", "Space time of one stirred tank for the conversion.", "min", "τ_s"),
            Output(
                "combined_time", "Space time of a tank up to the fastest point with a tube behind it.", "min", "τ_c"
            ),
        ),
        formulas=(
            "r = k_2·C_A·C_P, C_A = C_A0·(1 − X), C_P = C_P0 + C_A0·X",
            "X_m = (C_A0 − C_P0)/(2·C_A0), r_m = k_2·(C_A0 + C_P0)²/4",
            "t = ln[C_A0·C_P/(C_A·C_P0)]/[k_2·(C_A0 + C_P0)], τ_s = C_A0·X/r(X)",
            "τ_c = C_A0·X_m/r_m + t(X) − t(X_m) if X > X_m",
        ),
        assumptions=("One mole of product per mole of A, first order in both, constant volume and temperature.",),
        limitations=(
            (
                "Without any product at the start the reaction would never begin by this rate law; a slow start "
                "without catalyst is not covered."
            ),
            ("A decomposition that speeds itself up is a hazard: use measured heat curves for that, not this formula."),
        ),
        sources=(
            own(
                "Autocatalytic rate law",
                "Highest point and integral of the rate law in closed form; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-3203",
            "mechanical/U-3303",
            "mechanical/U-3201",
        ),
        formula=_formula,
    )
)
