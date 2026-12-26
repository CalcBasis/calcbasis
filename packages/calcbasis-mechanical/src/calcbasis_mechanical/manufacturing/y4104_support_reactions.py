"""mechanical/Y-4104 — loads on the three rest pads of a fixture."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import PAD_STATICS, scope_error

CALC_ID = "mechanical/Y-4104"


def _formula(v, ctx):
    pads = [(p["x"], p["y"]) for p in v["pads"]]
    (x1, y1), (x2, y2), (x3, y3) = pads
    double = (x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)
    size = max(math.dist(pads[i], pads[k]) for i, k in ((0, 1), (1, 2), (2, 0)))
    if abs(double) <= 1e-9 * size**2:
        raise scope_error(CALC_ID, "the three pads lie on one line.", "Move one pad aside.")
    pads_load = [0.0, 0.0, 0.0]
    for load in v["loads"]:
        for i in range(3):
            (xa, ya), (xb, yb) = pads[(i + 1) % 3], pads[(i + 2) % 3]
            share = ((xa - load["x"]) * (yb - load["y"]) - (xb - load["x"]) * (ya - load["y"])) / double
            pads_load[i] += share * load["force"]
    total = sum(load["force"] for load in v["loads"])
    out = {f"reaction_{i + 1}": n for i, n in enumerate(pads_load)}
    out |= {"smallest": min(pads_load), "total": total}
    biggest = max(abs(load["force"]) for load in v["loads"])
    if abs(total) > 1e-9 * biggest:
        out["centre_x"] = sum(load["force"] * load["x"] for load in v["loads"]) / total
        out["centre_y"] = sum(load["force"] * load["y"] for load in v["loads"]) / total
    if min(pads_load) < v["least_reaction"] - 1e-9 * biggest:
        ctx.warn(
            "pad_lifts",
            "A pad is loaded less than wanted or lifts: move the clamp inside the triangle or press harder.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Loads on the three rest pads of a fixture",
        version="1.0.0",
        summary="Reactions of three rest pads under a workpiece from weight, clamps and cutting forces, and whether a pad lifts off.",
        keywords=(
            "3-2-1 locating",
            "rest pads",
            "support reactions",
            "fixture stability",
            "六点定位",
            "支承钉",
            "支承反力",
            "夹具稳定",
        ),
        inputs=(
            Param(
                "pads",
                "The three pads.",
                kind="table",
                fields=(
                    Param("x", "Position along the table.", unit="mm", symbol="x_i"),
                    Param("y", "Position across the table.", unit="mm", symbol="y_i"),
                ),
                min_rows=3,
                max_rows=3,
            ),
            Param(
                "loads",
                "Forces square to the pads: weight, clamps, cutting.",
                kind="table",
                fields=(
                    Param("force", "Force, positive when it presses on the pads.", unit="N", symbol="F_j"),
                    Param("x", "Position along the table.", unit="mm", symbol="x_j"),
                    Param("y", "Position across the table.", unit="mm", symbol="y_j"),
                ),
                min_rows=1,
                max_rows=50,
            ),
            Param(
                "least_reaction",
                "Least force wanted on every pad.",
                unit="N",
                symbol="N_x",
                required=False,
                default=0.0,
                default_reason="no lift-off",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("reaction_1", "Force on the first pad.", "N", "N_1"),
            Output("reaction_2", "Force on the second pad.", "N", "N_2"),
            Output("reaction_3", "Force on the third pad.", "N", "N_3"),
            Output("smallest", "Smallest of the three.", "N", "N_s"),
            Output("total", "Sum of the forces.", "N", "F"),
            Output("centre_x", "Point where the sum acts, along the table.", "mm", "x_c"),
            Output("centre_y", "The same across the table.", "mm", "y_c"),
        ),
        formulas=(
            "ΣN_i = ΣF_j = F",
            "ΣN_i·x_i = ΣF_j·x_j, ΣN_i·y_i = ΣF_j·y_j",
        ),
        assumptions=(
            "The work is stiff and rests on three points.",
            "Forces along the table are taken by the side stops and do not tilt the work.",
        ),
        limitations=(
            "A sideways cutting force above the pads tilts the work as well: enter its moment as two opposite forces.",
            "Four or more pads cannot be solved from balance alone.",
        ),
        sources=(PAD_STATICS,),
        related=(
            "mechanical/Y-4203",
            "mechanical/Y-4204",
            "mechanical/Y-4101",
        ),
        formula=_formula,
    )
)
