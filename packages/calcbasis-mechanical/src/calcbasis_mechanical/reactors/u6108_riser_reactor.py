"""mechanical/U-6108 — riser reactor with coking catalyst."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CATALYSIS_CHAPTER, bisect, exp_or_zero, missing, one_of, own, positive, scope_error

CALC_ID = "mechanical/U-6108"


def _formula(v, ctx):
    n = v["order"]
    gas = v["gas_velocity"]
    solid = v["particle_velocity"] or gas
    coking = v["decay"] == "coking"
    k = v["coking_factor"] if coking else v["decay_constant"]
    if k is None:
        name = "coking_factor" if coking else "decay_constant"
        raise missing(CALC_ID, f"this decay law needs {name}.", f"Give {name}.")
    rate = v["initial_rate"] / v["concentration"] * solid / gas

    def effective(t: float) -> float:
        if not coking:
            return -math.expm1(-k * t) / k
        root = k * math.sqrt(t)
        # Series for small times, where the difference would lose its digits.
        return t * (1.0 - 2.0 * root / 3.0 + root**2 / 2.0) if root < 1e-4 else 2.0 * (root - math.log1p(root)) / k**2

    def reached(time: float) -> float:
        g, q = rate * time, 1.0 - n
        if abs(q * g) < 1e-12:
            return -math.expm1(-g)
        return 1.0 if q * g >= 1.0 else -math.expm1(math.log1p(-q * g) / q)

    if one_of(CALC_ID, v, ("length", "conversion")) == "conversion":
        x = v["conversion"]
        log = math.log1p(-x)
        need = (-log if abs((1.0 - n) * log) < 1e-12 else -math.expm1((1.0 - n) * log) / (1.0 - n)) / rate
        if not coking and need * k >= 1.0 - 1e-12:
            raise scope_error(CALC_ID, "the catalyst is spent before the conversion is reached.", "Use more catalyst.")
        high = need
        while effective(high) < need:
            high *= 2.0
        time = bisect(lambda t: effective(t) - need, 0.0, high)
    else:
        time = v["length"] / solid
        x = reached(effective(time))
    return {
        "conversion_result": x,
        "length_result": time * solid,
        "activity_top": 1.0 / (1.0 + k * math.sqrt(time)) if coking else exp_or_zero(-k * time),
        "conversion_fresh": reached(time),
        "contact_time": time,
        "mean_activity": effective(time) / time,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Riser reactor with a catalyst that cokes: conversion and length",
        version="1.0.0",
        summary=(
            "Conversion along a riser in which the gas carries the catalyst up while it cokes or decays within "
            "seconds, or the length for a conversion, with the activity at the top."
        ),
        keywords=(
            "riser reactor",
            "straight through transport reactor",
            "STTR",
            "catalytic cracking riser",
            "coking within seconds",
            "提升管反应器",
            "催化裂化",
            "输送床",
            "结焦失活",
            "停留时间几秒",
        ),
        inputs=(
            positive(
                "initial_rate", "Rate per volume of riser with fresh catalyst at the inlet.", "mol/(m**3*s)", "r_0"
            ),
            Param("order", "Order of the reaction in A.", unit="1", symbol="n", hard_min=0.0, hard_max=4.0),
            positive("concentration", "Concentration of A at the inlet.", "mol/m**3", "C_A0"),
            positive("gas_velocity", "Velocity of the gas in the riser.", "m/s", "u_g"),
            positive(
                "particle_velocity",
                "Velocity of the catalyst.",
                "m/s",
                "u_p",
                required=False,
                default_reason="that of the gas",
            ),
            Param(
                "decay",
                "exponential: a = exp(−k_d·t). coking: a = 1/(1 + A_c·√t).",
                kind="choice",
                choices=("exponential", "coking"),
                default="coking",
                default_reason="form for coke in the source",
            ),
            positive("decay_constant", "Decay constant, for exponential.", "1/s", "k_d", required=False),
            positive("coking_factor", "Factor of √t with t in s, for coking.", "1", "A_c", required=False),
            positive("length", "Length of the riser. Give this or the conversion.", "m", "L_g", required=False),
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
            Output("conversion_result", "Conversion of A at the top.", "1", "X"),
            Output("length_result", "Length of the riser.", "m", "L"),
            Output("activity_top", "Activity of the catalyst at the top.", "1", "a_e"),
            Output("conversion_fresh", "Conversion without decay.", "1", "X_0"),
            Output("contact_time", "Time of the catalyst in the riser.", "s", "t_p"),
            Output("mean_activity", "Mean activity along the riser.", "1", "a_m"),
        ),
        formulas=(
            "t = z/u_p, a = exp(−k_d·t) or 1/(1 + A_c·√t)",
            "I(t) = ∫a dt = [1 − exp(−k_d·t)]/k_d or (2/A_c)·[√t − ln(1 + A_c·√t)/A_c]",
            "∫dX/(1 − X)^n = (r_0/C_A0)·(u_p/u_g)·I(t_p), t_p = L/u_p",
        ),
        assumptions=(
            (
                "Plug flow of gas and catalyst, one temperature, constant velocities and catalyst density along the "
                "riser."
            ),
        ),
        limitations=(
            "Cracking makes more moles: the gas speeds up along the riser and the conversion is lower than here.",
            "At the foot of the riser the catalyst is slower and denser; this zone is not covered.",
            "The order of cracking of a mixture is an average, not that of one reaction.",
        ),
        sources=(
            CATALYSIS_CHAPTER,
            own(
                "Riser with decay in closed form",
                "The activity integrated over the time of the catalyst and put into the design equation.",
            ),
        ),
        related=(
            "mechanical/U-2202",
            "mechanical/U-6107",
            "mechanical/U-3201",
        ),
        formula=_formula,
    )
)
