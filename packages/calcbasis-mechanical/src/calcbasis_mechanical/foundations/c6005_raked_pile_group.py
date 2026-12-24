"""mechanical/C-6005 — Loads on a pile group with raked piles."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import positive, statics, zero
from ._raft import _solve

CALC_ID = "mechanical/C-6005"
SCOPE = "Statics of a stiff cap on elastic piles in one plane. It is not tied to one code."


def _formula(v, ctx):
    axial, lateral = v["axial_stiffness"], v["lateral_stiffness"]
    rows = []
    for r in v["rows"]:
        s, c = math.sin(math.radians(r["rake"])), math.cos(math.radians(r["rake"]))
        rows.append((r["count"], (s, c, c * r["x"]), (c, -s, -s * r["x"])))
    matrix = [
        [sum(n * (axial * a[i] * a[j] + lateral * b[i] * b[j]) for n, a, b in rows) for j in range(3)] for i in range(3)
    ]
    reach = max(max(abs(r["x"]) for r in v["rows"]), 1e-9)
    size = sum(n for n, *_ in rows) * (axial + lateral)
    unit = [[matrix[i][j] / size / reach ** ((i == 2) + (j == 2)) for j in range(3)] for i in range(3)]
    det = sum(
        unit[0][i] * (unit[1][(i + 1) % 3] * unit[2][(i + 2) % 3] - unit[1][(i + 2) % 3] * unit[2][(i + 1) % 3])
        for i in range(3)
    )
    if det < 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the cap can move freely, so the piles cannot carry every load.",
            hint="Hinged piles need at least three rows that neither meet in one point nor run parallel. Add rows, or give lateral_stiffness.",
        )
    move = _solve(matrix, [v["horizontal_load"], v["vertical_load"], v["moment"]])
    pushes = [axial * sum(a[i] * move[i] for i in range(3)) for _, a, _ in rows]
    sides = [lateral * sum(b[i] * move[i] for i in range(3)) for _, _, b in rows]
    most, least = max(pushes), min(pushes)
    result = {
        "largest_load": most,
        "smallest_load": least,
        "largest_row": float(pushes.index(most) + 1),
        "smallest_row": float(pushes.index(least) + 1),
        "lateral_load": max(abs(q) for q in sides),
        "horizontal_movement": 1000.0 * move[0],
        "settlement": 1000.0 * move[1],
        "rotation": 1000.0 * move[2],
    }
    if least < -1e-9 * max(abs(most), 1.0):
        ctx.warn("tension", f"Row {pushes.index(least) + 1} is pulled with {-least:.4g} kN per pile.")
    uses = []
    if v["capacity"] is not None:
        uses.append(max(most, 0.0) / v["capacity"])
    if v["uplift_capacity"] is not None:
        uses.append(max(-least, 0.0) / v["uplift_capacity"])
    if uses:
        result["utilization"] = use = 100.0 * max(uses)
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the resistance.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Loads on a pile group with raked piles",
        version="1.0.0",
        summary="Axial and lateral loads of the piles below a stiff cap with vertical and raked rows, and the movement of the cap, for loads in one plane.",
        keywords=(
            "raked piles",
            "battered piles",
            "inclined pile",
            "batter pile group",
            "pile group analysis",
            "A-frame piles",
            "stiff cap",
            "斜桩",
            "叉桩",
            "斜桩群桩",
            "桩基内力",
            "高桩承台",
            "斜桩水平力",
        ),
        inputs=(
            Param(
                "vertical_load", "Downward load on the cap at x = 0, with the weight of the cap.", unit="kN", symbol="V"
            ),
            Param(
                "horizontal_load",
                "Horizontal load at the pile heads, positive in the direction of x.",
                unit="kN",
                symbol="H",
                default=0.0,
                default_reason="no horizontal load",
            ),
            Param(
                "moment",
                "Moment at the level of the pile heads, positive when it presses the side with positive x down.",
                unit="kN*m",
                symbol="M",
                default=0.0,
                default_reason="no moment",
            ),
            Param(
                "rows",
                "Rows of piles across the plane of the loads.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    Param("x", "Place of the pile heads.", unit="m", symbol="x_i"),
                    Param(
                        "rake",
                        "Angle of the piles to the vertical, positive when the tip lies further along x than the head.",
                        unit="deg",
                        symbol="β_i",
                        hard_min=-45.0,
                        hard_max=45.0,
                    ),
                    Param("count", "Number of piles in the row.", unit="1", symbol="n_i", whole=True, hard_min=1.0),
                ),
            ),
            positive("axial_stiffness", "Axial stiffness of a pile at its head: load per settlement.", "kN/m", "k_a"),
            zero(
                "lateral_stiffness",
                "Lateral stiffness of a pile at its head, across its axis (C-6612).",
                "kN/m",
                "k_l",
                "the raked piles then take the whole horizontal load",
            ),
            positive(
                "capacity", "Capacity of a pile in compression, on the same basis as the loads.", "kN", "R", False
            ),
            positive(
                "uplift_capacity", "Capacity of a pile in tension, on the same basis as the loads.", "kN", "R_t", False
            ),
        ),
        outputs=(
            Output("largest_load", "Largest axial load of a pile; compression is positive.", "kN", "N_max"),
            Output("smallest_load", "Smallest axial load of a pile; a negative value is tension.", "kN", "N_min"),
            Output("largest_row", "Row with the largest load.", "1", "i_max"),
            Output("smallest_row", "Row with the smallest load.", "1", "i_min"),
            Output("lateral_load", "Largest load across the axis of a pile.", "kN", "Q_max"),
            Output("utilization", "Largest use of the capacities.", "percent", "η"),
            Output("horizontal_movement", "Movement of the cap along x.", "mm", "u"),
            Output("settlement", "Movement down at x = 0.", "mm", "w"),
            Output("rotation", "Rotation of the cap in thousandths.", "1", "θ"),
        ),
        formulas=(
            "N_i = k_a·(u·sin β_i + (w + θ·x_i)·cos β_i)",
            "Q_i = k_l·(u·cos β_i − (w + θ·x_i)·sin β_i)",
            "H = Σ n_i·(N_i·sin β_i + Q_i·cos β_i)",
            "V = Σ n_i·(N_i·cos β_i − Q_i·sin β_i)",
            "M = Σ n_i·x_i·(N_i·cos β_i − Q_i·sin β_i)",
            "η = max(N_max/R, −N_min/R_t)",
        ),
        assumptions=(
            "The cap is stiff, and all piles are alike with elastic heads.",
            "The piles are hinged at the cap: a pile sends no moment into it.",
            "The loads and the rakes lie in one plane.",
        ),
        limitations=(
            SCOPE,
            "Soil and cap in front take nothing. If the ground settles, raked piles also bend from the soil above them; this is not included.",
            "For vertical piles only see mechanical/C-6001. For loads in two directions make one run for each direction, or use a space model.",
        ),
        sources=(statics,),
        related=(
            "mechanical/C-6001",
            "mechanical/C-6612",
            "mechanical/C-6601",
            "mechanical/C-6002",
        ),
        formula=_formula,
    )
)
