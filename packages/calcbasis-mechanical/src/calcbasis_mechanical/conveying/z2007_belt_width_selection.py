"""mechanical/Z-2007 — belt width for a flow and a lump size."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    IDLER_LENGTHS,
    SECTION,
    SLOPE,
    SURCHARGE,
    TROUGH_NEEDED,
    belt_code,
    density,
    scope_error,
    section_of,
    slope_factor,
)

CALC_ID = "mechanical/Z-2007"


# largest lump in mm by belt width: sized and unsized material
LUMPS = {
    400: (75, 100),
    500: (100, 150),
    650: (125, 230),
    800: (180, 330),
    1000: (260, 430),
    1200: (360, 530),
    1400: (380, 680),
    1600: (410, 800),
    1800: (460, 900),
    2000: (500, 1020),
}


def _formula(v, ctx):
    column = 0 if v["grading"] == "sized" else 1
    inputs = {**v, "idler_set": "three_roll", "centre_roll_length": None}

    def full(width):
        _, (lower, upper, _, _) = section_of(CALC_ID, inputs, ctx, width)
        return 3.6 * v["bulk_density"] * (lower + upper) * slope_factor(v["slope"]) * v["speed"]

    def practical(width):
        return full(width) * (0.75 if width <= 600 else 0.9)

    for_flow = next((w for w in LUMPS if practical(w) >= v["flow"]), None)
    if for_flow is None:
        raise scope_error(
            CALC_ID, "even a belt of 2000 mm does not carry this flow.", "Raise the speed or the trough angle."
        )
    out = {"width_for_flow": for_flow}
    width = for_flow
    if v["lump_size"] is not None:
        for_lumps = next((w for w, limit in LUMPS.items() if limit[column] >= v["lump_size"]), None)
        if for_lumps is None:
            raise scope_error(CALC_ID, "the lumps are too large for a belt of 2000 mm.", "Crush the material first.")
        out["width_for_lumps"] = for_lumps
        width = max(for_flow, for_lumps)
    if v["slope"] < -12.0:
        ctx.warn("steep_downhill", "The code allows no more than 12 deg downhill.")
    return {
        **out,
        "belt_width": width,
        "practical_capacity": practical(width),
        "filling": v["flow"] / full(width),
        "lowest_speed": v["speed"] * v["flow"] / practical(width),
        "largest_lump": LUMPS[width][column],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Belt width for a flow and a lump size",
        version="1.0.0",
        summary="Smallest standard width of a troughed belt that carries a flow at a given speed and takes the largest lumps, with the filling of that belt and of the next one.",
        keywords=(
            "belt width selection",
            "minimum belt width",
            "lump size",
            "sized and unsized material",
            "standard belt widths",
            "带宽选择",
            "最小带宽",
            "最大块度",
            "原状料",
            "筛分料",
        ),
        inputs=(
            Param("flow", "Flow to be carried.", unit="t/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            density(),
            Param(
                "speed", "Speed of the belt or chain.", unit="m/s", symbol="V", hard_min=0.0, hard_min_exclusive=True
            ),
            TROUGH_NEEDED,
            SURCHARGE,
            SLOPE,
            Param(
                "lump_size",
                "Longest side of the largest lump.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "grading",
                "Sized: screened to about one size. Unsized: with fines, at least 30 % by mass below one sixth and 90 % below two thirds of the largest lump.",
                kind="choice",
                choices=("unsized", "sized"),
                required=False,
                default="sized",
                default_reason="safe choice, it asks for the wider belt",
            ),
        ),
        outputs=(
            Output("belt_width", "Smallest standard width that suits both.", "mm", "B"),
            Output("width_for_flow", "Smallest standard width for the flow.", "mm", "B_Q"),
            Output("width_for_lumps", "Smallest standard width for the lumps.", "mm", "B_a"),
            Output("practical_capacity", "Flow to plan with on the belt chosen.", "t/h", "C_p"),
            Output("filling", "Flow over the capacity of the full section of this belt.", "1", "φ"),
            Output("lowest_speed", "Speed at which this belt just carries the flow.", "m/s", "V_min"),
            Output("largest_lump", "Largest lump for this belt.", "mm", "a_max"),
        ),
        formulas=(
            "C = 3.6·ρ·A(B)·V·K, C_p = 0.9·C (0.75·C for B ≤ 600 mm)",
            "B_Q = min{B: C_p(B) ≥ Q}, B_a = min{B: a_max(B) ≥ a}",
            "B = max(B_Q, B_a)",
        ),
        assumptions=(
            "Three equal rollers with the lengths of IS 8598:2019.",
            "Widths from 400 to 2000 mm of the usual series.",
        ),
        limitations=(
            "The lump limits also depend on the trough angle, the speed and the drop height; heavy lumps may need a wider belt.",
            "The speed must be allowed for the width chosen: check it with mechanical/Z-2008.",
        ),
        sources=(
            belt_code(
                "Clauses 7.2 to 7.7 and 8.4, tables 3 and 7 to 11",
                "Read for the lump sizes, the two kinds of grading and the capacity.",
            ),
            SECTION,
            IDLER_LENGTHS,
        ),
        related=(
            "mechanical/Z-2006",
            "mechanical/Z-2008",
            "mechanical/Z-2001",
            "mechanical/Z-1102",
        ),
        formula=_formula,
    )
)
