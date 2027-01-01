"""mechanical/J-7006 — factor for several fasteners in a row (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, GROUP_SIDE, gb50005, gb50708, gb_group_factor, group_outside, missing

CALC_ID = "mechanical/J-7006"


def _formula(v, ctx):
    n, rows, steel = int(v["in_row"]), int(v["rows"]), v["side_material"] == "steel"
    main, side = v["main_area"], v["side_area"]
    if (v["row_distance"] is None) != (v["stagger"] is None):
        raise missing(CALC_ID, "staggered rows need both row_distance and stagger.", "Give both or none.")
    joined = rows > 1 and v["stagger"] is not None and v["stagger"] > 4.0 * v["row_distance"]
    counted = [2 * n] * (rows // 2) + [n] * (rows % 2) if joined else [n] * rows
    small = v["diameter"] < 6.5
    factors = [1.0 if small else gb_group_factor(count, main, side, steel) for count in counted]
    effective = sum(count * factor for count, factor in zip(counted, factors, strict=True))
    mean = effective / (n * rows)
    if not small and max(counted) > 1 and group_outside(max(counted), main, side, steel):
        ctx.warn("outside_table", "The areas or the number lie outside the tables; the equation behind them goes on.")
    free = small or n * rows == 1 or len(counted) == 1 or v["separate_plates"] == "yes"
    return {
        "group_factor": mean,
        "clause_factor": 1.0 if free else mean,
        "counted_in_row": max(counted),
        "counted_rows": len(counted),
        "row_factor": factors[0],
        "effective_number": effective,
        "area_ratio": min(main / side, side / main),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Factor for several fasteners in a row (GB 50005)",
        version="1.0.0",
        summary="Counts the fasteners in a row, also in staggered rows, and gives the factor for their uneven share of the load.",
        keywords=(
            "group factor",
            "group action",
            "fasteners in a row",
            "staggered bolts",
            "群栓",
            "组合系数",
            "组合作用系数",
            "交错布置",
            "螺栓群",
            "一排螺栓",
            "承载力折减",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param("in_row", "Fasteners in one row along the force.", symbol="n", hard_min=1.0, whole=True),
            Param(
                "rows",
                "Number of rows.",
                symbol="n_r",
                required=False,
                default=1.0,
                default_reason="one row",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "main_area",
                "Gross area of the main member. Loaded across the grain: its thickness times the outer width of the group, or for one row times the least spacing along the grain.",
                unit="mm**2",
                symbol="A_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_area",
                "Gross area of all side members together, by the same rule.",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GROUP_SIDE,
            Param(
                "diameter",
                "Diameter of the fasteners.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=25.4,
                metric_thread=True,
            ),
            Param(
                "row_distance",
                "Distance between neighbouring rows. Only for staggered rows.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stagger",
                "Least distance along the row between staggered fasteners of neighbouring rows.",
                unit="mm",
                symbol="s_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "separate_plates",
                "yes: every row has a side plate of its own.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="shared side members",
            ),
        ),
        outputs=(
            Output("group_factor", "Factor for the capacity of every fastener, the mean over all rows.", "1", "k_g"),
            Output("clause_factor", "Factor with the exceptions of K.2.2 as printed.", "1", "k_K"),
            Output("counted_in_row", "Fasteners in the longest counted row.", "1", "n_c"),
            Output("counted_rows", "Counted rows.", "1", "n_k"),
            Output("row_factor", "Factor of the longest counted row.", "1", "k_1"),
            Output("effective_number", "Fasteners that count in full.", "1", "n_ef"),
            Output("area_ratio", "Smaller over larger area of the members.", "1", "r_A"),
        ),
        formulas=(
            "k_g = m·(1 - m^(2n))·(1 + R)/(n·((1 + R·m^n)·(1 + m) - 1 + m^(2n))·(1 - m))",
            "m = u - √(u² - 1), u = 1 + γ·s/2·(1/(E_m·A_m) + 1/(E_s·A_s))",
            "R = min(E_m·A_m/(E_s·A_s), E_s·A_s/(E_m·A_m))",
            "s_b > 4·a: two neighbouring rows count as one with 2·n",
        ),
        assumptions=(
            "The factor comes from the equation that the tables of the standard were made with (NDS, 11.3.6), with the data behind the tables: fasteners of 25 mm every 100 mm, timber with E = 9650 MPa and steel with 207 000 MPa. It gives the printed values to 0.01 and saves reading between the lines. Thinner fasteners do better.",
            "With an odd number of staggered rows pairs of rows are joined and one stays alone.",
        ),
        limitations=(
            GB_SCOPE,
            "K.2.2 sets the factor to 1 for a single row and for rows with separate plates. GB/T 50708 has the same list for another factor, the one for moisture, and the tables themselves start with a single row. Use group_factor unless you are sure; clause_factor follows the print.",
            "For fasteners up to 25 mm.",
        ),
        sources=(
            gb50005(
                "K.1, K.2, Tables K.2.3 and K.2.4",
                "Counting of rows and the values that the equation was checked against.",
            ),
            gb50708("6.1.6, Annex F", "The same tables and the list of exceptions for moisture."),
        ),
        related=(
            "mechanical/J-7004",
            "mechanical/J-7011",
            "mechanical/J-7504",
            "mechanical/J-7009",
        ),
        formula=_formula,
    )
)
