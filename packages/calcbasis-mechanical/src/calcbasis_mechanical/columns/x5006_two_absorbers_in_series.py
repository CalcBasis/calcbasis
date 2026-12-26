"""mechanical/X-5006 — two absorbers in series."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import inner_fraction, own, positive, scope_error

CALC_ID = "mechanical/X-5006"


SERIES = own(
    "Absorption factors of two towers in series",
    "Kremser equation for each tower with solute-free solvent; the best split by search.",
)


def _rest(a, n):
    """Part of the solute left in the gas behind n ideal stages."""
    if abs(a - 1.0) < 1e-7:
        return 1.0 / (n + 1.0)
    power = (n + 1.0) * math.log(a)
    return 0.0 if power > 600.0 else (a - 1.0) / math.expm1(power)


def _formula(v, ctx):
    whole = v["liquid_flow"] / (v["slope"] * v["gas_flow"])
    if not 1e-6 < whole < 1e6:
        raise scope_error(CALC_ID, "the absorption factor is out of any useful range.", "Check flows and slope.")
    n1, n2 = v["stages_1"], v["stages_2"]

    def split(share):
        return _rest(share * whole, n1) * _rest((1.0 - share) * whole, n2)

    low, high = 1e-6, 1.0 - 1e-6
    golden = (math.sqrt(5.0) - 1.0) / 2.0
    for _ in range(80):
        left, right = high - golden * (high - low), low + golden * (high - low)
        if split(left) <= split(right):
            high = right
        else:
            low = left
    best = 0.5 * (low + high)
    middle, rest, counter = _rest(v["first_share"] * whole, n1), split(v["first_share"]), _rest(whole, n1 + n2)
    if counter < 1e-100 or split(best) < 1e-100:
        raise scope_error(CALC_ID, "nothing measurable is left in the gas.", "Take fewer stages or less solvent.")
    return {
        "split_rest": rest,
        "counterflow_rest": counter,
        "single_rest": _rest(whole, n1),
        "between_rest": middle,
        "best_share": best,
        "best_rest": split(best),
        "extra_factor": rest / counter,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Two absorbers in series: fresh liquid split or in counterflow",
        version="1.0.0",
        summary=(
            "Compares three ways to use one flow of solvent in two towers that the gas passes one after the "
            "other: fresh solvent to each, solvent in counterflow through both, and one tower alone."
        ),
        keywords=(
            "two absorbers in series",
            "split solvent absorber",
            "two stage scrubber",
            "series scrubbers fresh liquid",
            "两塔串联 吸收",
            "分段进液 吸收塔",
            "两级洗涤",
            "吸收剂 分配",
        ),
        inputs=(
            positive("gas_flow", "Gas flow, free of solute.", "kmol/h", "G"),
            positive("liquid_flow", "All fresh solvent.", "kmol/h", "L"),
            positive("slope", "Slope of the equilibrium line, y over x.", "1", "m"),
            positive("stages_1", "Ideal stages of the first tower on the gas side.", "1", "N_1", hard_max=200.0),
            positive("stages_2", "Ideal stages of the second tower.", "1", "N_2", hard_max=200.0),
            inner_fraction(
                "first_share",
                "Part of the solvent that goes fresh to the first tower.",
                "s_1",
                default=0.5,
                default_reason="equal split",
            ),
        ),
        outputs=(
            Output("split_rest", "Part of the solute left in the gas with fresh solvent to each tower.", "1", "φ_s"),
            Output("counterflow_rest", "Part left with all solvent through both towers in counterflow.", "1", "φ_c"),
            Output("single_rest", "Part left with the first tower alone and all solvent.", "1", "φ_1"),
            Output("between_rest", "Part left between the towers with split solvent.", "1", "φ_m"),
            Output("best_share", "Share to the first tower that leaves the least.", "1", "s_b"),
            Output("best_rest", "Part left with that share.", "1", "φ_b"),
            Output("extra_factor", "Solute left with split solvent over that in counterflow.", "1", "r_φ"),
        ),
        formulas=(
            "A(l) = l/(m·G)",
            "k(A, N) = (A − 1)/[A^(N + 1) − 1], k(1, N) = 1/(N + 1)",
            "φ_m = k(A(s_1·L), N_1), φ_s = φ_m·k(A((1 − s_1)·L), N_2)",
            "φ_c = k(A(L), N_1 + N_2), φ_1 = k(A(L), N_1)",
            "φ_b = min over s_1 of φ_s, at s_b",
            "r_φ = φ_s/φ_c",
        ),
        assumptions=(
            "Dilute gas, straight equilibrium line, solvent free of solute.",
            "The same temperature in both towers.",
        ),
        limitations=(
            "Counterflow leaves the least but needs a pump and a tank between the towers.",
            (
                "Different solvents, for example water first and caustic second, are not covered: work them out one "
                "after the other."
            ),
        ),
        sources=(SERIES,),
        related=(
            "mechanical/S-4108",
            "mechanical/X-5001",
            "mechanical/X-5005",
        ),
        formula=_formula,
    )
)
