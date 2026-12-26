"""mechanical/J-7102 — truss plate: tension and chord splice (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import CHORD_DEPTH, GB_SCOPE, PLATE_FILLER, PLATE_FORCE, PLATE_T, PLATE_WIDTH, gb50005, gb_splice_width

CALC_ID = "mechanical/J-7102"


def _formula(v, ctx):
    width, factor = gb_splice_width(CALC_ID, v)
    capacity = factor * v["tensile_strength"] * width / 1000.0
    if v["force"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The plates tear in tension.")
    if v["plate_width"] < 0.65 * v["chord_depth"] * (1.0 - 1e-9):
        ctx.warn("narrow_plate", "A splice plate must be at least 65 % as wide as the chord.")
    return {
        "utilization": v["force"] / capacity,
        "capacity": capacity,
        "counted_width": width,
        "factor": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Truss plate: tension and chord splice (GB 50005)",
        version="1.0.0",
        summary="Tensile capacity of the plates over a chord splice, with the width that counts when the plate is wider than the chord.",
        keywords=(
            "tension",
            "chord splice",
            "filler",
            "齿板抗拉",
            "弦杆对接",
            "填块",
            "truss plate",
            "punched metal plate",
            "nail plate",
            "齿板连接",
            "齿板",
            "GB 50005",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            PLATE_FORCE,
            PLATE_T,
            PLATE_WIDTH,
            CHORD_DEPTH,
            PLATE_FILLER,
        ),
        outputs=(
            Output("utilization", "Utilization. The joint is safe up to 1.", "1", "U"),
            Output("capacity", "Design tensile capacity of the plates.", "kN", "T_r"),
            Output("counted_width", "Width of the plate that counts.", "mm", "b_t"),
            Output("factor", "Factor for a plate that stands out over a filler.", "1", "k"),
        ),
        formulas=(
            "T_r = k·t_r·b_t",
            "w ≤ h: b_t = w, k = 1",
            "w > h: b_t = h + x, x = min(w - h, 13 mm or with filler 89 mm)",
            "filler and x > 25 mm: k = k_1 + k_2·x/h",
        ),
        assumptions=(
            "The factors k_1 and k_2 of Table 6.3.7 lie on straight lines between the depths of 65, 90, 185 and 285 mm.",
        ),
        limitations=(
            GB_SCOPE,
            "The strengths belong to the product. Take them from its maker or from tests to Annex M, for one plate or for the pair, and count the area and the width in the same way.",
            "The plates sit in pairs on both faces, in dry timber.",
        ),
        sources=(gb50005("6.3.6, 6.3.7, 6.3.12, Table 6.3.7", "Equations 6.3.6 and 6.3.7."),),
        related=(
            "mechanical/J-7101",
            "mechanical/J-7105",
            "mechanical/J-7103",
        ),
        formula=_formula,
    )
)
