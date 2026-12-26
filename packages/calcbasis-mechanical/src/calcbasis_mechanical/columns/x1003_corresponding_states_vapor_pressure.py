"""mechanical/X-1003 — vapour pressure from the critical point."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import ZERO, bisect, one_of, positive, scope_error, temperature

CALC_ID = "mechanical/X-1003"


LK = Source(
    title="A generalized thermodynamic correlation based on three-parameter corresponding states",
    publisher="B. I. Lee, M. G. Kesler, AIChE Journal 21, 510-527",
    year=1975,
    license_status="method_cited",
    url="https://doi.org/10.1002/aic.690210313",
    note="Constants checked against the documentation of the open-source library chemicals.",
)
AW = Source(
    title="Vapour pressures up to their critical temperatures of normal alkanes and 1-alkanols",
    publisher="D. Ambrose, J. Walton, Pure and Applied Chemistry 61, 1395-1403",
    year=1989,
    license_status="method_cited",
    url="https://doi.org/10.1351/pac198961081395",
    note="Constants checked against the documentation of the open-source library chemicals.",
)


def lee_kesler(tr: float) -> tuple[float, float]:
    log, sixth = math.log(tr), tr**6
    return (
        5.92714 - 6.09648 / tr - 1.28862 * log + 0.169347 * sixth,
        15.2518 - 15.6875 / tr - 13.4721 * log + 0.43577 * sixth,
    )


def ambrose_walton(tr: float, omega: float) -> float:
    """ln(p/P_c)."""
    tau = 1.0 - tr
    powers = (tau, tau**1.5, tau**2.5, tau**5)
    rows = (
        (-5.97616, 1.29874, -0.60394, -1.06841),
        (-5.03365, 1.11505, -5.41217, -7.46628),
        (-0.64771, 2.41539, -4.26979, 3.25259),
    )
    terms = [sum(c * p for c, p in zip(row, powers, strict=True)) for row in rows]
    return (terms[0] + omega * terms[1] + omega**2 * terms[2]) / tr


def _formula(v, ctx):
    tc, pc = v["critical_temperature"], v["critical_pressure"]
    if one_of(CALC_ID, v, "acentric_factor", "boiling_point") == "acentric_factor":
        omega = v["acentric_factor"]
    else:
        tb = (v["boiling_point"] + ZERO) / tc
        if not 0.3 <= tb < 0.98 or pc <= 101.325:
            raise scope_error(
                CALC_ID,
                "the boiling point does not fit the critical point.",
                "Check the temperatures and the pressure.",
            )
        f0, f1 = lee_kesler(tb)
        omega = (math.log(101.325 / pc) - f0) / f1
        if not -0.5 <= omega <= 1.5:
            raise scope_error(
                CALC_ID,
                f"these data give an acentric factor of {omega:.3g}.",
                "Check boiling point and critical point.",
            )
    tr = (v["temperature"] + ZERO) / tc
    if not 0.3 <= tr <= 1.0:
        raise scope_error(
            CALC_ID,
            f"the reduced temperature is {tr:.3g}; the equations hold from about 0.3 to 1.",
            "Above the critical temperature there is no vapour pressure.",
        )
    f0, f1 = lee_kesler(tr)
    first, second = pc * math.exp(f0 + omega * f1), pc * math.exp(ambrose_walton(tr, omega))
    out = {
        "vapor_pressure_lk": first,
        "vapor_pressure_aw": second,
        "difference": first / second - 1.0,
        "used_acentric_factor": omega,
        "reduced_temperature": tr,
    }
    if v["pressure"] is not None:
        aim = math.log(v["pressure"] / pc)
        if not ambrose_walton(0.3, omega) <= aim <= 0.0:
            raise scope_error(
                CALC_ID, "there is no boiling point at this pressure in the range.", "Stay below the critical pressure."
            )
        out["boiling_temperature"] = bisect(lambda x: ambrose_walton(x, omega) - aim, 0.3, 1.0, 100) * tc - ZERO
    if tr < 0.5:
        ctx.warn("low_temperature", "Reduced temperature below 0.5: the vapour pressure may be off by a large factor.")
    if omega > 0.6:
        ctx.warn("large_acentric", "Acentric factor above 0.6: probably a polar substance; use measured values.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vapour pressure from the critical point and the acentric factor (Lee-Kesler, Ambrose-Walton)",
        version="1.0.0",
        summary=(
            "Vapour pressure of a substance for which no Antoine constants are at hand, by two "
            "corresponding-states equations, from the critical point and the acentric factor or the normal "
            "boiling point; also the boiling point at a pressure."
        ),
        keywords=(
            "Lee-Kesler vapour pressure",
            "Ambrose-Walton equation",
            "corresponding states vapour pressure",
            "estimate vapour pressure from critical constants",
            "acentric factor from boiling point",
            "vapour pressure without Antoine constants",
            "蒸气压估算",
            "临界参数估算蒸气压",
            "对比态法",
            "偏心因子",
            "李-凯斯勒方程",
            "没有安托因常数",
        ),
        inputs=(
            Param(
                "critical_temperature", "Critical temperature.", unit="K", symbol="T_c", hard_min=1.0, hard_max=5000.0
            ),
            positive("critical_pressure", "Critical pressure.", "kPa", "P_c"),
            Param("acentric_factor", "Acentric factor.", symbol="ω", hard_min=-0.5, hard_max=1.5, required=False),
            temperature(
                "boiling_point",
                "Normal boiling point at 101.325 kPa; replaces the acentric factor.",
                "t_b",
                required=False,
            ),
            temperature("temperature", "Temperature.", "t"),
            positive("pressure", "Pressure for which the boiling point is wanted.", "kPa", "P", required=False),
        ),
        outputs=(
            Output("vapor_pressure_lk", "Vapour pressure after Lee and Kesler.", "kPa", "p_L"),
            Output("vapor_pressure_aw", "Vapour pressure after Ambrose and Walton.", "kPa", "p_A"),
            Output("difference", "Difference of the two over the second.", "1", "δ_p"),
            Output("used_acentric_factor", "Acentric factor used.", "1", "ω_u"),
            Output("reduced_temperature", "Temperature over critical temperature.", "1", "T_r"),
            Output("boiling_temperature", "Boiling point at the pressure, after Ambrose and Walton.", "degC", "t_P"),
        ),
        formulas=(
            "T_r = T/T_c, τ = 1 − T_r",
            "ln(p_L/P_c) = f_0 + ω·f_1",
            "f_0 = 5.92714 − 6.09648/T_r − 1.28862·ln T_r + 0.169347·T_r^6",
            "f_1 = 15.2518 − 15.6875/T_r − 13.4721·ln T_r + 0.43577·T_r^6",
            "ln(p_A/P_c) = (g_0 + ω·g_1 + ω^2·g_2)/T_r",
            "g_0 = −5.97616·τ + 1.29874·τ^1.5 − 0.60394·τ^2.5 − 1.06841·τ^5",
            "g_1 = −5.03365·τ + 1.11505·τ^1.5 − 5.41217·τ^2.5 − 7.46628·τ^5",
            "g_2 = −0.64771·τ + 2.41539·τ^1.5 − 4.26979·τ^2.5 + 3.25259·τ^5",
            "from the boiling point: ω = [ln(101.325 kPa/P_c) − f_0(T_b)]/f_1(T_b)",
        ),
        assumptions=(
            "A pure substance between its triple point and its critical point.",
            "Substances behave alike at the same reduced temperature and acentric factor.",
        ),
        limitations=(
            (
                "An estimate: good for hydrocarbons and other substances with weak polarity, poor for acids, alcohols "
                "and other substances with hydrogen bonds."
            ),
            (
                "Below a reduced temperature of about 0.5 the error grows quickly. When boiling points are known, "
                "take mechanical/X-1004."
            ),
        ),
        sources=(
            LK,
            AW,
        ),
        related=(
            "mechanical/X-1001",
            "mechanical/X-1004",
            "mechanical/X-1005",
            "mechanical/X-1301",
        ),
        formula=_formula,
    )
)
