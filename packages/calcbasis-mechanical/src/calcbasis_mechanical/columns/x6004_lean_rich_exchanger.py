"""mechanical/X-6004 — heat exchanger between lean and rich solution."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import one_of, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-6004"


EXCHANGER = own("Heat balance of a counterflow exchanger", "Derived from the heat balances of both solutions.")


def _formula(v, ctx):
    name = one_of(CALC_ID, v, "cold_approach", "hot_approach")
    lean, rich = v["lean_flow"] * v["lean_heat"] / 3.6, v["rich_flow"] * v["rich_heat"] / 3.6  # kW/K
    span = v["lean_inlet"] - v["rich_inlet"]
    if v[name] >= span:
        raise value_error(CALC_ID, "the approach is not smaller than the whole difference.", "Check the temperatures.")
    duty = (lean if name == "cold_approach" else rich) * (span - v[name])
    cold, hot = span - duty / lean, span - duty / rich
    if min(cold, hot) <= 1e-9 * span:
        raise scope_error(
            CALC_ID,
            "the temperatures would cross at the other end.",
            "Take a larger approach, or give that of the end with the smaller flow times specific heat.",
        )
    mean = cold if abs(hot - cold) < 1e-6 * cold else (hot - cold) / math.log(hot / cold)
    out = {
        "duty": duty,
        "lean_outlet": v["rich_inlet"] + cold,
        "rich_outlet": v["lean_inlet"] - hot,
        "other_approach": hot if name == "cold_approach" else cold,
        "mean_difference": mean,
        "conductance": duty / mean,
        "recovery": duty / (min(lean, rich) * span),
    }
    if v["coefficient"] is not None:
        out["area"] = 1000.0 * duty / (mean * v["coefficient"])
    if v["absorber_temperature"] is not None:
        out["cooler_duty"] = lean * (out["lean_outlet"] - v["absorber_temperature"])
        if out["cooler_duty"] < 0.0:
            ctx.warn("no_cooler", "The lean solution is colder than the absorber wants: no cooler is needed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lean and rich solution exchanger: heat recovered, temperatures and size",
        version="1.0.0",
        summary=(
            "Heat that the exchanger between hot lean and cold rich solution recovers for a temperature approach "
            "at either end, the outlet temperatures, the size and the duty of the cooler behind it."
        ),
        keywords=(
            "lean rich heat exchanger",
            "lean/rich exchanger approach temperature",
            "amine cross exchanger duty",
            "heat recovery solvent loop",
            "lean amine cooler duty",
            "UA of cross exchanger",
            "贫富液换热器",
            "贫富液换热端差",
            "热回收",
            "贫液冷却器负荷",
            "胺液换热器",
            "贫富液热交换",
        ),
        inputs=(
            positive("lean_flow", "Mass flow of the lean solution.", "t/h", "m_L"),
            positive("lean_heat", "Specific heat of the lean solution.", "kJ/(kg*K)", "c_L"),
            positive("rich_flow", "Mass flow of the rich solution.", "t/h", "m_R"),
            positive("rich_heat", "Specific heat of the rich solution.", "kJ/(kg*K)", "c_R"),
            temperature("lean_inlet", "Temperature of the lean solution from the regenerator.", "t_L1"),
            temperature("rich_inlet", "Temperature of the rich solution from the absorber.", "t_R1"),
            positive("cold_approach", "Lean outlet less rich inlet temperature.", "K", "Δt_c", required=False),
            positive("hot_approach", "Lean inlet less rich outlet temperature.", "K", "Δt_h", required=False),
            positive(
                "coefficient", "Overall heat transfer coefficient, for the area.", "W/(m**2*K)", "U", required=False
            ),
            temperature(
                "absorber_temperature",
                "Temperature at which the lean solution enters the absorber, for the cooler.",
                "t_A",
                required=False,
            ),
        ),
        outputs=(
            Output("duty", "Heat that goes from the lean to the rich solution.", "kW", "Q"),
            Output("lean_outlet", "Temperature of the lean solution behind the exchanger.", "degC", "t_L2"),
            Output("rich_outlet", "Temperature of the rich solution behind the exchanger.", "degC", "t_R2"),
            Output("other_approach", "Temperature difference at the end that was not given.", "K", "Δt_o"),
            Output("mean_difference", "Logarithmic mean temperature difference for counterflow.", "K", "Δt_m"),
            Output("conductance", "Heat transfer coefficient times area.", "kW/K", "UA"),
            Output("area", "Area for the given coefficient.", "m**2", "A"),
            Output("recovery", "Heat recovered over the most that is possible.", "1", "ε"),
            Output("cooler_duty", "Heat that the cooler behind the exchanger takes out.", "kW", "Q_C"),
        ),
        formulas=(
            "C_L = m_L·c_L, C_R = m_R·c_R",
            "cold end given: Q = C_L·(t_L1 − t_R1 − Δt_c); hot end given: Q = C_R·(t_L1 − t_R1 − Δt_h)",
            "t_L2 = t_L1 − Q/C_L, t_R2 = t_R1 + Q/C_R",
            "Δt_m = (Δt_1 − Δt_2)/ln(Δt_1/Δt_2), Δt_1 = t_L1 − t_R2, Δt_2 = t_L2 − t_R1",
            "UA = Q/Δt_m, A = UA/U",
            "ε = Q/[min(C_L, C_R)·(t_L1 − t_R1)], Q_C = C_L·(t_L2 − t_A)",
        ),
        assumptions=(
            "Counterflow without loss of heat; the specific heats are constant.",
            "No gas is set free in the rich solution on its way.",
        ),
        limitations=(
            (
                "Hot rich solution sets gas free: that takes up heat and makes two phases in the exchanger and the "
                "line. Hold the pressure up."
            ),
            (
                "A plate exchanger comes close to counterflow; for shells with several passes correct the mean "
                "difference."
            ),
        ),
        sources=(EXCHANGER,),
        related=(
            "mechanical/X-6001",
            "mechanical/X-6003",
            "mechanical/X-5007",
        ),
        formula=_formula,
    )
)
