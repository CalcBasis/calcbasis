"""mechanical/U-3003 — batch reactor with a given course of the temperature."""

from __future__ import annotations

import math
from itertools import pairwise

from calcbasis import Calculation, Output, Param, register

from ._common import GAS_CONSTANT, LECTURE_RATES, ZERO, exp_or_zero, nonnegative, own, rising, scope_error, temperature
from ._kinetics import CONCENTRATION, ORDER, RATE_CONSTANTS, RateLaw
from ._thermal import gauss

CALC_ID = "mechanical/U-3003"


def _formula(v, ctx):
    law = RateLaw(CALC_ID, v)
    rows = v["history"]
    times = [r["time"] for r in rows]
    rising(CALC_ID, times, "time")
    slope = 1000.0 * v["activation_energy"] / GAS_CONSTANT
    reference = v["reference_temperature"] + ZERO

    def exponent(t: float) -> float:
        return slope * (1.0 / reference - 1.0 / t)

    peak = max(exponent(r["temperature"] + ZERO) for r in rows)
    if peak > 600.0:
        raise scope_error(CALC_ID, "the rate constant leaves the range of numbers.", "Check the temperatures.")
    same = 0.0
    for a, b in pairwise(rows):
        t0, t1 = a["temperature"] + ZERO, b["temperature"] + ZERO
        # Panels so short that the exponent changes little in each of them.
        panels = min(400, 4 + int(abs(exponent(t1) - exponent(t0)) * 4.0))
        same += (b["time"] - a["time"]) * gauss(
            lambda z, t0=t0, t1=t1: exp_or_zero(exponent(t0 + z * (t1 - t0))), 0.0, 1.0, panels
        )
    duration = times[-1] - times[0]
    x = law.conversion(law.speed * same)
    out = {
        "conversion": x,
        "concentration_end": law.c0 * (1.0 - x),
        "equivalent_time": same,
        "duration": duration,
        "highest_rate_factor": exp_or_zero(peak),
    }
    if slope > 0.0 and same > 0.0:
        inverse = 1.0 / reference - math.log(same / duration) / slope
        if inverse > 1.0 / 5000.0:
            out["equivalent_temperature"] = 1.0 / inverse - ZERO
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Batch conversion with a temperature that changes over time",
        version="1.0.0",
        summary=(
            "Conversion in a batch reactor whose temperature follows a measured or planned course, from the "
            "Arrhenius equation, and the time at a constant reference temperature that has the same effect."
        ),
        keywords=(
            "temperature profile batch",
            "non-isothermal batch",
            "equivalent time at temperature",
            "heat-up and cool-down reaction",
            "thermal history conversion",
            "变温间歇反应",
            "温度曲线",
            "升温过程转化率",
            "等效反应时间",
            "升降温过程",
        ),
        inputs=(
            Param(
                "history",
                "Course of the temperature, straight lines between the points.",
                kind="table",
                min_rows=2,
                max_rows=60,
                fields=(
                    nonnegative("time", "Time since the start.", "min", "θ_i"),
                    temperature("temperature", "Temperature of the content.", "t_i"),
                ),
            ),
            ORDER,
            *RATE_CONSTANTS,
            temperature(
                "reference_temperature", "Temperature at which the rate constant or the initial rate holds.", "t_R"
            ),
            nonnegative("activation_energy", "Activation energy.", "kJ/mol", "E_a"),
            CONCENTRATION,
        ),
        outputs=(
            Output("conversion", "Conversion at the end.", "1", "X"),
            Output("concentration_end", "Concentration of A at the end.", "mol/L", "C_A"),
            Output("equivalent_time", "Time at the reference temperature with the same conversion.", "min", "t_e"),
            Output("duration", "Length of the course.", "min", "t_g"),
            Output(
                "equivalent_temperature",
                "Constant temperature that gives the same conversion in the same time.",
                "degC",
                "t_c",
            ),
            Output("highest_rate_factor", "Highest rate constant over that at the reference temperature.", "1", "f_h"),
        ),
        formulas=(
            "t_e = ∫ exp[(E_a/R)·(1/T_R − 1/T(t))] dt",
            "∫ dX/(1 − X)^n = s·t_e, s = k·C_A0^(n−1) = r_0/C_A0",
            "1/T_c = 1/T_R − (R/E_a)·ln(t_e/t_g)",
        ),
        assumptions=(
            "One reaction with the same activation energy over the whole range, constant volume, well mixed.",
            "The temperature is given: the heat of the reaction is already contained in the course.",
        ),
        limitations=(
            "Between points far apart the straight line can miss a peak that counts for most of the conversion.",
            "For a course that is not known use the calculation of the adiabatic or the cooled batch.",
        ),
        sources=(
            LECTURE_RATES,
            own(
                "Time at a reference temperature",
                "The rate law splits into a part with the temperature and one with the conversion, so the course enters by one integral.",
            ),
        ),
        related=(
            "mechanical/U-3001",
            "mechanical/U-5006",
            "mechanical/U-2001",
        ),
        formula=_formula,
    )
)
