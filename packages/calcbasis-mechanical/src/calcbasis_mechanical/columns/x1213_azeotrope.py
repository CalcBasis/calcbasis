"""mechanical/X-1213 — azeotrope of two components."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._activity import ACTIVITY, CONSTANTS, MODEL, check_constants, log_gammas, splits
from ._antoine import ANTOINE, BASIS, antoine, constants
from ._common import bisect, one_of, positive, scope_error, temperature

CALC_ID = "mechanical/X-1213"


def _formula(v, ctx):
    name = one_of(CALC_ID, v, "pressure", "temperature")
    model, a12, a21 = v["model"], v["constant_12"], v["constant_21"]
    check_constants(CALC_ID, model, a12, a21)
    first, second = antoine(CALC_ID, v, suffix="1"), antoine(CALC_ID, v, suffix="2")

    def boiling(x):
        if name == "temperature":
            return v["temperature"]
        logs = log_gammas(model, a12, a21, x)
        ends = [
            fluid.temperature(v["pressure"] * math.exp(-log)) for fluid, log in zip((first, second), logs, strict=True)
        ]

        def excess(t):
            both = zip((x, 1.0 - x), (first, second), logs, strict=True)
            return sum(part * math.exp(log) * fluid.pressure(t) for part, fluid, log in both) - v["pressure"]

        return bisect(excess, min(ends), max(ends), 80) if ends[0] != ends[1] else ends[0]

    def balance(x):
        t = boiling(x)
        log1, log2 = log_gammas(model, a12, a21, x)
        return log1 + first.log_pressure(t) - log2 - second.log_pressure(t)

    grid = [i / 200.0 for i in range(201)]
    logs = [balance(x) for x in grid]
    out = {"dilute_volatility_1": math.exp(logs[0]), "dilute_volatility_2": math.exp(logs[-1])}
    if max(abs(log) for log in logs) < 1e-12:
        raise scope_error(CALC_ID, "the two components are the same.", "Check the constants.")
    found = [i for i in range(200) if logs[i] * logs[i + 1] < 0.0 or (logs[i] == 0.0 and i)]
    if not found:
        ctx.warn("no_azeotrope", "The relative volatility does not pass 1: there is no azeotrope at this state.")
        return out
    if len(found) > 1:
        ctx.warn("several", "The constants give more than one azeotrope; the first one is shown.")
    i = found[0]
    sign = 1.0 if logs[i] < 0.0 or (logs[i] == 0.0 and logs[i + 1] > 0.0) else -1.0
    x = bisect(lambda x: sign * balance(x), grid[i], grid[i + 1], 60)
    t = boiling(x)
    pressure = math.exp(log_gammas(model, a12, a21, x)[0]) * first.pressure(t)
    ends = sorted((first.temperature(pressure), second.temperature(pressure)))
    out.update(azeotrope_fraction=x, azeotrope_temperature=t, azeotrope_pressure=pressure)
    out["boiling_shift"] = t - ends[0] if t < ends[0] else t - ends[1]
    if splits(model, a12, a21):
        ctx.warn("two_liquids", "With these constants the liquid splits in two over part of the range.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Azeotrope of a binary mixture: composition, temperature and pressure",
        version="1.0.0",
        summary=(
            "Whether two components form an azeotrope at a pressure or a temperature, with its composition and "
            "boiling point, from the constants of an activity equation and of the Antoine equation."
        ),
        keywords=(
            "azeotrope composition",
            "azeotropic point calculation",
            "minimum boiling azeotrope",
            "maximum boiling azeotrope",
            "relative volatility equal to one",
            "does a mixture form an azeotrope",
            "共沸点",
            "共沸组成",
            "恒沸物",
            "最低共沸物",
            "最高共沸物",
            "相对挥发度等于1",
        ),
        inputs=(
            MODEL,
            *CONSTANTS,
            *constants("1", " of component 1"),
            *constants("2", " of component 2"),
            *BASIS,
            positive("pressure", "Absolute pressure.", "kPa", "P", required=False),
            temperature("temperature", "Temperature.", "t", required=False),
        ),
        outputs=(
            Output("azeotrope_fraction", "Mole fraction of component 1 in the azeotrope.", "1", "x_a"),
            Output("azeotrope_temperature", "Boiling point of the azeotrope.", "degC", "t_a"),
            Output("azeotrope_pressure", "Pressure of the azeotrope.", "kPa", "P_a"),
            Output(
                "boiling_shift",
                (
                    "How far the azeotrope boils below the lower boiling component (negative) or above the higher boiling "
                    "one (positive) at its pressure."
                ),
                "K",
                "Δt_a",
            ),
            Output(
                "dilute_volatility_1",
                "Relative volatility of component 1 to 2 where the liquid is almost pure component 2.",
                "1",
                "α_0",
            ),
            Output(
                "dilute_volatility_2",
                "Relative volatility of component 1 to 2 where the liquid is almost pure component 1.",
                "1",
                "α_1",
            ),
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
            "log p_i = A_i − B_i/(T + C_i)",
            "α(x_1) = γ_1·p_1/(γ_2·p_2) at the boiling point of the liquid; α_0 = α(0), α_1 = α(1)",
            "x_a: α(x_a) = 1",
            "P_a = γ_1(x_a)·p_1(t_a) = γ_2(x_a)·p_2(t_a)",
            "Δt_a = t_a − min(t_1, t_2) or t_a − max(t_1, t_2) at P_a",
        ),
        assumptions=(
            "Ideal gas as vapour; the constants of the activity equation do not change with temperature.",
            "One liquid phase.",
        ),
        limitations=(
            "A small error of the constants moves the azeotrope a lot when the boiling points are close.",
            (
                "If the liquid splits in two, the real azeotrope is a heterogeneous one and lies elsewhere; the "
                "calculation warns."
            ),
            "More than one azeotrope is rare; the first from the side of component 2 is given, with a warning.",
        ),
        sources=(
            ACTIVITY,
            ANTOINE,
        ),
        related=(
            "mechanical/X-1207",
            "mechanical/X-2301",
            "mechanical/X-1203",
            "mechanical/S-4012",
        ),
        formula=_formula,
    )
)
