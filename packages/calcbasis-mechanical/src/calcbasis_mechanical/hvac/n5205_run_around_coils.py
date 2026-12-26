"""mechanical/N-5205 — heat recovery with run-around coils."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, scope_error

CALC_ID = "mechanical/N-5205"


def _effect(conductance: float, a: float, b: float) -> float:
    """Heat per kelvin of the difference of the inlet temperatures, counterflow."""
    small, ratio = min(a, b), min(a, b) / max(a, b)
    units = conductance / small
    if 1.0 - ratio < 1e-9:
        return small * units / (1.0 + units)
    drop = math.exp(-min(units * (1.0 - ratio), 700.0))
    return small * (1.0 - drop) / (1.0 - ratio * drop)


def _formula(v, ctx):
    t1, t3 = v["outdoor_temperature"], v["exhaust_temperature"]
    if t1 == t3:
        raise scope_error(CALC_ID, "both air streams have the same temperature.", "There is nothing to recover.")
    fresh = 1.006 * v["fresh_flow"]
    exhaust = 1.006 * (v["fresh_flow"] if v["exhaust_flow"] is None else v["exhaust_flow"])

    def passed(loop: float) -> tuple[float, float, float]:
        a, b = _effect(v["fresh_conductance"], fresh, loop), _effect(v["exhaust_conductance"], exhaust, loop)
        return 1.0 / (1.0 / a + 1.0 / b - 1.0 / loop), a, b

    low, high = math.log(0.01 * min(fresh, exhaust)), math.log(100.0 * max(fresh, exhaust))
    for _ in range(90):  # one maximum: ternary search on the logarithm
        x, y = low + (high - low) / 3.0, high - (high - low) / 3.0
        if passed(math.exp(x))[0] < passed(math.exp(y))[0]:
            low = x
        else:
            high = y
    best = math.exp(0.5 * (low + high))
    loop = best if v["loop_flow"] is None else v["loop_heat"] * v["loop_flow"]
    per_kelvin, a, b = passed(loop)
    signed = per_kelvin * (t3 - t1)
    near_fresh, near_exhaust = t1 + signed / a, t3 - signed / b
    cold = min(near_fresh, near_exhaust)
    out = {
        "heat": abs(signed),
        "efficiency": per_kelvin / fresh,
        "fresh_outlet": t1 + signed / fresh,
        "exhaust_outlet": t3 - signed / exhaust,
        "loop_warm": max(near_fresh, near_exhaust),
        "loop_cold": cold,
        "fresh_effectiveness": a / min(fresh, loop),
        "exhaust_effectiveness": b / min(exhaust, loop),
        "loop_flow_used": loop / v["loop_heat"],
        "best_loop_flow": best / v["loop_heat"],
        "best_efficiency": passed(best)[0] / fresh,
    }
    if v["freezing_temperature"] is not None and min(cold, t1) <= v["freezing_temperature"]:
        ctx.warn("loop_freezes", "The liquid can freeze at the cold side. Use a stronger brine.")
    if t3 > t1 and cold < 0.0:
        ctx.warn("ice_on_coil", "The loop enters the exhaust coil below 0 °C. Condensate can freeze there.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Run-around coils: heat recovery efficiency and best flow of the loop",
        version="1.0.0",
        summary=(
            "Heat recovered by two coils joined by a loop of water or brine between exhaust air and fresh air: "
            "efficiency, air and loop temperatures, and the flow of the loop that recovers most."
        ),
        keywords=(
            "run-around coil",
            "coil energy recovery loop",
            "glycol heat recovery",
            "two coil heat recovery",
            "loop flow optimum",
            "heat recovery effectiveness",
            "盘管环路式热回收",
            "中间热媒热回收",
            "乙二醇热回收",
            "液体循环式热回收",
            "热回收效率",
        ),
        inputs=(
            Param(
                "outdoor_temperature",
                "Fresh air before its coil.",
                unit="degC",
                symbol="t_1",
                hard_min=-60.0,
                hard_max=60.0,
            ),
            Param(
                "exhaust_temperature",
                "Exhaust air before its coil.",
                unit="degC",
                symbol="t_3",
                hard_min=-20.0,
                hard_max=100.0,
            ),
            Param(
                "fresh_flow",
                "Mass flow of the fresh air.",
                unit="kg/s",
                symbol="m_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "exhaust_flow",
                "Mass flow of the exhaust air; equal to the fresh air if left out.",
                unit="kg/s",
                symbol="m_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "fresh_conductance",
                "Conductance of the coil in the fresh air: coefficient times surface.",
                unit="kW/K",
                symbol="U_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "exhaust_conductance",
                "Conductance of the coil in the exhaust air.",
                unit="kW/K",
                symbol="U_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loop_flow",
                "Mass flow of the loop; the best one if left out.",
                unit="kg/s",
                symbol="m_l",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "loop_heat",
                "Specific heat of the liquid in the loop: water 4.19, a brine with 30 % glycol about 3.7.",
                unit="kJ/(kg*K)",
                symbol="c_l",
                hard_min=1.5,
                hard_max=5.0,
            ),
            Param(
                "freezing_temperature",
                "Freezing temperature of the liquid.",
                unit="degC",
                symbol="t_z",
                hard_min=-80.0,
                hard_max=5.0,
                required=False,
            ),
        ),
        outputs=(
            Output("heat", "Heat recovered.", "kW", "Q"),
            Output("efficiency", "Temperature efficiency on the side of the fresh air.", "1", "η_t"),
            Output("fresh_outlet", "Fresh air behind its coil.", "degC", "t_2"),
            Output("exhaust_outlet", "Exhaust air behind its coil.", "degC", "t_4"),
            Output("loop_warm", "Warm side of the loop.", "degC", "t_lw"),
            Output("loop_cold", "Cold side of the loop.", "degC", "t_lc"),
            Output("fresh_effectiveness", "Effectiveness of the coil in the fresh air.", "1", "ε_f"),
            Output("exhaust_effectiveness", "Effectiveness of the coil in the exhaust air.", "1", "ε_e"),
            Output("loop_flow_used", "Flow of the loop.", "kg/s", "m_lu"),
            Output("best_loop_flow", "Flow of the loop that recovers most.", "kg/s", "m_lb"),
            Output("best_efficiency", "Efficiency with that flow.", "1", "η_b"),
        ),
        formulas=(
            "C_f = 1.006·m_f, C_e = 1.006·m_e, C_l = c_l·m_lu",
            "ε = [1 − exp(−N·(1 − r))]/[1 − r·exp(−N·(1 − r))] for each coil",
            "N = U/C_min, r = C_min/C_max",
            "X = 1/(ε_f·min(C_f, C_l)) + 1/(ε_e·min(C_e, C_l)) − 1/C_l",
            "Q = |t_3 − t_1|/X",
            "η_t = Q/(C_f·|t_3 − t_1|)",
            "t_2 = t_1 ± Q/C_f, t_4 = t_3 ∓ Q/C_e",
            "t_lw, t_lc = t_1 ± Q/(ε_f·min(C_f, C_l)), t_3 ∓ Q/(ε_e·min(C_e, C_l))",
            "η_b = max(η_t) over m_l, at m_lb",
        ),
        assumptions=(
            "Both coils work in counterflow and without condensation. The pipes of the loop lose no heat.",
            "The conductances do not change with the flow of the loop.",
        ),
        limitations=(
            "With condensation in the exhaust coil more heat is recovered; the result is on the safe side.",
            ("A slower loop also lowers the heat transfer in the tubes. Find the conductances for the flow you use."),
            "Below 0 °C on the cold side of the loop the exhaust coil can ice up.",
            ("EU rules ask for at least 68 % from non-residential units with run-around coils: see mechanical/N-5212."),
        ),
        sources=(
            own(
                "Two heat exchangers in series with a loop",
                "Each coil passes ε·C_min times the difference of its inlet temperatures; the loop carries the same heat as C_l times its temperature difference.",
            ),
        ),
        related=(
            "mechanical/N-5202",
            "mechanical/N-5203",
            "mechanical/V-9006",
        ),
        formula=_formula,
    )
)
