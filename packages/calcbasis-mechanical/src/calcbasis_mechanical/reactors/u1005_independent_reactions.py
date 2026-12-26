"""mechanical/U-1005 — number of independent reactions."""

from __future__ import annotations

from fractions import Fraction

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import nonnegative, own

CALC_ID = "mechanical/U-1005"


COLUMNS = (*(f"element_{i}" for i in range(1, 8)), "charge")


def _rank(rows: list[list[Fraction]]) -> int:
    rank = 0
    for column in range(len(rows[0])):
        pivot = next((i for i in range(rank, len(rows)) if rows[i][column] != 0), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        for i in range(rank + 1, len(rows)):
            factor = rows[i][column] / rows[rank][column]
            rows[i] = [a - factor * b for a, b in zip(rows[i], rows[rank], strict=True)]
        rank += 1
        if rank == len(rows):
            break
    return rank


def _formula(v, ctx):
    rows = [[Fraction(r[c]).limit_denominator(10000) for c in COLUMNS] for r in v["species"]]
    if any(not any(row) for row in rows):
        raise CalcError("invalid_value", f"{CALC_ID}: a species has no atoms.", hint="Give the atoms of every species.")
    rank = _rank(rows)
    if rank == len(rows):
        ctx.warn("no_reaction", "No reaction between these species is possible.")
    return {"independent_reactions": len(rows) - rank, "species_count": len(rows), "rank": rank}


register(
    Calculation(
        id=CALC_ID,
        name="Number of independent reactions in a mixture",
        version="1.0.0",
        summary=(
            "Counts the independent reactions between the species of a mixture from the atoms in their formulas, "
            "by the rank of the matrix of the elements."
        ),
        keywords=(
            "independent reactions",
            "element matrix rank",
            "atomic matrix",
            "Gibbs phase rule reactions",
            "stoichiometric degrees of freedom",
            "独立反应数",
            "元素矩阵",
            "原子矩阵的秩",
            "独立化学反应",
            "化学计量自由度",
        ),
        inputs=(
            Param(
                "species",
                "Species in the mixture, one row each. Give each element the same column in all rows.",
                kind="table",
                min_rows=2,
                max_rows=30,
                fields=(
                    nonnegative("element_1", "Atoms of element 1 in one molecule.", "1", "a_1"),
                    *(
                        nonnegative(
                            f"element_{i}",
                            f"Atoms of element {i}.",
                            "1",
                            f"a_{i}",
                            required=False,
                            default=0.0,
                            default_reason="element not there",
                        )
                        for i in range(2, 8)
                    ),
                    Param(
                        "charge",
                        "Charge number of an ion.",
                        unit="1",
                        symbol="z_i",
                        hard_min=-10.0,
                        hard_max=10.0,
                        required=False,
                        default=0.0,
                        default_reason="no ion",
                    ),
                ),
            ),
        ),
        outputs=(
            Output("independent_reactions", "Number of independent reactions.", "1", "R_i"),
            Output("species_count", "Number of species.", "1", "N_s"),
            Output("rank", "Rank of the matrix: balances that are independent.", "1", "r_a"),
        ),
        formulas=("R_i = N_s − r_a, r_a = rank(a_ij)",),
        assumptions=(
            "Every reaction that the elements allow is counted, whether it is fast or not.",
            "The charge counts as one more element.",
        ),
        limitations=(
            "A catalyst may allow fewer reactions than this number. Isomers count as species of their own.",
            "The number does not say which reactions run.",
        ),
        sources=(
            own(
                "Rank of the matrix of the elements",
                "A reaction is a set of coefficients that leaves all elements unchanged; the number of such sets that do not follow from each other is the number of species less the rank.",
            ),
        ),
        related=(
            "mechanical/U-1004",
            "mechanical/U-1201",
            "mechanical/U-1002",
        ),
        formula=_formula,
    )
)
