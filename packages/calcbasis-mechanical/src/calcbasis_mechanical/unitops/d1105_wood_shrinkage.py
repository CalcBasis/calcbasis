"""mechanical/D-1105 — shrinkage of wood while it dries."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import DRY_KILN, positive, scope_error, share

CALC_ID = "mechanical/D-1105"


def _formula(v, ctx):
    limit, total = v["fiber_saturation"], v["total_shrinkage"]
    if limit <= 0.0:
        raise scope_error(CALC_ID, "the fibre saturation must be above zero.", "It is near 0.30 for most woods.")
    if total >= 1.0:
        raise scope_error(CALC_ID, "wood cannot shrink to nothing.", "Total shrinkage is below about 0.15.")
    first = total * max(limit - v["start_moisture"], 0.0) / limit
    last = total * max(limit - v["end_moisture"], 0.0) / limit
    size = v["size"] * (1.0 - last) / (1.0 - first)
    if min(v["start_moisture"], v["end_moisture"]) >= limit:
        ctx.warn("above_saturation", "Above the fibre saturation wood does not change its size.")
    return {
        "end_size": size,
        "size_change": size - v["size"],
        "relative_change": size / v["size"] - 1.0,
        "green_size": v["size"] / (1.0 - first),
        "shrinkage_at_end": last,
        "change_per_percent": -v["size"] / (1.0 - first) * total / limit / 100.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shrinkage of wood with its moisture content",
        version="1.0.0",
        summary=(
            "New width or thickness of a board when its moisture changes, from the total shrinkage of the species "
            "between green and dry."
        ),
        keywords=(
            "wood shrinkage",
            "timber swelling",
            "dimensional change of wood",
            "tangential radial shrinkage",
            "green lumber oversize",
            "木材干缩",
            "木材湿胀",
            "干缩率",
            "木板尺寸变化",
        ),
        inputs=(
            positive("size", "Width or thickness of the board at the start.", "mm", "b_1"),
            share(
                "total_shrinkage",
                "Shrinkage from green to dry wood in this direction, as a share of the green size, from a table of species.",
                "S_0",
            ),
            Param(
                "start_moisture",
                "Moisture at the start, kg of water per kg of dry wood.",
                unit="1",
                symbol="X_1",
                hard_min=0.0,
            ),
            Param("end_moisture", "Moisture at the end, per kg of dry wood.", unit="1", symbol="X_2", hard_min=0.0),
            share(
                "fiber_saturation",
                "Moisture below which the wood begins to shrink, per kg of dry wood.",
                "X_f",
                required=False,
                default=0.3,
                default_reason="usual value for wood",
            ),
        ),
        outputs=(
            Output("end_size", "Size at the end.", "mm", "b_2"),
            Output("size_change", "Change of the size, negative when it shrinks.", "mm", "Δb"),
            Output("relative_change", "Change over the size at the start.", "1", "y_b"),
            Output("green_size", "Size of the green board.", "mm", "b_0"),
            Output("shrinkage_at_end", "Shrinkage from green to the end.", "1", "S_2"),
            Output(
                "change_per_percent",
                "Change of the size when the moisture rises by one percent of the dry mass, taken negative as for drying.",
                "mm",
                "Δb_1",
            ),
        ),
        formulas=(
            "S(X) = S_0·max(X_f − X, 0)/X_f, S_2 = S(X_2)",
            "b_0 = b_1/[1 − S(X_1)]",
            "b_2 = b_0·(1 − S_2)",
            "Δb = b_2 − b_1, y_b = b_2/b_1 − 1",
            "Δb_1 = −b_0·S_0/(100·X_f)",
        ),
        assumptions=(
            ("The shrinkage grows in a straight line from the fibre saturation to dry wood."),
            ("The moisture is the same through the board."),
        ),
        limitations=(
            (
                "The total shrinkage differs between the tangential, the radial and the long direction and from "
                "board to board. Small pieces with many annual rings lie between tangential and radial."
            ),
            ("Boards that dry fast keep stresses and shrink less or crack."),
        ),
        sources=(DRY_KILN,),
        related=(
            "mechanical/D-1104",
            "mechanical/D-1101",
        ),
        formula=_formula,
    )
)
