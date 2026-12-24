"""mechanical/R-3308 — Punching of a flat slab with moment transfer (IS 456)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    CUBE_STRENGTH,
    SCOPE_IS,
    check_range,
    is456,
)

CALC_ID = "mechanical/R-3308"


def _formula(v, ctx):
    f, d, place = v["concrete_strength"], v["effective_depth"], v["position"]
    check_range("is456", f, None, CALC_ID)
    c1, c2 = v["column_length"], v["column_width"]
    over1, over2 = v["edge_distance"], v["side_edge_distance"]
    # sides of the critical section: along the first moment and across it
    if place == "interior":
        a1, a2 = c1 + d, c2 + d
        sides = ((a1, 0.0, a2 / 2.0), (a1, 0.0, -a2 / 2.0), (0.0, a1 / 2.0, a2), (0.0, -a1 / 2.0, a2))
    elif place == "edge":
        a1, a2 = c1 + d / 2.0 + over1, c2 + d
        sides = ((a1, 0.0, a2 / 2.0), (a1, 0.0, -a2 / 2.0), (0.0, a1 / 2.0, a2))
    else:
        a1, a2 = c1 + d / 2.0 + over1, c2 + d / 2.0 + over2
        sides = ((a1, 0.0, a2 / 2.0), (0.0, a1 / 2.0, a2))
    around = sum(side[0] if side[0] > 0.0 else side[2] for side in sides)
    area = around * d
    # each side runs along axis 1 (length, centre 1, centre 2) or along axis 2 (0, centre 1, length)
    first = (
        sum(size * d * at for size, at, _ in ((s[0], s[1], 0) if s[0] > 0.0 else (s[2], s[1], 0) for s in sides)) / area
    )
    second = sum((s[0] * d * s[2]) if s[0] > 0.0 else 0.0 for s in sides) / area
    j1 = j2 = cross = 0.0
    for length, at, other in sides:
        if length > 0.0:
            j1 += length**3 * d / 12.0 + length * d * (at - first) ** 2
            j2 += length * d * (other - second) ** 2
            cross += length * d * (at - first) * (other - second)
        else:
            j1 += other * d * (at - first) ** 2
            j2 += other**3 * d / 12.0 + other * d * second**2
            cross += other * d * (at - first) * (0.0 - second)
    push = v["shear"] * 1e3
    share1 = 1.0 - 1.0 / (1.0 + 2.0 / 3.0 * math.sqrt(a1 / a2))
    share2 = 1.0 - 1.0 / (1.0 + 2.0 / 3.0 * math.sqrt(a2 / a1))
    m1, m2 = share1 * v["moment"] * 1e6, share2 * v["cross_moment"] * 1e6
    # the inner corner and the free ends of the critical section
    inner1 = a1 / 2.0 - first
    outer1 = a1 / 2.0 + first
    inner2 = a2 / 2.0 - second
    outer2 = a2 / 2.0 + second
    if place == "corner":
        spots = ((inner1, inner2), (-outer1, inner2), (inner1, -outer2))
    else:
        spots = ((inner1, inner2), (-outer1, inner2), (inner1, -outer2), (-outer1, -outer2))
    even = push / area
    stresses = [even]
    for sign2 in (1.0,) if place == "corner" else (1.0, -1.0):
        for sign1 in (1.0, -1.0) if place == "interior" else (1.0,):
            for y1, y2 in spots:
                if place == "corner":
                    # both moments press the inner corner. The section has no axis of symmetry, so its product of area counts
                    base = j1 * j2 - cross**2
                    stresses.append(even + (m1 * (j2 * y1 - cross * y2) + m2 * (j1 * y2 - cross * y1)) / base)
                else:
                    stresses.append(even + sign1 * m1 * y1 / j1 + sign2 * m2 * y2 / j2)
    highest = max(stresses)
    short, long = min(c1, c2), max(c1, c2)
    shape = min(0.5 + short / long, 1.0)
    own = 0.25 * math.sqrt(f)
    allowed = shape * own
    result = {
        "largest_stress": highest,
        "even_stress": even,
        "allowed_stress": allowed,
        "utilization": 100.0 * highest / allowed,
        "stress_with_steel": 1.5 * own,
        "perimeter": around,
        "section_length": a1,
        "section_width": a2,
        "centre_distance": inner1,
        "shear_share": share1,
        "cross_shear_share": share2,
        "polar_property": j1,
    }
    if highest > 1.5 * own * (1.0 + 1e-9):
        ctx.warn(
            "slab_too_thin",
            "The stress is above 1.5 τ_c. Shear steel does not help. Use a thicker slab, a drop panel or a larger column.",
        )
    elif highest > allowed * (1.0 + 1e-9):
        fy = 0.87 * min(v["shear_steel_strength"], 415.0)
        result["shear_steel"] = 1e3 * (highest - 0.5 * own) * around / fy
        ctx.warn(
            "shear_steel_needed",
            "The slab needs shear steel. Check further sections outwards until the stress is below half of τ_c.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Punching of a flat slab with moment transfer (IS 456)",
        version="1.0.0",
        summary="Shear stress around an inner, edge or corner column of a flat slab from the column load and the moments that pass into the column, to IS 456:2000, clause 31.6.",
        keywords=(
            "punching shear",
            "two-way shear",
            "unbalanced moment",
            "flat slab",
            "moment transfer",
            "edge column",
            "corner column",
            "IS 456",
            "印度规范",
            "板冲切",
            "不平衡弯矩",
            "边柱冲切",
        ),
        inputs=(
            Param(
                "position", "Place of the column in the slab.", kind="choice", choices=("interior", "edge", "corner")
            ),
            positive(
                "column_length",
                "Size of the column in the direction of the moment. At an edge, at right angles to the edge.",
                "mm",
                "c_1",
            ),
            positive("column_width", "Size of the column across it.", "mm", "c_2"),
            positive("effective_depth", "Mean effective depth of the slab or drop panel.", "mm", "d"),
            positive("shear", "Design force that the column passes to the slab.", "kN", "V"),
            not_negative(
                "moment",
                "Design moment that passes into the column in the direction of column_length, about the centroid of the critical section.",
                "kN*m",
                "M_1",
            ),
            zero(
                "cross_moment",
                "The same moment in the direction of column_width.",
                "kN*m",
                "M_2",
                "no moment in this direction",
            ),
            CUBE_STRENGTH,
            zero(
                "edge_distance",
                "Edge or corner column: distance from the outer face of the column to the free edge that crosses column_length.",
                "mm",
                "u_1",
                "the column is flush with the edge",
            ),
            zero(
                "side_edge_distance",
                "Corner column: distance from the column to the other free edge.",
                "mm",
                "u_2",
                "the column is flush with the edge",
            ),
            Param(
                "shear_steel_strength",
                "Characteristic yield strength of the shear steel. At most 415 MPa counts.",
                unit="MPa",
                symbol="f_yv",
                default=415.0,
                default_reason="Fe 415, the most that counts",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("largest_stress", "Largest shear stress.", "MPa", "τ_v"),
            Output("even_stress", "Shear stress from the force alone.", "MPa", "τ_V"),
            Output("allowed_stress", "Largest shear stress without shear steel.", "MPa", "τ_1"),
            Output("utilization", "Largest over allowed stress.", "percent", "η"),
            Output("stress_with_steel", "Largest shear stress with shear steel.", "MPa", "τ_2"),
            Output(
                "shear_steel",
                "Shear steel all around the column on each metre outwards, if needed. Times the spacing of the rings it gives the legs of one ring.",
                "mm**2/m",
                "a_v",
            ),
            Output("perimeter", "Length of the critical section.", "mm", "b_o"),
            Output("section_length", "Its size in the direction of column_length.", "mm", "a_1"),
            Output("section_width", "Its size across this direction.", "mm", "a_2"),
            Output(
                "centre_distance", "Distance from its inner side to its centroid, along column_length.", "mm", "x_1"
            ),
            Output("shear_share", "Share of the first moment that acts as uneven shear.", "1", "γ_1"),
            Output("cross_shear_share", "The same for the second moment.", "1", "γ_2"),
            Output(
                "polar_property", "Second moment of area of the critical section for the first moment.", "mm**4", "J_1"
            ),
        ),
        formulas=(
            "Interior: a_1 = c_1 + d, a_2 = c_2 + d, b_o = 2·(a_1 + a_2)",
            "Edge: a_1 = c_1 + d/2 + u_1, a_2 = c_2 + d, b_o = 2·a_1 + a_2",
            "Corner: a_1 = c_1 + d/2 + u_1, a_2 = c_2 + d/2 + u_2, b_o = a_1 + a_2",
            "τ_V = V/(b_o·d)",
            "τ_v = largest of τ_V + γ_1·M_1·y_1/J_1 + γ_2·M_2·y_2/J_2 along the section",
            "γ_1 = 1 − 1/[1 + (2/3)·√(a_1/a_2)], γ_2 = 1 − 1/[1 + (2/3)·√(a_2/a_1)]",
            "J_1 = Σ[l_i³·d/12 + l_i·d·(e_i − e_0)²] over the sides, the first part only for sides along c_1; J_2 in the same way",
            "Interior: x_1 = a_1/2. Edge: x_1 = a_1²/b_o",
            "τ_1 = k_s·τ_c, k_s = min(0.5 + c_min/c_max, 1), τ_c = 0.25·√f_ck, η = τ_v/τ_1",
            "τ_2 = 1.5·τ_c, a_v = (τ_v − 0.5·τ_c)·b_o/(0.87·f_yv)",
        ),
        assumptions=(
            "The moment at an edge or corner presses the inner side of the critical section, as gravity loads do.",
            "The moment is about the centroid of the critical section. If you know it about the column, take off V times the distance between both centres.",
        ),
        limitations=(
            SCOPE_IS,
            "For a circular column use a square with the same area, side 0.886 times the diameter.",
            "A corner section has no axis of symmetry, so the calculation uses its product of area too.",
            "Openings near the column shorten the critical section (31.6.1.2) and are not counted. If the edge is farther away than the inner section is long, check the column as interior too.",
            "The rest of the moment goes through bending in a strip of the column width plus 1.5 slab depths on each side (31.3.3).",
            "For footings see mechanical/C-4307.",
        ),
        sources=(
            is456("31.6", "Critical section, stress and strength in punching."),
            is456("31.3.3", "Share of the moment that goes through bending."),
        ),
        related=(
            "mechanical/C-4307",
            "mechanical/R-3204",
            "mechanical/R-3303",
            "mechanical/R-3301",
        ),
        formula=_formula,
    )
)
