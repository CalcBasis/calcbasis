"""mechanical/J-9303 — first period of a historic timber frame building (GB/T 50165)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import gb50165

CALC_ID = "mechanical/J-9303"


def _formula(v, ctx):
    height = v["column_height"]
    if height > 20.0:
        ctx.warn("high_columns", "The rule is for columns of up to 20 m in all.")
    return {"transverse_period": 0.05 + 0.075 * height, "longitudinal_period": 0.05 + 0.072 * height}


register(
    Calculation(
        id=CALC_ID,
        name="First period of a historic timber frame building (GB/T 50165)",
        version="1.0.0",
        summary="First natural period of a traditional timber building across and along its axis from the height of its columns.",
        keywords=(
            "natural period",
            "historic timber frame",
            "temple hall",
            "heritage building",
            "自振周期",
            "古建筑",
            "木构架",
            "柱高",
            "斗拱",
            "GB/T 50165",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "column_height",
                "Height of the columns, from the floor inside to the underside of the main beam or of the bracket sets. For stacked columns see the limitations.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("transverse_period", "First period across the building.", "s", "T_t"),
            Output("longitudinal_period", "First period along the building.", "s", "T_l"),
        ),
        formulas=(
            "T_t = 0.05 + 0.075·H",
            "T_l = 0.05 + 0.072·H",
            "T in s, H in m",
        ),
        assumptions=(
            "The plan is a square or a rectangle, the timber frame carries the loads, and there are gable walls.",
            "The height counts in metres. The standard prints millimetres, which would give periods of several minutes.",
        ),
        limitations=(
            "Follows GB/T 50165-2020, Appendix H.",
            "Column bases may be at most 200 mm high to be left out.",
            "Halls with several storeys on stacked columns: count to the floor above the ground floor if stiff buildings adjoin it, otherwise up to the top beam.",
            "For complex buildings use GB/T 50452 or measure the period.",
        ),
        sources=(gb50165("H.0.1 to H.0.4", "Equations H.0.2-1 and H.0.2-2 and the height that counts."),),
        related=(
            "mechanical/J-9301",
            "mechanical/J-9101",
        ),
        formula=_formula,
    )
)
