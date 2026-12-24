"""mechanical/R-2902 — Wide flat beam on a narrower column (GB/T 50011)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ..loads._gb_seismic_sources import gb50011

CALC_ID = "mechanical/R-2902"


def _formula(v, ctx):
    wide, high = v["width"], v["height"]
    column = 0.8 * v["column_width"] if v["column_shape"] == "circle" else v["column_width"]
    if wide <= column:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the beam is not wider than the column.",
            hint="Then the rules for ordinary frame beams count.",
        )
    most = min(2.0 * column, column + high)
    least = 16.0 * v["column_bar"]
    result = {
        "largest_width": most,
        "least_height": least,
        "width_utilization": 100.0 * wide / most,
        "height_utilization": 100.0 * least / high,
        "column_width_used": column,
        "joint_width": (wide + column) / 2.0,
    }
    if wide > most * (1.0 + 1e-9):
        ctx.warn("too_wide", "The beam is too wide for this column.")
    if high < least * (1.0 - 1e-9):
        ctx.warn("too_flat", "The beam is too flat for the bars of the column.")
    if v["seismic_grade"] == "one":
        ctx.warn("grade_one", "A frame of seismic grade one should not have such beams (6.3.2).")
    if v["top_bars"] is not None:
        result["bars_through_column"] = 0.6 * v["top_bars"]
        if v["top_bars_inside"] is not None:
            if v["top_bars_inside"] > v["top_bars"] * (1.0 + 1e-9):
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: top_bars_inside must not be above top_bars.",
                    hint="It is the part of the top bars that lies within the column.",
                )
            share = v["top_bars_inside"] / v["top_bars"]
            result["share_inside"] = 100.0 * share
            if share <= 0.6 * (1.0 + 1e-9):
                ctx.warn(
                    "too_few_bars_inside", "More than 60 % of the top bars should pass through the column (D.2.3)."
                )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Wide flat beam on a narrower column (GB/T 50011)",
        version="1.0.0",
        summary="Checks the size of a frame beam that is wider than its column and the share of its top bars that pass through the column, to GB/T 50011, 6.3.2 and D.2.3.",
        keywords=(
            "wide beam",
            "flat beam",
            "band beam",
            "beam wider than column",
            "earthquake",
            "GB 50011",
            "扁梁",
            "宽扁梁",
            "梁宽大于柱宽",
            "柱外钢筋",
            "框架节点",
        ),
        inputs=(
            positive("width", "Width of the beam.", "mm", "b_b"),
            positive("height", "Height of the beam.", "mm", "h_b"),
            positive(
                "column_width", "Width of the column across the beam, or the diameter of a round column.", "mm", "b_col"
            ),
            Param(
                "column_shape",
                "rectangle or circle.",
                kind="choice",
                choices=("rectangle", "circle"),
                default="rectangle",
                default_reason="the usual shape",
            ),
            positive("column_bar", "Diameter of the bars along the column.", "mm", "d"),
            Param(
                "seismic_grade",
                "Seismic grade of the frame, one is the strictest.",
                kind="choice",
                choices=("one", "two", "three", "four"),
            ),
            positive("top_bars", "Area of all top bars of the beam at the column.", "mm**2", "A_s", False),
            not_negative(
                "top_bars_inside",
                "Area of the top bars that lie within the width of the column.",
                "mm**2",
                "A_s1",
                False,
            ),
        ),
        outputs=(
            Output("largest_width", "Largest width of the beam.", "mm", "b_max"),
            Output("width_utilization", "Width over the largest width.", "percent", "η_b"),
            Output("least_height", "Smallest height of the beam.", "mm", "h_min"),
            Output("height_utilization", "Smallest height over the height.", "percent", "η_h"),
            Output(
                "bars_through_column",
                "Area of top bars that the bars within the column should exceed.",
                "mm**2",
                "A_60",
            ),
            Output("share_inside", "Share of the top bars within the column.", "percent", "p_1"),
            Output("joint_width", "Width of the joint for the shear limit.", "mm", "b_j"),
            Output("column_width_used", "Width of the column that counts.", "mm", "b_c"),
        ),
        formulas=(
            "b_c = b_col, or 0.8·b_col for a round column",
            "b_max = min(2·b_c, b_c + h_b), η_b = b_b/b_max",
            "h_min = 16·d, η_h = h_min/h_b",
            "A_60 = 0.6·A_s, p_1 = A_s1/A_s",
            "b_j = (b_b + b_c)/2",
        ),
        assumptions=(
            "The beam sits in the middle of the column, runs in both directions and is cast together with the floor.",
        ),
        limitations=(
            "The rules of GB/T 50011 for frames that must resist earthquakes. Its 2024 revision is used.",
            "Deflection and cracks of such flat beams need their own check.",
            "Check the joint in two parts, inside and outside the column (D.2.2). R-6002 covers ordinary joints.",
        ),
        sources=(
            gb50011("6.3.2", "Size of wide flat beams."),
            gb50011("D.2.3", "Joint of wide flat beams."),
        ),
        related=(
            "mechanical/R-6002",
            "mechanical/R-2803",
            "mechanical/R-2805",
        ),
        formula=_formula,
    )
)
