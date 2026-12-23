"""mechanical/C-2103 — bearing capacity of rock from the compressive strength (GB 50007, 5.2.6)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, positive

CALC_ID = "mechanical/C-2103"
RANGES = {"intact": (0.5, 0.5), "fairly_intact": (0.2, 0.5), "fairly_broken": (0.1, 0.2)}


def _formula(v, ctx):
    tests, given = v["tests"], v["rock_strength"]
    if (tests is None) == (given is None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give either rock_strength or tests.",
            hint="tests takes the single results, rock_strength the characteristic value.",
        )
    result = {}
    if tests is not None:
        values = [row["strength"] for row in tests]
        n = len(values)
        mean = sum(values) / n
        cov = math.sqrt(sum((x - mean) ** 2 for x in values) / (n - 1)) / mean
        factor = 1.0 - (1.704 / math.sqrt(n) + 4.678 / n**2) * cov
        if factor <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the results scatter too much (coefficient of variation {cov:.3g}).",
                hint="Split the samples by rock layer, or test more of them.",
            )
        if n < 6:
            ctx.warn("few_tests", f"Appendix J asks for at least 6 samples; {n} are given.")
        given = factor * mean
        result = {"mean_strength": mean, "variation": cov, "statistics_factor": factor}
    low, high = RANGES[v["rock_mass"]]
    psi = v["reduction_factor"]
    if psi is None:
        psi = low
    elif not low - 1e-9 <= psi <= high + 1e-9:
        ctx.warn(
            "factor_outside_range",
            f"The factor {psi:g} is outside the range {low:g} to {high:g} of the code; it needs local experience.",
        )
    return {
        "bearing_capacity": 1000.0 * psi * given,
        "lowest_capacity": 1000.0 * low * given,
        "highest_capacity": 1000.0 * high * given,
        "used_strength": given,
        "used_factor": psi,
        **result,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bearing capacity of rock from its compressive strength (GB 50007)",
        version="1.0.0",
        summary=(
            "Characteristic bearing capacity of a rock foundation from the uniaxial compressive strength of saturated samples "
            "and a reduction factor for the joints, with the statistics of the tests, to GB 50007-2011, 5.2.6 and Appendix J."
        ),
        keywords=(
            "rock bearing capacity",
            "uniaxial compressive strength",
            "footing on rock",
            "rock samples",
            "岩石地基承载力",
            "饱和单轴抗压强度",
            "折减系数",
            "岩石地基",
            "GB 50007",
        ),
        inputs=(
            Param(
                "rock_mass",
                "How intact the rock is.",
                kind="choice",
                choices=tuple(RANGES),
            ),
            positive(
                "rock_strength",
                "Characteristic uniaxial compressive strength of saturated rock.",
                "MPa",
                "f_rk0",
                False,
            ),
            Param(
                "tests",
                "Instead of rock_strength: the single test results, one row for each sample.",
                kind="table",
                required=False,
                min_rows=2,
                max_rows=200,
                fields=(positive("strength", "Uniaxial compressive strength of the sample.", "MPa", "f_i"),),
            ),
            Param(
                "reduction_factor",
                "Reduction factor for the joints. Without it the lower end of the range of the code counts.",
                unit="1",
                symbol="ψ_r0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("bearing_capacity", "Characteristic bearing capacity.", "kPa", "f_a"),
            Output("lowest_capacity", "Value at the lower end of the range of the factor.", "kPa", "f_a1"),
            Output("highest_capacity", "Value at the upper end of the range of the factor.", "kPa", "f_a2"),
            Output("used_strength", "Characteristic strength of the rock.", "MPa", "f_rk"),
            Output("used_factor", "Reduction factor.", "1", "ψ_r"),
            Output("mean_strength", "Mean of the tests.", "MPa", "f_m"),
            Output("variation", "Coefficient of variation of the tests.", "1", "δ"),
            Output("statistics_factor", "Statistical factor.", "1", "ψ"),
        ),
        formulas=(
            "f_a = ψ_r·f_rk",
            "ψ_r = 0.5 intact, 0.2 to 0.5 fairly intact, 0.1 to 0.2 fairly broken rock",
            "f_rk = ψ·f_m, ψ = 1 − (1.704/√n + 4.678/n²)·δ",
        ),
        assumptions=(
            "The coefficient of variation uses the standard deviation with n − 1.",
            "The rock does not weather further after construction; the factor contains no allowance for it.",
        ),
        limitations=(
            SCOPE,
            "Not for broken and very broken rock, which needs a plate test.",
            "Rock with clay may be tested at its natural moisture only if it stays dry for the whole life of the building.",
        ),
        sources=(
            gb50007("5.2.6, expression (5.2.6)", "Capacity and the range of the reduction factor."),
            gb50007("Appendix J, J.0.2 and J.0.4", "At least 6 samples and the statistical factor."),
        ),
        related=("mechanical/C-2104", "mechanical/C-2101"),
        formula=_formula,
    )
)
