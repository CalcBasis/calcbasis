"""mechanical/Q-6102 — equivalent diameter of rectangular and flat oval ducts."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import EQUIVALENT_DUCT, bisect, circle, one_of, scope_error

CALC_ID = "mechanical/Q-6102"


def _formula(v, ctx):
    low = v["height"]
    oval = v["shape"] == "flat_oval"

    def section(wide: float) -> tuple[float, float, float]:
        """Area, perimeter and equivalent diameter in mm for a width in mm."""
        if oval:
            area = math.pi / 4.0 * low**2 + low * (wide - low)
            rim = math.pi * low + 2.0 * (wide - low)
            return area, rim, 1.55 * area**0.625 / rim**0.25
        return wide * low, 2.0 * (wide + low), 1.30 * (wide * low) ** 0.625 / (wide + low) ** 0.25

    if one_of(CALC_ID, v, ("width", "equivalent_diameter")) == "width":
        wide = v["width"]
        if oval and wide < low:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the large axis is below the small one.", hint="Swap the axes."
            )
    else:
        target = v["equivalent_diameter"]
        start = low if oval else 0.01 * low
        if not section(start)[2] <= target <= section(100.0 * low)[2]:
            raise scope_error(CALC_ID, "no duct of this height replaces that round duct.", "Change the height.")
        wide = bisect(lambda x: section(x)[2] - target, start, 100.0 * low)
    area, rim, size = section(wide)
    aspect = max(wide / low, low / wide)
    if aspect > 100.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "one side is more than 100 times the other.", "Check the sides.")
    if aspect > 4.0:
        ctx.warn(
            "flat_duct", "One side is more than four times the other: more sheet, more noise, and a less certain loss."
        )
    out = {
        "diameter": size,
        "duct_width": wide,
        "area": area / 1e6,
        "perimeter": rim / 1000.0,
        "hydraulic_diameter": 4.0 * area / rim,
        "aspect_ratio": aspect,
        "sheet_ratio": rim / (math.pi * size),
    }
    if v["flow"] is not None:
        out["velocity"] = v["flow"] / 3600.0 / (area / 1e6)
        out["round_velocity"] = v["flow"] / 3600.0 / circle(size)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent diameter of rectangular and flat oval ducts",
        version="1.0.0",
        summary="Diameter of the round duct that has the same friction loss at the same flow as a rectangular or flat oval duct, or the width of such a duct of given height that replaces a round one.",
        keywords=(
            "equivalent diameter",
            "rectangular duct",
            "flat oval duct",
            "Huebscher",
            "duct conversion",
            "round duct",
            "当量直径",
            "矩形风管",
            "扁圆风管",
            "椭圆风管",
            "圆形风管换算",
        ),
        inputs=(
            Param("shape", "Shape of the duct.", kind="choice", choices=("rectangular", "flat_oval")),
            Param(
                "height",
                "Shorter or given side of the duct. For a flat oval duct, its small axis.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Other side of the duct. For a flat oval duct, its large axis. Give this or equivalent_diameter.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "equivalent_diameter",
                "Round duct that is to be replaced. Give this or width.",
                unit="mm",
                symbol="D_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow", "Air flow.", unit="m**3/h", symbol="Q", required=False, hard_min=0.0, hard_min_exclusive=True
            ),
        ),
        outputs=(
            Output("diameter", "Equivalent diameter.", "mm", "D"),
            Output("duct_width", "Width of the duct.", "mm", "A_w"),
            Output("area", "Area of the duct.", "m**2", "A"),
            Output("perimeter", "Perimeter of the duct.", "m", "P"),
            Output("hydraulic_diameter", "Hydraulic diameter, four times area over perimeter.", "mm", "D_h"),
            Output("aspect_ratio", "Long side over short side.", "1", "r"),
            Output("sheet_ratio", "Perimeter over that of the round duct.", "1", "x"),
            Output("velocity", "Real mean velocity in the duct.", "m/s", "v"),
            Output("round_velocity", "Velocity in the round duct, for friction charts.", "m/s", "v_o"),
        ),
        formulas=(
            "D = 1.30·(a·b)^0.625/(a + b)^0.25, rectangular",
            "D = 1.55·A^0.625/P^0.25, A = π/4·b² + b·(a − b), P = π·b + 2·(a − b), flat oval",
            "D_h = 4·A/P",
            "v = Q/A, v_o = 4·Q/(π·D²)",
        ),
        assumptions=(
            "The flow is turbulent and the walls are as rough as those of the round duct.",
            "Sides are inner dimensions.",
            "A flat oval duct has two half circles joined by flat sides.",
        ),
        limitations=(
            "The equivalent diameter goes with the flow, not with the velocity: use it with the flow or with the velocity of the round duct.",
            "Fittings need the real velocity in the duct.",
            "Lined or flexible ducts need their own roughness and inner size.",
        ),
        sources=(EQUIVALENT_DUCT,),
        related=(
            "mechanical/Q-6105",
            "mechanical/Q-6104",
            "mechanical/P-324",
        ),
        formula=_formula,
    )
)
