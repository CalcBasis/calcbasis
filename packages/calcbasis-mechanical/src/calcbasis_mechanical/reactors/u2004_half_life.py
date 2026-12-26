"""mechanical/U-2004 — half-life and time to a conversion."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import DESIGN_EQUATIONS, RATE_INTEGRAL, fraction, missing, nonnegative, positive
from ._kinetics import CONCENTRATION, ORDER, RATE_CONSTANTS, RateLaw

CALC_ID = "mechanical/U-2004"


def _formula(v, ctx):
    values = dict(v)
    if v["half_life"] is not None:
        if v["order"] is None:
            raise missing(CALC_ID, "the order of the reaction is needed.", "Give order, for example 1.")
        if any(v[n] is not None for n in ("rate_constant", "rate_constant_second", "initial_rate")):
            raise CalcError(
                "invalid_value", f"{CALC_ID}: give the half-life or a rate constant, not both.", hint="Leave one out."
            )
        values["initial_rate"] = 1.0
        half = RateLaw(CALC_ID, values).integral(0.5)
        values["initial_rate"] = half / v["half_life"] * v["concentration"]
    law = RateLaw(CALC_ID, values)
    half = law.integral(0.5) / law.speed
    out = {
        "half_life_result": half,
        "rate_factor": law.speed,
        "initial_rate_result": law.speed * law.c0,
        "second_half_life": half * 2.0 ** (law.order - 1.0),
    }
    if v["conversion"] is not None:
        out["time_to_conversion"] = law.integral(v["conversion"]) / law.speed
    if v["time"] is not None:
        x = law.conversion(law.speed * v["time"])
        out["conversion_after"] = x
        out["concentration_after"] = law.c0 * (1.0 - x)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Half-life, time to a conversion and what is left after a time",
        version="1.0.0",
        summary=(
            "Half-life of a reactant for any order from 0 to 4, the time to reach a conversion and the "
            "concentration after a given time. Also turns a measured half-life into the rate constant."
        ),
        keywords=(
            "half-life of a reaction",
            "integrated rate law",
            "first order decay time",
            "second order half-life",
            "rate constant from half-life",
            "concentration after time",
            "半衰期",
            "积分速率方程",
            "一级反应",
            "二级反应",
            "零级反应",
            "反应剩余浓度",
        ),
        inputs=(
            ORDER,
            CONCENTRATION,
            *RATE_CONSTANTS,
            positive(
                "half_life",
                "Measured half-life at this start concentration, in place of a rate constant.",
                "min",
                "t_h",
                required=False,
            ),
            fraction("conversion", "Conversion for which the time is wanted.", "X_g", required=False),
            nonnegative("time", "Time after which the rest is wanted.", "min", "t_g", required=False),
        ),
        outputs=(
            Output("half_life_result", "Half-life.", "min", "t_1"),
            Output("rate_factor", "Rate factor: rate at the start over the start concentration.", "1/min", "s"),
            Output("initial_rate_result", "Rate at the start.", "mol/(L*min)", "r_s"),
            Output("second_half_life", "Time for the next halving, from a half to a quarter.", "min", "t_2"),
            Output("time_to_conversion", "Time to the wanted conversion.", "min", "t_X"),
            Output("conversion_after", "Conversion after the given time.", "1", "X"),
            Output("concentration_after", "Concentration after the given time.", "mol/L", "C_A"),
        ),
        formulas=(
            "s = k·C_A0^(n−1) = r_0/C_A0, r_s = s·C_A0",
            "G(X) = [(1 − X)^(1−n) − 1]/(n − 1), G(X) = −ln(1 − X) for n = 1",
            "t_1 = G(0.5)/s, t_X = G(X_g)/s",
            "t_2 = 2^(n−1)·t_1",
            "G(X) = s·t_g, C_A = C_A0·(1 − X)",
        ),
        assumptions=("Constant volume and temperature, one reactant that sets the rate.",),
        limitations=(
            "Only a first order reaction has the same half-life at every concentration.",
            "For reversible reactions and for two reactants use mechanical/U-3001.",
        ),
        sources=(
            RATE_INTEGRAL,
            DESIGN_EQUATIONS,
        ),
        related=(
            "mechanical/U-2001",
            "mechanical/U-2002",
            "mechanical/U-3001",
        ),
        formula=_formula,
    )
)
