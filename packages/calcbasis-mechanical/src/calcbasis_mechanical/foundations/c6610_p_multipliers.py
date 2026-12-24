"""mechanical/C-6610 — p-multipliers for a laterally loaded pile group (FHWA GEC 9)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec9, positive
from ._ground import _between as between

CALC_ID = "mechanical/C-6610"
SCOPE = "Follows a manual of the FHWA. The AASHTO specifications decide for a bridge in the United States."


def _formula(v, ctx):
    ratio = v["spacing"] / v["pile_diameter"]
    if ratio < 3.0 * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the rows stand {ratio:.3g} diameters apart. The table starts at 3.",
            hint="Move the rows apart, or test a group.",
        )
    first, second, later = (between(ratio, (3.0, 5.0), pair) for pair in ((0.8, 1.0), (0.4, 0.85), (0.3, 0.7)))
    rows = int(v["row_count"])
    if rows == 1:
        first = 1.0
    parts = [first, second][:rows] + [later] * max(rows - 2, 0)
    mean = sum(parts) / rows
    result = {"mean_factor": mean, "first_row": first}
    if rows > 1:
        result["second_row"] = second
    if rows > 2:
        result["later_rows"] = later
    if ratio > 5.0 * (1.0 + 1e-9) and rows > 1:
        ctx.warn("wide_spacing", "The table ends at 5 diameters. The values for 5 are used, on the safe side.")
    if v["side_spacing"] is not None:
        side = v["side_spacing"] / v["pile_diameter"]
        result["side_ratio"] = side
        if side < (5.0 if v["soil"] == "sand" else 3.0) * (1.0 - 1e-9):
            ctx.warn(
                "side_by_side",
                "The piles of one row stand so close that they also weaken each other: less than 5 diameters in sand or 3 in clay.",
            )
    result["spacing_ratio"] = ratio
    if v["single_resistance"] is not None:
        result["front_resistance"] = first * v["single_resistance"]
        result["group_resistance"] = v["piles_per_row"] * sum(parts) * v["single_resistance"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="p-multipliers for a laterally loaded pile group (FHWA GEC 9)",
        version="1.0.0",
        summary="Factors on the p-y curves of the rows of a pile group, by the spacing in the direction of the load, and their mean for the whole group.",
        keywords=(
            "后排桩水平抗力折减",
            "p-multiplier",
            "pile group",
            "lateral load",
            "shadowing",
            "group effect",
            "leading row",
            "trailing row",
            "p-y curve",
            "p 乘子",
            "群桩效应",
            "水平荷载",
            "前排桩",
            "阴影效应",
            "桩距",
        ),
        inputs=(
            positive("pile_diameter", "Diameter or width of the piles.", "m", "B"),
            positive("spacing", "Distance between the axes of the rows, in the direction of the load.", "m", "s"),
            Param(
                "row_count",
                "Number of rows, one behind the other in the direction of the load.",
                unit="1",
                symbol="n_r",
                whole=True,
                hard_min=1.0,
                hard_max=100.0,
            ),
            Param(
                "piles_per_row",
                "Number of piles side by side in a row.",
                unit="1",
                symbol="n_p",
                whole=True,
                default=1.0,
                default_reason="results for one line of piles",
                hard_min=1.0,
            ),
            positive("side_spacing", "Distance between the piles of one row, across the load.", "m", "s_t", False),
            Param(
                "soil",
                "Soil near the pile heads, for the check across the load.",
                kind="choice",
                choices=("sand", "clay"),
                default="sand",
                default_reason="it needs the larger distance",
            ),
            positive(
                "single_resistance",
                "Soil resistance of a single pile at one depth and movement, from C-6608.",
                "kN/m",
                "p",
                False,
            ),
        ),
        outputs=(
            Output("mean_factor", "Mean factor of the group.", "1", "P_mean"),
            Output("first_row", "Factor for the leading row.", "1", "P_1"),
            Output("second_row", "Factor for the second row.", "1", "P_2"),
            Output("later_rows", "Factor for the third and later rows.", "1", "P_3"),
            Output("spacing_ratio", "Spacing in the direction of the load over the diameter.", "1", "s/B"),
            Output("side_ratio", "Spacing across the load over the diameter.", "1", "s_t/B"),
            Output("front_resistance", "Soil resistance of a pile in the leading row.", "kN/m", "p_1"),
            Output("group_resistance", "Soil resistance of all piles at this depth.", "kN/m", "p_G"),
        ),
        formulas=(
            "P_1 = 0.8 at 3·B, 1.0 at 5·B",
            "P_2 = 0.4 at 3·B, 0.85 at 5·B",
            "P_3 = 0.3 at 3·B, 0.7 at 5·B",
            "P_mean = (P_1 + P_2 + (n_r − 2)·P_3)/n_r",
            "p_1 = P_1·p",
            "p_G = n_p·n_r·P_mean·p",
        ),
        assumptions=(
            "Straight lines between 3 and 5 diameters. All piles of a row have the same factor.",
            "The factors hold for every kind of soil and pile, as the manual says.",
            "A single row keeps the factor 1.",
        ),
        limitations=(
            SCOPE,
            "Only for vertical piles and for the p-y method. Do not use the factors with the Broms method.",
            "If the load can come from both sides, each outer row can be the leading or the last row.",
            "For a load along the diagonal make one run for each direction.",
        ),
        sources=(gec9("7.2.2, Table 7-1", "Factors by row and spacing, and distance across the load."),),
        related=(
            "mechanical/C-6608",
            "mechanical/C-6603",
            "mechanical/C-6607",
            "mechanical/C-6611",
        ),
        formula=_formula,
    )
)
