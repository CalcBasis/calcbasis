"""mechanical/K-1001 — group classification of a crane (ISO 4301-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import OLD_ISO, iso, positive

CALC_ID = "mechanical/K-1001"
LIMITS = (1.6e4, 3.2e4, 6.3e4, 1.25e5, 2.5e5, 5e5, 1e6, 2e6, 4e6)
NOMINAL = (0.125, 0.25, 0.5, 1.0)


def _formula(v, ctx):
    rows = [(row["load_ratio"], row["cycles"]) for row in v["loads"]]
    total = sum(cycles for _, cycles in rows)
    factor = sum(cycles * ratio**3 for ratio, cycles in rows) / total
    state = next(i for i, limit in enumerate(NOMINAL) if factor <= limit * (1.0 + 1e-9))
    use = next((i for i, limit in enumerate(LIMITS) if total <= limit * (1.0 + 1e-9)), len(LIMITS))
    group = use + state - 1  # both counted from 0
    if group > 8:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: class U{use} with state of loading Q{state + 1} is beyond group A8.",
            hint="ISO 4301-1 has no group for this duty. Check the cycles, or use a larger rated load.",
        )
    if group < 1:
        ctx.warn("below_a1", "ISO 4301-1 leaves this field empty because the duty is lighter than A1. A1 is given.")
        group = 1
    result = {
        "group": float(group),
        "utilization_class": float(use),
        "loading_state": float(state + 1),
        "spectrum_factor": factor,
        "nominal_factor": NOMINAL[state],
        "total_cycles": total,
        "equivalent_cycles": total * factor,
    }
    if v["cycles_per_year"] is not None:
        result["years"] = total / v["cycles_per_year"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crane group classification A1 to A8",
        version="1.0.0",
        summary="Load spectrum factor from the loads that a crane lifts over its life, class of utilization U0 to U9, state of loading Q1 to Q4 and the group A1 to A8 of the whole crane by ISO 4301-1.",
        keywords=(
            "crane classification",
            "crane duty group A1 A8",
            "class of utilization U",
            "load spectrum factor Kp",
            "ISO 4301-1",
            "起重机工作级别",
            "载荷谱系数",
            "使用等级",
        ),
        inputs=(
            Param(
                "loads",
                "Loads over the whole life, one row for each size of load.",
                kind="table",
                min_rows=1,
                max_rows=100,
                fields=(
                    positive("load_ratio", "Load over rated load, 1 for the full load.", None, "φ_i", hard_max=1.0),
                    positive("cycles", "Lifts with this load over the whole life.", None, "C_i"),
                ),
            ),
            positive("cycles_per_year", "Lifts in one year, for the life in years.", None, "n_y", required=False),
        ),
        outputs=(
            Output("group", "Group of the crane: 5 means A5.", "1", "A"),
            Output("utilization_class", "Class of utilization: 4 means U4.", "1", "U"),
            Output("loading_state", "State of loading: 1 light, 2 moderate, 3 heavy, 4 very heavy.", "1", "Q"),
            Output("spectrum_factor", "Load spectrum factor of these loads.", "1", "K_p"),
            Output("nominal_factor", "Next higher nominal factor.", "1", "K_pn"),
            Output("total_cycles", "Lifts over the whole life.", "1", "C_T"),
            Output(
                "equivalent_cycles", "Lifts of the full load that do the same damage, by the third power.", "1", "C_e"
            ),
            Output("years", "Life at the given use.", "1", "Y"),
        ),
        formulas=(
            "C_T = Σ C_i, φ_i = P_i/P_max, K_p = Σ (C_i/C_T)·φ_i³",
            "K_pn = 0.125 (Q1), 0.25 (Q2), 0.5 (Q3) or 1.0 (Q4), the next one that is not below K_p",
            "U0 to U8: C_T ≤ 16,000, 32,000, 63,000, 125,000, 250,000, 500,000, 1, 2 and 4 million; U9 above",
            "A = U + Q − 2, from A1 to A8",
            "C_e = K_p·C_T, Y = C_T/n_y",
        ),
        assumptions=("One cycle starts when a load is ready for lifting and ends when the next one is ready.",),
        limitations=(
            OLD_ISO,
            "This is the group of the whole crane. Mechanisms are classified on their own, by hours of use.",
            "The group is a class of duty. It does not prove the strength of any part.",
        ),
        sources=(
            iso(
                "4301-1",
                1986,
                "Cranes and lifting appliances: Classification, Part 1: General",
                "IS 13834 (Part 1):1994",
                "is.13834.1.1994",
                "clause 3, tables 1 to 3",
                "Classes of utilization, states of loading and groups.",
            ),
        ),
        related=("mechanical/M-6401", "mechanical/G-8211"),
        formula=_formula,
    )
)
