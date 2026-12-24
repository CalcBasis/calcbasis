"""mechanical/C-5108 — Bars of a flat raft close to a column (GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._concrete import gb50010
from ._gb import SCOPE, gb50007, jgj6, not_negative, positive
from ._raft_slab import BARS, GRADE, bars, depth_in_metres, shear_share

CALC_ID = "mechanical/C-5108"


def _formula(v, ctx):
    h, h0 = depth_in_metres(v, CALC_ID)
    along, across = v["column_length"] / 1000.0, v["column_width"] / 1000.0
    span = v["cross_span"]
    if across >= span / 4.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the column is wider than a quarter of the span, so no band is left beside it.",
            hint="Treat it as a wall.",
        )
    band = min(across + h0, span / 4.0)
    share = 1.0 - shear_share(along + h0, across + h0)
    moment = share * v["unbalanced_moment"]
    per_metre = bars(v, moment / band, CALC_ID)
    by_moment, by_strip = per_metre * band, 0.5 * v["column_strip_steel"]
    least = 1.5 * v["height"] * band
    needed = max(by_moment, by_strip, least)
    result = {
        "band_width": band,
        "bending_share": share,
        "band_moment": moment,
        "steel_by_moment": by_moment,
        "steel_by_strip": by_strip,
        "band_steel": needed,
        "band_steel_per_metre": needed / band,
        "through_steel": v["column_strip_steel"] / 3.0,
        "least_through_steel": 1.5 * v["height"],
    }
    if by_strip > v["column_strip_steel"] - 1e-9 or needed > v["column_strip_steel"] * (1.0 + 1e-9):
        ctx.warn(
            "more_steel_than_strip",
            "The band beside the column needs more bars than the whole column strip has. Add bars.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bars of a flat raft close to a column (GB 50007)",
        version="1.0.0",
        summary="Width of the band beside an inner column of a flat raft that takes the unbalanced moment, the share of the moment in bending, and the bars in the band, to GB 50007-2011, 8.4.16 and 8.4.17.",
        keywords=(
            "筏板柱子旁边多配钢筋",
            "flat raft",
            "column strip",
            "unbalanced moment",
            "effective band width",
            "moment transfer",
            "through bars",
            "平板式筏基",
            "柱下板带",
            "有效宽度",
            "不平衡弯矩",
            "板柱弯矩传递",
            "贯通钢筋",
            "GB 50007",
        ),
        inputs=(
            positive("column_length", "Side of the column along the moment.", "mm", "h_c"),
            positive("column_width", "Side of the column across the moment.", "mm", "b_c"),
            positive("height", "Thickness of the raft.", "mm", "h"),
            positive("effective_depth", "Effective depth of the raft.", "mm", "h_0"),
            positive("cross_span", "Distance of the columns across the direction of the moment.", "m", "l_2"),
            not_negative(
                "unbalanced_moment",
                "Unbalanced moment about the centre of the critical section (C-5102).",
                "kN*m",
                "M_unb",
            ),
            positive("column_strip_steel", "Bottom bars of the whole column strip (C-5106, C-5107).", "mm**2", "A_cs"),
            GRADE,
            BARS,
        ),
        outputs=(
            Output("band_width", "Width of the band, column in the middle.", "m", "b_e"),
            Output("bending_share", "Part of the moment that bending carries.", "1", "α_m"),
            Output("band_moment", "Moment that the band takes.", "kN*m", "M_e"),
            Output("steel_by_moment", "Bars in the band for this moment.", "mm**2", "A_m"),
            Output("steel_by_strip", "Half of the bars of the column strip.", "mm**2", "A_h"),
            Output("band_steel", "Bars that the band needs.", "mm**2", "A_e"),
            Output("band_steel_per_metre", "The same per metre.", "mm**2/m", "a_e"),
            Output("through_steel", "Bottom bars of the column strip that run through the whole span.", "mm**2", "A_t"),
            Output(
                "least_through_steel",
                "Least through bars per metre, for the top and for the bottom, 0.15 % of the section.",
                "mm**2/m",
                "a_t",
            ),
        ),
        formulas=(
            "b_e = min(b_c + h_0, l_2/4)",
            "α_m = 1/(1 + (2/3)·√(c_1/c_2)), c_1 = h_c + h_0, c_2 = b_c + h_0",
            "M_e = α_m·M_unb, A_m from bending of the width b_e",
            "A_h = A_cs/2, A_e = max(A_m, A_h, a_t·b_e)",
            "A_t = A_cs/3, a_t = 0.0015·h per metre",
        ),
        assumptions=(
            "Figure 24 of the code shows 0.5·h_0 on each side of the column; the text says half the slab thickness. The smaller width is used.",
            "The limit of a quarter span counts for the whole band.",
            "The band also gets at least the 0.15 % that the code asks for the through bars.",
        ),
        limitations=(
            SCOPE,
            "For inner columns. At an edge or a corner the critical section is not closed.",
            "The top bars run through with all their area.",
            "Add the bars of the normal strip moment when the band carries both.",
        ),
        sources=(
            gb50007("8.4.16, 8.4.17, Figure 24", "Band, share of bending and through bars."),
            jgj6("6.2.13", "The same rule."),
            gb50010("6.2.10", "Bars for bending."),
        ),
        related=(
            "mechanical/C-5102",
            "mechanical/C-5106",
            "mechanical/C-5107",
        ),
        formula=_formula,
    )
)
