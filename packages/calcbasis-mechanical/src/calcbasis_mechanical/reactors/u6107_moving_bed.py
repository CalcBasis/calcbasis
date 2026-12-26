"""mechanical/U-6107 — moving bed reactor with decaying catalyst."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CATALYSIS_CHAPTER, bisect, exp_or_zero, one_of, own, positive, scope_error

CALC_ID = "mechanical/U-6107"


def _formula(v, ctx):
    n, m, rate = v["order"], v["activity_order"], v["initial_rate"] / v["molar_feed"]
    decay = v["decay_constant"] / v["catalyst_feed"]

    def activity(w: float) -> float:
        z = decay * w
        if abs(m - 1.0) < 1e-9:
            return exp_or_zero(-z)
        base = 1.0 + (m - 1.0) * z
        return base ** (-1.0 / (m - 1.0)) if base > 0.0 else 0.0

    def effective(w: float) -> float:
        z = decay * w
        if abs(m - 1.0) < 1e-9:
            return -math.expm1(-z) / decay
        if abs(m - 2.0) < 1e-9:
            return math.log1p(z) / decay
        base = max(1.0 + (m - 1.0) * z, 0.0)
        return (1.0 - base ** ((m - 2.0) / (m - 1.0))) / ((2.0 - m) * decay)

    def reached(mass: float) -> float:
        g, q = rate * mass, 1.0 - n
        if abs(q * g) < 1e-12:
            return -math.expm1(-g)
        return 1.0 if q * g >= 1.0 else -math.expm1(math.log1p(-q * g) / q)

    if one_of(CALC_ID, v, ("catalyst_mass", "conversion")) == "conversion":
        x = v["conversion"]
        log = math.log1p(-x)
        need = (-log if abs((1.0 - n) * log) < 1e-12 else -math.expm1((1.0 - n) * log) / (1.0 - n)) / rate
        # With m below 2 the integral of the activity has a limit.
        limit = 1.0 / ((2.0 - m) * decay) if m < 2.0 - 1e-9 else math.inf
        if need >= limit * (1.0 - 1e-12):
            raise scope_error(CALC_ID, "the catalyst is spent before the conversion is reached.", "Feed more catalyst.")
        high = need
        while effective(high) < need:
            high *= 2.0
            if high > 1e30 * need:
                raise scope_error(CALC_ID, "no real mass of catalyst is enough.", "Feed more catalyst.")
        mass = bisect(lambda w: effective(w) - need, 0.0, high)
    else:
        mass = v["catalyst_mass"]
        x = reached(effective(mass))
    out = {
        "conversion_result": x,
        "mass_result": mass,
        "activity_exit": activity(mass),
        "conversion_fresh": reached(mass),
        "residence_time": mass / v["catalyst_feed"],
        "effective_mass": effective(mass),
    }
    if out["activity_exit"] < 0.1:
        ctx.warn(
            "spent_catalyst", "The catalyst leaves with less than 10 % of its activity: the end of the bed does little."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Moving bed reactor with a catalyst that loses activity",
        version="1.0.0",
        summary=(
            "Conversion in a reactor through which catalyst and gas move in the same direction while the catalyst "
            "decays, or the catalyst needed for a conversion, with the activity of the catalyst that leaves."
        ),
        keywords=(
            "moving bed reactor",
            "catalyst circulation rate",
            "decaying catalyst",
            "continuous catalyst regeneration",
            "catalyst to feed ratio",
            "移动床反应器",
            "催化剂循环量",
            "催化剂失活",
            "连续再生",
            "剂油比",
        ),
        inputs=(
            positive("initial_rate", "Rate per mass of fresh catalyst at the inlet.", "mol/(kg*min)", "r_0"),
            Param("order", "Order of the reaction in A.", unit="1", symbol="n", hard_min=0.0, hard_max=4.0),
            positive("molar_feed", "Feed of A.", "mol/min", "F_A0"),
            positive("catalyst_feed", "Mass flow of the catalyst.", "kg/min", "U_s"),
            positive("decay_constant", "Decay constant.", "1/min", "k_d"),
            Param(
                "activity_order",
                "Order of the decay in the activity.",
                unit="1",
                symbol="m_d",
                hard_min=0.0,
                hard_max=4.0,
                required=False,
                default=1.0,
                default_reason="first order",
            ),
            positive(
                "catalyst_mass",
                "Mass of catalyst in the reactor. Give this or the conversion.",
                "kg",
                "W_g",
                required=False,
            ),
            Param(
                "conversion",
                "Wanted conversion.",
                unit="1",
                symbol="X_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.99999,
                required=False,
            ),
        ),
        outputs=(
            Output("conversion_result", "Conversion of A.", "1", "X"),
            Output("mass_result", "Mass of catalyst in the reactor.", "kg", "W"),
            Output("activity_exit", "Activity of the catalyst that leaves.", "1", "a_e"),
            Output("conversion_fresh", "Conversion without decay.", "1", "X_0"),
            Output("residence_time", "Time of the catalyst in the reactor.", "min", "t_s"),
            Output("effective_mass", "Mass of fresh catalyst with the same effect.", "kg", "W_e"),
        ),
        formulas=(
            "da/dW = −(k_d/U_s)·a^m_d, a(0) = 1",
            "W_e = ∫a dW, ∫dX/(1 − X)^n = (r_0/F_A0)·W_e",
            "t_s = W/U_s",
        ),
        assumptions=(
            ("Plug flow of gas and catalyst in the same direction, one temperature, constant density and pressure."),
            "The decay depends on the activity only, not on the composition of the gas.",
        ),
        limitations=(
            "Gas with a change of moles or a large pressure loss needs the full balance.",
            (
                "Against the flow the fresh catalyst meets the converted gas and the result differs for orders other "
                "than 1."
            ),
        ),
        sources=(
            CATALYSIS_CHAPTER,
            own(
                "Moving bed with decay in closed form",
                "The decay integrated over the catalyst and put into the design equation.",
            ),
        ),
        related=(
            "mechanical/U-2202",
            "mechanical/U-6108",
            "mechanical/U-3206",
        ),
        formula=_formula,
    )
)
