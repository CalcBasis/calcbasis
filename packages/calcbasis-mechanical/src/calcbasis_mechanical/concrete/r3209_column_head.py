"""mechanical/R-3209 — Size of a column head or drop panel (GB/T 50010)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    SCOPE,
    gb50010,
)

CALC_ID = "mechanical/R-3209"


def _formula(v, ctx):
    slab = v["thickness"]
    lowest = slab if v["kind"] == "head" else slab / 4.0
    tall = v["head_height"] if v["head_height"] is not None else lowest
    result = {"least_height": lowest}
    small = []
    for name in ("width", "depth"):
        column = v[f"column_{name}"] if v[f"column_{name}"] is not None else v["column_width"]
        needed = column + max(4.0 * slab, 2.0 * tall)
        result[f"least_{name}"] = needed
        given = v[f"head_{name}"]
        if given is not None and given < needed * (1.0 - 1e-9):
            small.append(name)
    result["cone_width"] = v["column_width"] + 2.0 * (slab + tall)
    if tall < lowest * (1.0 - 1e-9):
        ctx.warn(
            "too_low",
            f"The {'column head' if v['kind'] == 'head' else 'drop panel'} must be at least {lowest:.4g} mm high.",
        )
    if small:
        ctx.warn("too_small", f"The {' and the '.join(small)} of the head is below the least size.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Size of a column head or drop panel (GB/T 50010)",
        version="1.0.0",
        summary="Least height and least plan size of a column head or a drop panel under a flat concrete slab, to GB/T 50010, 9.1.12.",
        keywords=(
            "column head",
            "column capital",
            "drop panel",
            "flat slab",
            "flat plate",
            "柱帽",
            "托板",
            "无梁楼板",
            "板柱节点",
            "柱帽尺寸",
            "冲切破坏锥体",
            "GB 50010",
        ),
        inputs=(
            Param(
                "kind",
                "head: the column widens like a funnel. drop: a thicker plate below the slab.",
                kind="choice",
                choices=("head", "drop"),
            ),
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            positive("column_width", "Side of the column.", "mm", "b_1"),
            positive("column_depth", "Other side of the column. Left out: a square column.", "mm", "b_2", False),
            positive(
                "head_height", "Height of the head, or thickness of the drop panel below the slab.", "mm", "h_a", False
            ),
            positive("head_width", "Plan size of the head along column_width, if it is known.", "mm", "a_1", False),
            positive("head_depth", "Plan size of the head in the other direction, if it is known.", "mm", "a_2", False),
        ),
        outputs=(
            Output("least_height", "Least height below the slab.", "mm", "h_n"),
            Output("least_width", "Least plan size along column_width.", "mm", "a_1n"),
            Output("least_depth", "Least plan size in the other direction.", "mm", "a_2n"),
            Output("cone_width", "Width of the punching cone at the top of the slab, along column_width.", "mm", "b_o"),
        ),
        formulas=(
            "column head: h_n = h; drop panel: h_n = h/4",
            "a_1n = b_1 + max(4·h, 2·h_a), a_2n = b_2 + max(4·h, 2·h_a)",
            "b_o = b_1 + 2·(h + h_a)",
        ),
        assumptions=(
            "The punching cone rises at 45° from the foot of the head and must stay inside the head until it reaches the slab.",
        ),
        limitations=(
            SCOPE,
            "This is the shape alone. Punching is checked twice with R-3301: at the column with the whole height, and at the edge of the head with the slab.",
            "In an earthquake a drop panel is thicker (GB/T 50011, 6.6).",
        ),
        sources=(gb50010("9.1.12, Figure 9.1.12", "Least height and plan size of column heads and drop panels."),),
        related=(
            "mechanical/R-3301",
            "mechanical/R-3001",
        ),
        formula=_formula,
    )
)
