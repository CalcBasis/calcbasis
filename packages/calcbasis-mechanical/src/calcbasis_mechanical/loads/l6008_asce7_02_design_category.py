"""mechanical/L-6008 — seismic design category and importance factor, ASCE 7-02 9.4.2 and 9.1.4."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6008"

GROUP = {"I": 1, "II": 1, "III": 2, "IV": 3}  # Table 9.1.3
IMPORTANCE = {1: 1.0, 2: 1.25, 3: 1.5}  # Table 9.1.4
SHORT = (0.167, 0.33, 0.50)
LONG = (0.067, 0.133, 0.20)
CATEGORIES = "ABCDEF"


def category(value, limits, group):
    """1 = A to 4 = D; Tables 9.4.2.1a and 9.4.2.1b."""
    index = 1 + sum(value >= limit for limit in limits)
    return min(index + 1, 4) if group == 3 and index > 1 else index


def _formula(v, ctx):
    warn_edition(ctx)
    group = GROUP[v["occupancy_category"]]
    short, long = category(v["s_ds"], SHORT, group), category(v["s_d1"], LONG, group)
    index = max(short, long)
    if v["s_1"] >= 0.75:
        index = 6 if group == 3 else 5
    ctx.warn(f"category_{CATEGORIES[index - 1].lower()}", f"Seismic Design Category {CATEGORIES[index - 1]}.")
    return {
        "design_category": float(index),
        "importance_factor": IMPORTANCE[group],
        "seismic_use_group": float(group),
        "category_short": float(short),
        "category_long": float(long),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic design category and importance factor (ASCE 7-02)",
        version="1.0.0",
        summary="Seismic design category A to F, seismic use group and occupancy importance factor to ASCE 7-02 from the design spectral accelerations and the occupancy category.",
        keywords=(
            "ASCE 7-02",
            "seismic design category",
            "SDC",
            "seismic use group",
            "importance factor",
            "occupancy category",
            "美标地震",
            "抗震设计类别",
            "重要性系数",
            "使用组别",
        ),
        inputs=(
            Param(
                "s_ds",
                "Design spectral acceleration at short periods, in g (mechanical/L-6004).",
                symbol="S_DS",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "s_d1",
                "Design spectral acceleration at 1 s, in g (mechanical/L-6004).",
                symbol="S_D1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "s_1",
                "Mapped spectral acceleration at 1 s, in g.",
                symbol="S_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "occupancy_category",
                "Occupancy category of Table 1-1: I low hazard, II ordinary, III substantial hazard, IV essential facilities.",
                kind="choice",
                choices=("I", "II", "III", "IV"),
            ),
        ),
        outputs=(
            Output("design_category", "Seismic design category: 1 = A, 2 = B, 3 = C, 4 = D, 5 = E, 6 = F.", "1", "SDC"),
            Output("importance_factor", "Occupancy importance factor.", "1", "I"),
            Output("seismic_use_group", "Seismic use group, 1 to 3.", "1", "SUG"),
            Output("category_short", "Category from S_DS, 1 to 4.", "1", "SDC_s"),
            Output("category_long", "Category from S_D1, 1 to 4.", "1", "SDC_1"),
        ),
        formulas=(
            "S_DS < 0.167: A, < 0.33: B, < 0.50: C, otherwise D",
            "S_D1 < 0.067: A, < 0.133: B, < 0.20: C, otherwise D",
            "Seismic Use Group III: C in place of B, D in place of C",
            "S_1 ≥ 0.75: E (groups I and II) or F (group III)",
            "I = 1.0, 1.25, 1.5 for groups I, II, III",
        ),
        assumptions=("The more severe of the two results counts, whatever the period.",),
        limitations=(
            "Occupancy categories I and II belong to Seismic Use Group I, III to II and IV to III.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "9.1.3, 9.1.4, 9.4.2.1, Tables 9.1.3, 9.1.4, 9.4.2.1a and b",
                "Seismic use groups, importance factors and design categories.",
            ),
        ),
        related=(
            "mechanical/L-6004",
            "mechanical/L-6104",
        ),
        formula=_formula,
    )
)
