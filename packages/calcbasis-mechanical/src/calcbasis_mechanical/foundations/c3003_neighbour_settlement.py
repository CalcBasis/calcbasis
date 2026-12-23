"""mechanical/C-3003 — Settlement with neighbouring loads (GB 50007, corner method)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, positive
from ._ground import LAYERS, below_point, by_layers, smallest_distance, step

CALC_ID = "mechanical/C-3003"


def _formula(v, ctx):
    loads = [((r["x"], r["y"], r["width"], r["length"]), r["pressure"]) for r in v["loads"]]
    height = step(min(loads[0][0][2:]))
    psi = v["experience_factor"]
    each = [
        by_layers(lambda z, a=area, p=p: p * below_point(a, z), v["layers"], smallest_distance(area), height)
        for area, p in loads
    ]
    own, total = each[0]["settlement"], sum(s["settlement"] for s in each)
    lowest = sum(s["settlement"] * s["share"] for s in each) / total if total > 0.0 else 0.0
    if lowest > 2.5 * (1.0 + 1e-9):
        ctx.warn(
            "layers_too_shallow",
            f"The lowest {height:g} m still give {lowest:.3g} % of the settlement; the limit is 2.5 %. Add deeper layers.",
        )
    depth = each[0]["depth"]
    return {
        "settlement": psi * total,
        "own_settlement": psi * own,
        "neighbour_settlement": psi * (total - own),
        "lowest_share": lowest,
        "mean_modulus": sum(s["area"] for s in each) / total if total > 0.0 else 0.0,
        "base_stress": sum(p * below_point(area, depth) for area, p in loads),
        "calculation_depth": depth,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Settlement with neighbouring loads (GB 50007, corner method)",
        version="1.0.0",
        summary="Settlement at one point from several loaded rectangles on layered soil, each with its own place, size and pressure, by adding their stresses as GB 50007-2011, 5.3.9, asks.",
        keywords=(
            "neighbouring footing",
            "adjacent load settlement",
            "superposition",
            "corner method",
            "相邻荷载",
            "相邻基础",
            "角点法",
            "附加沉降",
            "GB 50007",
        ),
        inputs=(
            Param(
                "loads",
                "Loaded rectangles at the level of the base. The first row is the own footing, the others are the neighbours.",
                kind="table",
                max_rows=30,
                fields=(
                    Param("x", "Distance of its centre from the point, along x.", unit="m", symbol="x_j"),
                    Param("y", "Distance of its centre from the point, along y.", unit="m", symbol="y_j"),
                    positive("width", "Side along x.", "m", "b_j"),
                    positive("length", "Side along y.", "m", "l_j"),
                    positive("pressure", "Pressure that this load adds at the base.", "kPa", "p_j"),
                ),
            ),
            LAYERS,
            positive(
                "experience_factor",
                "Experience factor of Table 5.3.5 or from local records.",
                "1",
                "ψ_s",
                False,
                default=1.0,
                default_reason="no correction; mechanical/C-3001 gives the factor of the code",
            ),
        ),
        outputs=(
            Output("settlement", "Settlement at the point from all loads.", "mm", "s"),
            Output("own_settlement", "Part of the first row.", "mm", "s_1"),
            Output("neighbour_settlement", "Part of all other rows.", "mm", "s_a"),
            Output("lowest_share", "Share of the lowest slice in the settlement; at most 2.5 %.", "percent", "δ_n"),
            Output("mean_modulus", "Mean modulus of the layers, weighted with the stress.", "MPa", "E_m"),
            Output("base_stress", "Added stress at the bottom of the last layer.", "kPa", "σ_n"),
            Output("calculation_depth", "Depth of all layers.", "m", "z_n"),
        ),
        formulas=(
            "σ_z(z) = Σ K_j(z)·p_j, K_j from the corner values of C-1303",
            "s = ψ_s·Σ_i (∫ σ_z dz over layer i)/E_si",
            "s = s_1 + s_a",
            "E_m = ∫ σ_z dz/Σ_i (∫ σ_z dz over layer i/E_si)",
            "δ_n = Δs_n/s ≤ 2.5 %, Δs_n from the lowest Δz of C-3001",
        ),
        assumptions=(
            "All loads act at the same level.",
            "The point is the origin of x and y; it may lie anywhere.",
        ),
        limitations=(
            SCOPE,
            "Run the calculation for two points to get the tilt or the difference in settlement.",
            "The stiffness of the building, which evens out settlements, is not included.",
        ),
        sources=(
            gb50007("5.3.5, 5.3.7 and 5.3.9", "Settlement by layers with neighbouring loads by the corner method."),
        ),
        related=(
            "mechanical/C-3001",
            "mechanical/C-3002",
            "mechanical/C-1303",
        ),
        formula=_formula,
    )
)
