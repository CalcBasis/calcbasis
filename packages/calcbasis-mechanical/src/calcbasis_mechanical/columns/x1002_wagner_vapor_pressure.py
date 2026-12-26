"""mechanical/X-1002 — vapour pressure by the Wagner equation."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import ZERO, bisect, positive, scope_error, temperature

CALC_ID = "mechanical/X-1002"


WAGNER = Source(
    title="New vapour pressure measurements for argon and nitrogen and a new method for establishing rational vapour pressure equations",
    publisher="W. Wagner, Cryogenics 13, 470-482",
    year=1973,
    license_status="method_cited",
    url="https://doi.org/10.1016/0011-2275(73)90003-9",
    note=("Both forms checked against the documentation and the source code of the open-source library chemicals."),
)


POWERS = {"2.5-5": (1.0, 1.5, 2.5, 5.0), "3-6": (1.0, 1.5, 3.0, 6.0)}


def _formula(v, ctx):
    tc, pc = v["critical_temperature"], v["critical_pressure"]
    terms = list(
        zip((v["constant_a"], v["constant_b"], v["constant_c"], v["constant_d"]), POWERS[v["form"]], strict=True)
    )
    tr = (v["temperature"] + ZERO) / tc
    if not 0.25 <= tr <= 1.0:
        raise scope_error(
            CALC_ID,
            f"the reduced temperature is {tr:.3g}; the equation is meant for about 0.25 to 1.",
            "Above the critical temperature there is no vapour pressure.",
        )

    def log(x):
        return sum(c * (1.0 - x) ** n for c, n in terms) / x

    def rise(x):
        return -(sum(c * n * (1.0 - x) ** (n - 1.0) for c, n in terms) + log(x)) / x

    grid = [0.25 + 0.0075 * i for i in range(101)]
    if any(rise(x) <= 0.0 for x in grid if x >= min(tr, 0.4)):
        raise scope_error(
            CALC_ID,
            "with these constants the pressure does not rise with temperature.",
            "Check the form and the signs of the constants.",
        )
    out = {"vapor_pressure": pc * math.exp(log(tr)), "reduced_temperature": tr, "slope": rise(tr) / tc}
    if v["pressure"] is not None:
        aim = math.log(v["pressure"] / pc)
        low = min(tr, 0.4)
        if not log(low) <= aim <= 0.0:
            raise scope_error(
                CALC_ID, "there is no boiling point at this pressure in the range.", "Stay below the critical pressure."
            )
        out["boiling_temperature"] = bisect(lambda x: log(x) - aim, low, 1.0, 100) * tc - ZERO
    if tr < 0.45:
        ctx.warn("low_temperature", "Far below the normal boiling point: check the lowest temperature of the fit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vapour pressure and boiling point from the Wagner equation",
        version="1.0.0",
        summary=(
            "Vapour pressure of a pure liquid up to its critical point from four Wagner constants, with the "
            "boiling point at a pressure and the slope of the curve."
        ),
        keywords=(
            "Wagner equation",
            "Wagner vapour pressure constants",
            "vapour pressure up to the critical point",
            "PPDS vapour pressure equation",
            "瓦格纳方程",
            "Wagner 方程 蒸气压",
            "临界点附近 饱和蒸气压",
            "Wagner 常数",
        ),
        inputs=(
            Param(
                "form",
                "Powers of the third and fourth term, as given with the constants.",
                kind="choice",
                choices=("2.5-5", "3-6"),
            ),
            Param(
                "critical_temperature",
                "Critical temperature that belongs to the constants.",
                unit="K",
                symbol="T_c",
                hard_min=1.0,
                hard_max=5000.0,
            ),
            positive("critical_pressure", "Critical pressure that belongs to the constants.", "kPa", "P_c"),
            Param("constant_a", "First constant.", symbol="A", hard_min=-50.0, hard_max=0.0),
            Param("constant_b", "Second constant.", symbol="B", hard_min=-50.0, hard_max=50.0),
            Param("constant_c", "Third constant.", symbol="C", hard_min=-50.0, hard_max=50.0),
            Param("constant_d", "Fourth constant.", symbol="D", hard_min=-200.0, hard_max=200.0),
            temperature("temperature", "Temperature.", "t"),
            positive("pressure", "Pressure for which the boiling point is wanted.", "kPa", "P", required=False),
        ),
        outputs=(
            Output("vapor_pressure", "Vapour pressure.", "kPa", "p_s"),
            Output("reduced_temperature", "Temperature over critical temperature.", "1", "T_r"),
            Output("slope", "Relative rise of the vapour pressure per kelvin.", "1/K", "s_p"),
            Output("boiling_temperature", "Boiling point at the pressure.", "degC", "t_P"),
        ),
        formulas=(
            "T_r = T/T_c, τ = 1 − T_r",
            "2.5-5: ln(p_s/P_c) = (A·τ + B·τ^1.5 + C·τ^2.5 + D·τ^5)/T_r",
            "3-6: ln(p_s/P_c) = (A·τ + B·τ^1.5 + C·τ^3 + D·τ^6)/T_r",
            "s_p = d(ln p_s)/dT",
            "t_P: p_s(t_P) = P",
        ),
        assumptions=(
            "A pure substance between its triple point and its critical point.",
            "Critical temperature and pressure are those used when the constants were fitted.",
        ),
        limitations=(
            "Constants of one form give wrong pressures in the other form.",
            "Below the lowest temperature of the fit the equation is only an extrapolation.",
        ),
        sources=(WAGNER,),
        related=(
            "mechanical/X-1001",
            "mechanical/X-1003",
            "mechanical/X-1004",
            "mechanical/X-1005",
        ),
        formula=_formula,
    )
)
