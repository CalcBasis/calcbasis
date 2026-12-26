"""mechanical/U-8003 — accumulation and highest temperature of a dosed reactor."""

from __future__ import annotations

import math
from itertools import pairwise

from calcbasis import Calculation, Output, Param, register

from ._common import LECTURE_SEMIBATCH, bisect, own, positive, scope_error, temperature
from .u3005_semibatch_reactor import _run

CALC_ID = "mechanical/U-8003"


def _formula(v, ctx):
    a = v["concentration"] * v["initial_volume"]
    b, k = v["equivalents"] * a, v["rate_constant_second"]
    added = b / v["feed_concentration"]
    heat = -v["reaction_enthalpy"] * 1000.0 / (v["density"] * v["specific_heat"])

    def worst(hours):
        dosing = 60.0 * hours
        times, moles = _run(k, a, b, v["initial_volume"], added, dosing, dosing)
        best = (0.0, 0.0, 0.0)
        flow = 0.0
        points = list(zip(times, moles, strict=True))
        turn = dosing * a / b
        # The worst moment is often the one at which B reaches the amount of A, between two steps.
        points += [(turn, n + (m - n) * (turn - t) / (s - t)) for (t, n), (s, m) in pairwise(points) if t < turn < s]
        for t, n in points:
            fed, volume = b * t / dosing, v["initial_volume"] + added * t / dosing
            open_moles = max(min(a - n, fed - n), 0.0)
            best = max(best, (heat * open_moles / volume, t / 60.0, open_moles))
            flow = max(flow, k * (a - n) * max(fed - n, 0.0) / volume)
        return best, flow, moles[-1]

    (rise, time, open_moles), flow, end = worst(v["dosing_time"])
    base, volume = v["process_temperature"], v["initial_volume"] + added
    whole = heat * min(a, b) / volume
    out = {
        "highest_temperature": base + rise,
        "worst_time": time,
        "accumulation": open_moles / min(a, b),
        "batch_temperature": base + whole,
        "heat_flow": -v["reaction_enthalpy"] * flow / 0.06,
        "conversion_end": end / a,
        "final_volume": volume,
    }
    limit = v["limit_temperature"]
    if limit is not None:
        if limit <= base:
            raise scope_error(CALC_ID, "the limit is not above the process temperature.", "Check limit_temperature.")
        if rise > limit - base:
            ctx.warn("above_limit", "The highest temperature is above the limit: dose more slowly.")
        low, high = v["dosing_time"] / 1000.0, v["dosing_time"] * 1000.0
        if worst(low)[0][0] > limit - base > worst(high)[0][0]:
            found = bisect(lambda x: limit - base - worst(math.exp(x))[0][0], math.log(low), math.log(high), 40)
            out["dosing_needed"] = math.exp(found)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Dosed reactor: accumulation and highest temperature after loss of cooling",
        version="1.0.0",
        summary=(
            "Worst moment for a loss of cooling in a semi-batch reactor with a second order reaction: "
            "accumulation of the dosed reactant, highest temperature by the wanted reaction, heat flow, and the "
            "dosing time that keeps below a limit."
        ),
        keywords=(
            "semi-batch accumulation",
            "MTSR dosed reactor",
            "dosing time safety",
            "worst case cooling failure",
            "stoichiometric point accumulation",
            "半间歇反应",
            "累积度",
            "滴加时间",
            "加料时间",
            "冷却失效",
            "最大累积",
        ),
        inputs=(
            positive("concentration", "Concentration of A in the reactor before the dosing.", "mol/L", "C_A0"),
            positive("initial_volume", "Volume in the reactor before the dosing.", "m**3", "V_0"),
            positive("feed_concentration", "Concentration of B in the feed.", "mol/L", "C_Bf"),
            positive(
                "equivalents",
                "Moles of B dosed in all per mole of A.",
                "1",
                "e_B",
                required=False,
                default=1.0,
                default_reason="stoichiometric amount",
            ),
            positive(
                "rate_constant_second", "Second order rate constant at the process temperature.", "L/(mol*min)", "k"
            ),
            positive("dosing_time", "Time of the dosing at a constant flow.", "h", "θ_d"),
            Param(
                "reaction_enthalpy",
                "Heat of reaction per mole of A: negative if heat is released.",
                unit="kJ/mol",
                symbol="Δ H",
                hard_min=-10000.0,
                hard_max=0.0,
            ),
            positive("density", "Density of the mixture.", "kg/m**3", "ρ"),
            positive("specific_heat", "Specific heat capacity of the mixture.", "kJ/(kg*K)", "c_p"),
            temperature("process_temperature", "Temperature of the reactor.", "t_p"),
            temperature(
                "limit_temperature",
                "Limit for the highest temperature, for the dosing time needed.",
                "t_l",
                required=False,
            ),
        ),
        outputs=(
            Output(
                "highest_temperature", "Highest temperature after a loss of cooling at the worst moment.", "degC", "t_s"
            ),
            Output("worst_time", "Worst moment, from the start of the dosing.", "h", "θ_w"),
            Output(
                "accumulation",
                "Unreacted share at this moment: moles that can still react over moles of the whole reaction.",
                "1",
                "x_a",
            ),
            Output("batch_temperature", "Highest temperature if everything were put in at once.", "degC", "t_b"),
            Output("heat_flow", "Highest heat flow of the reaction.", "kW", "Q_m"),
            Output("conversion_end", "Conversion of A at the end of the dosing.", "1", "X_e"),
            Output("final_volume", "Volume after the dosing.", "m**3", "V_e"),
            Output("dosing_needed", "Dosing time that keeps to the limit.", "h", "θ_n"),
        ),
        formulas=(
            "dn/dθ = k·(n_A − n)·(n_B − n)/V, n_A = C_A0·V_0, n_B = e_B·n_A·θ/θ_d, V = V_0 + n_B/C_Bf",
            "t_s = max over θ of t_p + 1000·(−ΔH)·min(n_A − n, n_B − n)/(ρ·c_p·V)",
            "x_a = min(n_A − n, n_B − n)/min(n_A, e_B·n_A) at the worst moment",
            "Q_m = max of −ΔH·dn/dθ/0.06, t_s(θ_n) = t_l",
        ),
        assumptions=(
            (
                "A + B gives products, first order in each. The process temperature is kept until the failure, and "
                "the dosing stops with it."
            ),
            "Constant density and heat capacity, volumes add up; the feed has the process temperature.",
        ),
        limitations=(
            "A decomposition that starts at higher temperatures comes on top, see U-8101.",
            (
                "If the dosing goes on after the failure, the temperature gets much higher: the dosing must be locked "
                "to the cooling and the stirrer."
            ),
            "A reaction that starts late, or a wrong temperature, collects more than the calculation says.",
            (
                "Use measured heats and rates from calorimetry. A safety assessment needs a specialist and the local "
                "rules."
            ),
        ),
        sources=(
            LECTURE_SEMIBATCH,
            own(
                "Heat of the unreacted share",
                "Mole balance of the dosed reactor solved in steps; the reactants present at the failure react without cooling.",
            ),
        ),
        related=(
            "mechanical/U-3005",
            "mechanical/U-8002",
            "mechanical/U-5009",
            "mechanical/U-8107",
        ),
        formula=_formula,
    )
)
