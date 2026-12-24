"""mechanical/K-7001 — stability of a crane about all its tipping edges."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero

CALC_ID = "mechanical/K-7001"


def _hull(points):
    """Corners of the outline, counterclockwise."""
    points = sorted(set(points))

    def half(row):
        line = []
        for p in row:
            while (
                len(line) > 1
                and (line[-1][0] - line[-2][0]) * (p[1] - line[-2][1])
                - (line[-1][1] - line[-2][1]) * (p[0] - line[-2][0])
                <= 1e-12
            ):
                line.pop()
            line.append(p)
        return line[:-1]

    return half(points) + half(points[::-1])


def _formula(v, ctx):
    corners = _hull([(r["x"], r["y"]) for r in v["supports"]])
    if len(corners) < 3:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the supports lie on one line.",
            hint="Enter at least three supports that span an area.",
        )
    weights = [(r["mass"] * r["factor"] * GRAVITY, r["x"], r["y"]) for r in v["weights"]]
    total = sum(w for w, _, _ in weights)
    gx = sum(w * x for w, x, _ in weights) / total
    gy = sum(w * y for w, _, y in weights) / total
    push = v["side_force"] * v["side_height"]
    edges = []
    for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1], strict=True):
        size = math.hypot(x1 - x0, y1 - y0)
        nx, ny = (y1 - y0) / size, (x0 - x1) / size  # outward for a counterclockwise outline
        hold = tip = 0.0
        for w, x, y in weights:
            arm = (x0 - x) * nx + (y0 - y) * ny  # inside is positive
            if arm >= 0.0:
                hold += w * arm
            else:
                tip -= w * arm
        edges.append((hold, tip + push, math.degrees(math.atan2(ny, nx)), (hold - tip) / total))
    worst = min(edges, key=lambda e: (e[0] / e[1] if e[1] > 0.0 else math.inf, e[0] - e[1]))
    near = min(edges, key=lambda e: e[3])
    result = {
        "vertical": total,
        "center_x": gx,
        "center_y": gy,
        "edge_distance": near[3],
        "holding_moment": worst[0],
        "tipping_moment": worst[1],
        "reserve": worst[0] - worst[1],
        "worst_direction": worst[2],
        "largest_side_moment": near[3] * total,
    }
    if worst[1] > 0.0:
        safety = worst[0] / worst[1]
        result["safety"] = safety
        if safety < 1.0:
            ctx.warn("crane_tips", "The tipping moment is larger than the holding moment. The crane falls over.")
        elif v["needed_safety"] is not None and safety < v["needed_safety"] * (1.0 - 1e-9):
            ctx.warn("safety_too_low", "The safety against tipping is below the needed value.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tipping stability of a crane about every edge",
        version="1.0.0",
        summary="Holding and tipping moments of any crane or lifting machine about all edges between its supports, from a list of weights and a side force, with the worst edge.",
        keywords=(
            "crane tipping edge",
            "overturning moment stability",
            "tipping line outriggers",
            "center of gravity support polygon",
            "起重机 抗倾覆 稳定 力矩法",
            "倾覆边 倾覆力矩 稳定力矩",
            "支腿 重心 倾翻线",
        ),
        inputs=(
            Param(
                "supports",
                "Points on which the machine stands, seen from above, in any order.",
                kind="table",
                min_rows=3,
                max_rows=20,
                fields=(
                    Param("x", "Place along x.", unit="m", symbol="X_i"),
                    Param("y", "Place along y.", unit="m", symbol="Y_i"),
                ),
            ),
            Param(
                "weights",
                "All masses: parts of the crane, counterweight and load.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    Param("mass", "Mass.", unit="t", symbol="m_k", hard_min=0.0, hard_min_exclusive=True),
                    Param("x", "Its center along x.", unit="m", symbol="x_k"),
                    Param("y", "Its center along y.", unit="m", symbol="y_k"),
                    Param("factor", "Load factor from your code, or one.", symbol="γ_k", hard_min=0.0),
                ),
            ),
            optional_zero(
                "side_force",
                "Horizontal force from wind and inertia, which can act in any direction.",
                "kN",
                "W",
                "none",
            ),
            optional_zero("side_height", "Its height above the supports.", "m", "h_W", "at the ground"),
            Param(
                "needed_safety",
                "Needed safety against tipping, from your code.",
                symbol="ν_0",
                required=False,
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("vertical", "Weight with load factors.", "kN", "V"),
            Output("center_x", "Center of all weights along x.", "m", "x_S"),
            Output("center_y", "Center of all weights along y.", "m", "y_S"),
            Output(
                "edge_distance", "Smallest distance of this center from an edge. Negative: it lies outside.", "m", "a"
            ),
            Output("holding_moment", "Holding moment about the worst edge.", "kN*m", "M_S"),
            Output("tipping_moment", "Tipping moment about this edge.", "kN*m", "M_K"),
            Output("reserve", "Holding moment minus tipping moment.", "kN*m", "ΔM"),
            Output("worst_direction", "Direction in which the crane would fall, from the x axis toward y.", "deg", "φ"),
            Output("largest_side_moment", "Moment of a side force that would tip the crane.", "kN*m", "M_W"),
            Output("safety", "Holding moment over tipping moment.", "1", "ν"),
        ),
        formulas=(
            "V = Σ γ_k·m_k·g, x_S = Σ γ_k·m_k·x_k/Σ γ_k·m_k, y_S in the same way",
            "a_k = distance of weight k from the edge, positive on the inner side",
            "M_S = Σ γ_k·m_k·g·a_k for a_k > 0, M_K = W·h_W − Σ γ_k·m_k·g·a_k for a_k < 0",
            "ν = M_S/M_K, smallest value of all edges",
            "M_W = V·a",
        ),
        assumptions=(
            "The supports stand on firm, level ground and can push but not pull.",
            "The edges run between the outer supports. Points inside the outline do not matter.",
        ),
        limitations=(
            "The safety depends on how weights are sorted into holding and tipping. Codes differ, so compare with the rule of your code.",
            "Soft ground, a slope, a swinging load and the bending of the boom lower the stability.",
            "The page checks one position. Turn boom and load to all critical positions.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-7002",
            "mechanical/K-7003",
            "mechanical/K-7013",
            "mechanical/K-6001",
            "mechanical/K-7101",
        ),
        formula=_formula,
    )
)
