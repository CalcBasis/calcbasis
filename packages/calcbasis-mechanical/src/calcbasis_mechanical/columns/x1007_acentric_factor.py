"""mechanical/X-1007 — acentric factor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import ZERO, positive, scope_error, temperature, value_error
from .x1003_corresponding_states_vapor_pressure import LK, lee_kesler

CALC_ID = "mechanical/X-1007"


DEFINITION = Source(
    title="The volumetric and thermodynamic properties of fluids. II. Compressibility factor, vapor pressure and entropy of vaporization",
    publisher="K. S. Pitzer, D. Z. Lippmann, R. F. Curl, C. M. Huggins, D. E. Petersen, Journal of the American Chemical Society 77, 3433-3440",
    year=1955,
    license_status="method_cited",
    url="https://doi.org/10.1021/ja01618a002",
    note="Definition checked against the documentation of the open-source library chemicals.",
)


def _formula(v, ctx):
    tc, pc = v["critical_temperature"], v["critical_pressure"]
    ta, tb = v["temperature_a"] + ZERO, v["temperature_b"] + ZERO
    pa, pb = v["pressure_a"], v["pressure_b"]
    if not (0.3 * tc <= min(ta, tb) and max(ta, tb) <= 0.99 * tc):
        raise scope_error(
            CALC_ID, "a point lies outside 0.3 to 0.99 of the critical temperature.", "Take points nearer to 0.7."
        )
    if abs(ta - tb) < 1.0 or (tb - ta) * (pb - pa) <= 0.0 or max(pa, pb) >= pc:
        raise value_error(
            CALC_ID,
            "the two points do not form a vapour pressure curve.",
            "The hotter point has the higher pressure, below the critical one, and is at least 1 K away.",
        )
    t7 = 0.7 * tc
    p7 = math.exp(math.log(pa) + math.log(pb / pa) * (1.0 / ta - 1.0 / t7) / (1.0 / ta - 1.0 / tb))
    singles = []
    for t, p in ((ta, pa), (tb, pb)):
        f0, f1 = lee_kesler(t / tc)
        singles.append((math.log(p / pc) - f0) / f1)
    omega = -math.log10(p7 / pc) - 1.0
    if not (min(ta, tb) <= t7 <= max(ta, tb)) and min(abs(ta - t7), abs(tb - t7)) > 0.05 * tc:
        ctx.warn("extrapolated", "Both points lie on one side, away from 0.7 of the critical temperature.")
    if max(omega, *singles) - min(omega, *singles) > 0.05:
        ctx.warn("spread", "The values differ by more than 0.05: check the data, or the substance is strongly polar.")
    return {
        "acentric_factor": omega,
        "reference_temperature": t7 - ZERO,
        "reference_pressure": p7,
        "acentric_lk_a": singles[0],
        "acentric_lk_b": singles[1],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Acentric factor from vapour pressures",
        version="1.0.0",
        summary=(
            "Acentric factor of a substance from its definition, with the vapour pressure at 0.7 of the critical "
            "temperature taken from two points of the vapour pressure curve, and from each point alone by the "
            "equation of Lee and Kesler."
        ),
        keywords=(
            "acentric factor definition",
            "acentric factor from vapour pressure data",
            "Pitzer acentric factor",
            "omega for equation of state",
            "偏心因子 计算",
            "偏心因子 定义",
            "由蒸气压求偏心因子",
            "Pitzer 偏心因子",
        ),
        inputs=(
            Param(
                "critical_temperature", "Critical temperature.", unit="K", symbol="T_c", hard_min=1.0, hard_max=5000.0
            ),
            positive("critical_pressure", "Critical pressure.", "kPa", "P_c"),
            temperature("temperature_a", "Temperature of the first point.", "t_a"),
            positive("pressure_a", "Vapour pressure at the first point.", "kPa", "p_a"),
            temperature("temperature_b", "Temperature of the second point.", "t_b"),
            positive("pressure_b", "Vapour pressure at the second point.", "kPa", "p_b"),
        ),
        outputs=(
            Output("acentric_factor", "Acentric factor from the definition.", "1", "ω"),
            Output("reference_temperature", "0.7 of the critical temperature.", "degC", "t_7"),
            Output("reference_pressure", "Vapour pressure there.", "kPa", "p_7"),
            Output("acentric_lk_a", "Acentric factor after Lee and Kesler from the first point.", "1", "ω_a"),
            Output("acentric_lk_b", "Acentric factor after Lee and Kesler from the second point.", "1", "ω_b"),
        ),
        formulas=(
            "T_7 = 0.7·T_c",
            "ln p_7 = ln p_a + (ln p_b − ln p_a)·(1/T_a − 1/T_7)/(1/T_a − 1/T_b)",
            "ω = −log10(p_7/P_c) − 1",
            "ω_a = [ln(p_a/P_c) − f_0(T_a/T_c)]/f_1(T_a/T_c), ω_b likewise",
            "f_0 = 5.92714 − 6.09648/T_r − 1.28862·ln T_r + 0.169347·T_r^6",
            "f_1 = 15.2518 − 15.6875/T_r − 13.4721·ln T_r + 0.43577·T_r^6",
        ),
        assumptions=(
            "A pure substance.",
            "Between the points the logarithm of the vapour pressure is a straight line over 1/T.",
        ),
        limitations=(
            (
                "The straight line is good when the points lie close to 0.7 of the critical temperature or on both "
                "sides of it; far away it is an extrapolation."
            ),
            (
                "An error of 1 % of the vapour pressure or of the critical pressure changes the result by about "
                "0.004, but 1 % of the critical temperature by some 0.03 to 0.05."
            ),
        ),
        sources=(
            DEFINITION,
            LK,
        ),
        related=(
            "mechanical/X-1001",
            "mechanical/X-1003",
            "mechanical/X-1301",
            "mechanical/X-1305",
        ),
        formula=_formula,
    )
)
