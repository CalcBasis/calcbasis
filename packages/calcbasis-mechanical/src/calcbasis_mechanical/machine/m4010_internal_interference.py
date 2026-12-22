"""mechanical/M-4010 — interference of an internal gear pair."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._gear import INVOLUTE, involute
from ._internal_gear import INTERNAL, RING_PAIR, ring_mesh

CALC_ID = "mechanical/M-4010"
CORNERS = Source(
    title="Tip corners of pinion and ring outside the mesh",
    license_status="own_derivation",
    note="Fouling: where the two tip circles cross, the corner of the pinion tooth has to be ahead of the corner of the ring tooth. Radial assembly: while "
    "the pinion moves in along the line of centres, no pinion corner may stand wider than the ring corner in its way; the narrowest place is where both "
    "corners are equally far from this line and stay so for a small change of the tooth position. Tooth positions are taken as continuous.",
)


def _formula(v, ctx):
    m = ring_mesh(CALC_ID, v)
    pinion, ring = m.first, m.ring
    r1, r2 = m.tip_1 / 2.0, m.tip_2 / 2.0
    inv_1 = involute(math.acos(pinion.d_b / m.tip_1))
    inv_2 = involute(math.acos(ring.d_b / m.tip_2))
    out = {
        "involute_margin": m.reach_2 - m.line,
        "smallest_ring_tip": 2.0 * math.hypot(ring.d_b / 2.0, m.line),
        "centre_distance_result": m.a,
        "working_pressure_angle": math.degrees(m.alpha_wt),
        "teeth_difference": float(ring.z - pinion.z),
    }
    first = m.reach_2 >= m.line * (1.0 - 1e-9)
    # corner angles from the line of centres where the tip circles cross
    at_1 = math.acos(max(-1.0, min(1.0, (r2**2 - r1**2 - m.a**2) / (2.0 * m.a * r1))))
    at_2 = math.acos(max(-1.0, min(1.0, (r2**2 - r1**2 + m.a**2) / (2.0 * m.a * r2))))
    working = involute(m.alpha_wt)
    fouling = at_1 + inv_1 - working - ring.z / pinion.z * (at_2 + inv_2 - working)
    out["fouling_margin"] = math.degrees(fouling)
    second = fouling >= -1e-12
    # radial assembly, with the tooth thickness itself so that play helps
    k = pinion.z / ring.z
    square = ((r1 / r2) ** 2 - k * k) / (1.0 - k * k)
    third = square < 1.0  # otherwise the pinion is as wide as the opening of the ring
    if 0.0 < square < 1.0:
        wide_2 = math.asin(math.sqrt(square))
        wide_1 = math.asin(min(1.0, r2 / r1 * math.sin(wide_2)))
        half_1 = pinion.thickness(m.tip_1) / m.tip_1
        half_2 = ring.thickness(m.tip_2) / m.tip_2
        radial = wide_1 - half_1 - (wide_2 - half_2) / k
        out["assembly_margin"] = math.degrees(radial)
        third = radial >= -1e-12
    if not first:
        ctx.warn(
            "involute_interference",
            "The ring tip reaches below the base circle of the pinion and cuts into its flank. Raise the tip diameter of the ring.",
        )
    if not second:
        ctx.warn(
            "fouling",
            "The tips collide outside the mesh. Use a larger difference of teeth, shorter teeth or more pressure angle.",
        )
    if not third:
        ctx.warn("axial_assembly", "The pinion cannot be put in radially. Slide it in along the axis.")
    out["runs"] = 1.0 if first and second else 0.0
    out["radial_assembly"] = 1.0 if third else 0.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Interference of internal gears",
        version="1.0.0",
        summary="Checks whether a pinion runs in a ring gear without the ring tip cutting the flank and without the tips colliding, and whether the pinion "
        "can be put in radially.",
        keywords=(
            "internal gear interference",
            "tip fouling",
            "trochoid interference",
            "trimming interference",
            "radial assembly pinion ring gear",
            "minimum tooth difference",
            "内齿轮干涉",
            "齿廓重叠干涉",
            "内啮合干涉",
            "少齿差干涉",
            "径向装配",
        ),
        inputs=RING_PAIR,
        outputs=(
            Output("runs", "1 when the pair runs without interference, otherwise 0.", "1", "i_r"),
            Output("radial_assembly", "1 when the pinion can be put in radially, otherwise 0.", "1", "i_a"),
            Output("involute_margin", "How far the ring tip stays clear of the end of the pinion flank.", "mm", "Δ g"),
            Output("fouling_margin", "Angle of the pinion between the tip corners where the tips cross.", "deg", "Δ θ"),
            Output("assembly_margin", "Smallest angle between the tip corners during radial assembly.", "deg", "Δ φ"),
            Output("smallest_ring_tip", "Smallest ring tip diameter that does not cut the flank.", "mm", "d_a2min"),
            Output("centre_distance_result", "Centre distance.", "mm", "a_w"),
            Output("working_pressure_angle", "Transverse working pressure angle.", "deg", "α_wt"),
            Output("teeth_difference", "Difference of the numbers of teeth.", "1", "Δ z"),
        ),
        formulas=(
            "Δg = √(d_a2² − d_b2²)/2 − a_w·sin α_wt, d_a2min = √(d_b2² + 4·a_w²·sin²α_wt)",
            "cos θ_1 = (r_a2² − r_a1² − a_w²)/(2·a_w·r_a1), cos θ_2 = (r_a2² − r_a1² + a_w²)/(2·a_w·r_a2)",
            "Δθ = θ_1 + inv α_a1 − inv α_wt − (z_2/z_1)·(θ_2 + inv α_a2 − inv α_wt)",
            "sin²φ_2 = [(r_a1/r_a2)² − k²]/(1 − k²), k = z_1/z_2, sin φ_1 = (r_a2/r_a1)·sin φ_2",
            "Δφ = φ_1 − ψ_1 − (φ_2 − ψ_2)/k",
            "ψ_1: half tip angle of the pinion tooth, ψ_2: half tip angle of the ring space",
            "cos α_a = d_b/d_a, i_r = 1 if Δg ≥ 0 and Δθ ≥ 0, i_a = 1 if Δφ ≥ 0",
        ),
        assumptions=("Sharp tip corners; chamfers and roundings leave more room.",),
        limitations=(
            "Root fillets are not checked; see the tip clearances in mechanical/M-4004.",
            "The shaper cutter that makes the ring has its own interference with the ring.",
            "Leave a margin for tolerances and for the bending of the teeth.",
        ),
        sources=(CORNERS, INTERNAL, INVOLUTE),
        related=("mechanical/M-4004", "mechanical/M-4008", "mechanical/M-4709"),
        formula=_formula,
    )
)
