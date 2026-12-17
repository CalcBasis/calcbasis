"""mechanical/V-7102 — linearization of a stress distribution through the wall: membrane, bending, peak."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-7102"

LINEARIZATION = Source(
    title="Stress linearization along a stress classification line (statics of the section); as described in "
    "ASME Section VIII Division 2, Annex 5-A",
    license_status="method_cited",
    note="For one stress component along a line through the wall of thickness t: membrane σ_m = (1/t)·∫σ dx, the "
    "average; bending σ_b = (6/t²)·∫σ·(t/2 − x) dx, the surface value of the linear part with the same moment; "
    "peak = total − (membrane + bending) at each surface. The integrals are evaluated exactly for straight "
    "lines between the points given. These are the definitions of the equivalent linear distribution; the "
    "annex text and its guidance on choosing lines and components were not read.",
)


def linearize(points: list[tuple[float, float]]) -> tuple[float, float]:
    """(membrane, bending at the first surface) of σ(x) given as points (x, σ) with x increasing from 0."""
    t = points[-1][0]
    force = moment = 0.0
    for (x1, s1), (x2, s2) in zip(points, points[1:], strict=False):
        h = x2 - x1
        force += 0.5 * (s1 + s2) * h
        # ∫ σ·(t/2 − x) dx for a linear piece, exact
        a1, a2 = t / 2.0 - x1, t / 2.0 - x2
        moment += h / 6.0 * (s1 * (2.0 * a1 + a2) + s2 * (a1 + 2.0 * a2))
    return force / t, 6.0 * moment / (t * t)


def _formula(v, ctx):
    points = [(row["position"], row["stress"]) for row in v["points"]]
    if points[0][0] != 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the first point must be at position 0, the first surface.",
            hint="Positions are measured along the line from one surface; the last point is the other surface.",
        )
    if any(b[0] <= a[0] for a, b in zip(points, points[1:], strict=False)):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the positions must increase from row to row.",
            hint="List the points in order from the first surface to the other.",
        )
    membrane, bending = linearize(points)
    first, last = points[0][1], points[-1][1]
    if len(points) < 5:
        ctx.warn(
            "few_points",
            "Fewer than 5 points: straight lines between them may miss the shape of the distribution near a notch.",
        )
    return {
        "membrane_stress": membrane,
        "bending_stress": bending,
        "membrane_plus_bending_first": membrane + bending,
        "membrane_plus_bending_last": membrane - bending,
        "peak_stress_first": first - (membrane + bending),
        "peak_stress_last": last - (membrane - bending),
        "thickness": points[-1][0],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stress linearization through the wall (membrane, bending, peak)",
        version="1.0.0",
        summary=(
            "Splits one stress component given at points across the wall, as read from a finite element "
            "result along a line, into its membrane part, its bending part and the peak at each surface."
        ),
        keywords=(
            "stress linearization",
            "stress classification line",
            "membrane stress",
            "bending stress",
            "peak stress",
            "SCL",
            "应力线性化",
            "薄膜应力",
            "弯曲应力",
            "峰值应力",
            "应力分类线",
        ),
        inputs=(
            Param(
                "points",
                "Stress along the line through the wall, from one surface (position 0) to the other.",
                kind="table",
                fields=(
                    Param("position", "Distance from the first surface along the line.", unit="mm", hard_min=0.0),
                    Param(
                        "stress",
                        "Stress component at that point (the same component at every point).",
                        unit="MPa",
                        hard_min=-1e5,
                        hard_max=1e5,
                    ),
                ),
                min_rows=2,
                max_rows=200,
            ),
        ),
        outputs=(
            Output("membrane_stress", "Membrane part, the average over the wall.", "MPa", "σ_m"),
            Output("bending_stress", "Bending part at the first surface (opposite sign at the other).", "MPa", "σ_b"),
            Output("membrane_plus_bending_first", "Membrane plus bending at the first surface.", "MPa", "σ_m + σ_b"),
            Output("membrane_plus_bending_last", "Membrane plus bending at the other surface.", "MPa", "σ_m − σ_b"),
            Output("peak_stress_first", "Peak part at the first surface.", "MPa", "σ_F1"),
            Output("peak_stress_last", "Peak part at the other surface.", "MPa", "σ_F2"),
            Output("thickness", "Length of the line.", "mm", "t", intermediate=True),
        ),
        formulas=(
            "σ_m = (1/t)·∫σ dx",
            "σ_b = (6/t²)·∫σ·(t/2 − x) dx",
            "σ_F = σ(surface) − (σ_m ± σ_b)",
        ),
        assumptions=(
            "The stress varies linearly between the points given; the line is straight and normal to the mid-surface.",
        ),
        limitations=(
            "One component at a time: linearize each of the six components, then form the equivalent stress "
            "of the membrane and of the membrane plus bending tensors (mechanical/V-7103). Design codes leave "
            "the bending of some components (through-thickness and shear) out.",
            "No correction for wall curvature in thick shells; the choice of lines and the classification "
            "into primary and secondary follow the design code.",
        ),
        sources=(LINEARIZATION,),
        related=("mechanical/V-7103", "mechanical/V-2016", "mechanical/V-2014"),
        formula=_formula,
    )
)
