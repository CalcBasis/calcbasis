"""mechanical/J-4503 — seismic capacity index of a brick building after strengthening (JGJ 116)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import gb50023, jgj116

CALC_ID = "mechanical/J-4503"


def _formula(v, ctx):
    rows = v["storeys"]
    index = [row["gain"] * row["system_factor"] * row["local_factor"] * row["original_index"] for row in rows]
    at = min(range(len(rows)), key=index.__getitem__)
    failing = sum(1 for value in index if value < 1.0 - 1e-9)
    if failing:
        ctx.warn("below_one", f"Rows below 1.0: {failing}. The strengthening is not enough there.")
    if any(row["gain"] < 1.0 for row in rows):
        ctx.warn("low_gain", "A gain below 1 means that the wall got weaker. Check it.")
    return {
        "lowest_index": index[at],
        "lowest_row": at + 1,
        "highest_index": max(index),
        "needed_gain": rows[at]["gain"] / index[at],
        "failing": failing,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic capacity index of a brick building after strengthening (JGJ 116)",
        version="1.0.0",
        summary="Combined seismic index of each storey or pier after strengthening, the storey that decides, and the gain that each storey still needs to pass.",
        keywords=(
            "seismic strengthening",
            "strengthened brick building",
            "capacity index",
            "抗震加固",
            "加固后",
            "综合抗震能力指数",
            "增强系数",
            "masonry",
            "砌体结构",
            "JGJ 116",
        ),
        inputs=(
            Param(
                "storeys",
                "Storeys or piers, one row each.",
                kind="table",
                fields=(
                    Param(
                        "original_index",
                        "Mean index β_0 before strengthening, without factors for defects (mechanical/J-4502).",
                        symbol="β_0",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "gain",
                        "Gain η of the strengthening, for example from mechanical/J-4411 or J-4412. 1 without strengthening.",
                        symbol="η",
                        required=False,
                        default=1.0,
                        default_reason="not strengthened",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "system_factor",
                        "Factor ψ_1 of the strengthened building.",
                        symbol="ψ_1",
                        required=False,
                        default=1.0,
                        default_reason="defects removed",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "local_factor",
                        "Factor ψ_2 of the strengthened building.",
                        symbol="ψ_2",
                        required=False,
                        default=1.0,
                        default_reason="defects removed",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=30,
            ),
        ),
        outputs=(
            Output("lowest_index", "Lowest index after strengthening. It passes from 1.0.", "1", "β_s"),
            Output("lowest_row", "Row with the lowest index.", "1", "j"),
            Output("highest_index", "Highest index.", "1", "β_max"),
            Output("needed_gain", "Gain η that the lowest row needs for an index of 1.0.", "1", "η_req"),
            Output("failing", "Number of rows below 1.0.", "1", "n_f"),
        ),
        formulas=(
            "β_s = η·ψ_1·ψ_2·β_0 ≥ 1",
            "η_req = 1/(ψ_1·ψ_2·β_0)",
        ),
        assumptions=(
            "The factors ψ_1 and ψ_2 describe the building after the work. A defect that the work removes counts 1.0.",
        ),
        limitations=(
            "The other way of JGJ 116 is the check of the shear resistance by GB/T 50011 (5.1.5).",
            "Walls that carry only themselves must not get stronger than the load-bearing walls of the same storey (5.1.2).",
            "GB 55021-2021 has replaced mandatory clauses of JGJ 116 and goes first.",
        ),
        sources=(
            jgj116("5.1.4", "Equation 5.1.4, with the notes on which factors become 1.0."),
            gb50023("5.2.12 to 5.2.15", "Index before strengthening and the factors for defects."),
        ),
        related=(
            "mechanical/J-4502",
            "mechanical/J-4411",
            "mechanical/J-4412",
        ),
        formula=_formula,
    )
)
