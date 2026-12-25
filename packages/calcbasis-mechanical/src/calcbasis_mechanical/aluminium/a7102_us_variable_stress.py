"""mechanical/A-7102 — equivalent stress range of aluminium under mixed cycles (US 1994)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._adm1994 import ADM94_NOTE, CATEGORIES, FEWEST, adm1994, life, strength
from ._en1999 import EPS, choice, passes, positive

CALC_ID = "mechanical/A-7102"


def _formula(v, ctx):
    category = v["category"]
    _, slope, limit = CATEGORIES[category]
    rows = v["spectrum"]
    cycles = sum(row["count"] for row in rows)
    largest = max(row["stress_range"] for row in rows)
    equivalent = largest * sum(row["count"] / cycles * (row["stress_range"] / largest) ** slope for row in rows) ** (
        1.0 / slope
    )
    allowed = strength(category, max(cycles, FEWEST))
    out = {
        "total_cycles": cycles,
        "equivalent_range": equivalent,
        "largest_range": largest,
        "fatigue_limit": limit,
        "allowable_range": allowed,
    }
    if largest < limit:
        out["utilization"] = largest / limit
        ctx.warn("below_limit", "All stress ranges are below the fatigue limit. No further fatigue check is needed.")
        return out
    out["utilization"] = equivalent / allowed
    out["life"] = life(category, equivalent)
    if cycles < FEWEST * (1.0 - EPS):
        ctx.warn(
            "few_cycles", "Below 100 000 cycles the allowable range does not rise further. The static check governs."
        )
    passes(ctx, out["utilization"], "The equivalent stress range")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent stress range of aluminium under mixed cycles (US specification 1994)",
        version="1.0.0",
        summary=(
            "One stress range that does the same harm as a mix of large and small ones, compared with the allowable range of "
            "the detail category, by the US Specification for Aluminum Structures of 1994."
        ),
        keywords=(
            "Aluminum Design Manual variable amplitude loading",
            "aluminum equivalent stress range spectrum US",
            "aluminum detail category stress histogram",
            "美标 铝合金 变幅 等效应力幅",
            "铝设计手册 应力谱 等效应力幅",
        ),
        inputs=(
            choice("category", "Detail category from A-7101.", *CATEGORIES),
            Param(
                "spectrum",
                "Stress ranges in the life of the structure and how often each one comes.",
                kind="table",
                symbol="S_i",
                min_rows=1,
                max_rows=50,
                fields=(
                    positive("stress_range", "Stress range.", "MPa", "S_ri"),
                    positive("count", "Number of cycles with this range.", "1", "n_i"),
                ),
            ),
        ),
        outputs=(
            Output("equivalent_range", "Equivalent stress range.", "MPa", "S_re"),
            Output("allowable_range", "Allowable stress range for all cycles together.", "MPa", "S_rd"),
            Output(
                "utilization", "Equivalent over allowable range; largest range over limit if all are small.", "1", "U"
            ),
            Output("life", "Cycles of this mix that the detail can take.", "1", "N_f"),
            Output("fatigue_limit", "Range below which no check is needed.", "MPa", "S_L"),
            Output("largest_range", "Largest range of the mix.", "MPa", "S_max", intermediate=True),
            Output("total_cycles", "All cycles together.", "1", "N", intermediate=True),
        ),
        formulas=(
            "N = Σn_i, S_max = max(S_ri)",
            "S_re = (Σ(n_i/N)·S_ri^m)^(1/m)",
            "S_rd = A·N^(−1/m) with N ≥ 10⁵",
            "U = S_re/S_rd, or S_max/S_L if S_max < S_L",
            "N_f = (A/S_re)^m",
        ),
        assumptions=(
            "The order of the cycles does not matter.",
            "One range at or above the fatigue limit is enough to make all the small ones count.",
        ),
        limitations=(
            ADM94_NOTE,
            "Count the cycles of an irregular load first, for example by the rainflow method.",
            "The higher allowable stresses for wind and earthquake do not apply to fatigue.",
        ),
        sources=(adm1994("4.8.2 and table 4.8.1-1", "Loads of varying size."),),
        related=("mechanical/A-7101", "mechanical/A-7007", "mechanical/A-7105"),
        formula=_formula,
    )
)
