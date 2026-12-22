"""mechanical/M-1101 — roughness that a round tool nose leaves on a turned or milled surface."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._drive import positive
from ._strength import bisect, optional

CALC_ID = "mechanical/M-1101"
SCALLOPS = Source(
    title="Row of circular arcs left by a round tool nose",
    license_status="own_derivation",
    note="The nose of radius r leaves an arc in every feed f. The height of the ridges is r − √(r² − f²/4). The mean line, the mean "
    "deviation Ra and the root mean square Rq follow by integrating the arc. For a small feed they become f²/(8·r), "
    "f²/(18·√3·r) and f²/(12·√5·r).",
)


def _profile(feed: float, radius: float) -> tuple[float, float, float]:
    """Height, mean deviation and root mean square of the arcs, in the unit of the radius."""
    half = feed / 2.0
    s = half / radius
    if s < 0.02:  # series; the closed form would lose digits
        base = feed * feed / radius
        q = s * s
        return (
            base / 8.0 * (1.0 + q / 4.0),
            base / (18.0 * math.sqrt(3.0)) * (1.0 + 4.0 * q / 15.0),
            base / (12.0 * math.sqrt(5.0)) * (1.0 + 2.0 * q / 7.0),
        )

    def rise(x: float) -> float:
        return x * x / (radius + math.sqrt(radius * radius - x * x))

    def area(x: float) -> float:
        return radius * x - (x * math.sqrt(radius * radius - x * x) + radius * radius * math.asin(x / radius)) / 2.0

    mean = area(half) / half
    cross = math.sqrt(mean * (2.0 * radius - mean))
    # mean of the square of the rise: ∫(r − y)² = 2·r·∫(r − y) − ∫x²
    square = 2.0 * radius * mean - half * half / 3.0
    return rise(half), 2.0 * (mean * cross - area(cross)) / half, math.sqrt(square - mean * mean)


def _feed(target: float, radius: float, which: int) -> float:
    return bisect(lambda f: _profile(f, radius)[which] - target, 1e-9 * radius, 2.0 * radius * (1.0 - 1e-12))


def _formula(v, ctx):
    feed, radius = v["feed"], v["nose_radius"]
    if feed > radius * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at a feed of {feed:g} mm the straight edges beside the nose of {radius:g} mm cut too.",
            hint="Give a feed of at most the nose_radius.",
        )
    height, mean, square = _profile(feed, radius)
    out = {
        "total_height": height * 1e3,
        "mean_roughness": mean * 1e3,
        "rms_roughness": square * 1e3,
        "height_ratio": height / mean,
    }
    if mean * 1e3 < 0.4:
        ctx.warn(
            "very_fine",
            "Below about Ra 0.4 µm the real surface is rougher than calculated: the edge, vibration and built-up material count more.",
        )
    limits = []
    for name, which in (("allowed_mean_roughness", 1), ("allowed_height", 0)):
        if v[name] is not None:
            target = v[name] / 1e3
            limits.append(radius if target >= _profile(radius, radius)[which] else _feed(target, radius, which))
    if limits:
        out["largest_feed"] = min(limits)
        if feed > min(limits) * (1.0 + 1e-9):
            ctx.warn(
                "too_rough",
                f"The surface gets rougher than allowed. Feed at most {min(limits):.4g} mm, or use a larger nose.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Roughness of a turned surface from feed and nose radius",
        version="1.0.0",
        summary="Theoretical roughness Ra, Rz and Rq of a surface turned with a round tool nose or milled with a ball end mill, and the "
        "largest feed for a wanted roughness.",
        keywords=(
            "surface roughness turning",
            "feed and nose radius",
            "theoretical roughness",
            "Ra from feed",
            "scallop height",
            "ball end mill stepover",
            "cusp height",
            "车削粗糙度",
            "表面粗糙度 进给量",
            "刀尖圆弧半径",
            "残留高度",
            "球头铣刀行距",
        ),
        inputs=(
            positive("feed", "Feed per turn, or the step between two passes of a ball end mill.", "mm", "f"),
            positive("nose_radius", "Radius of the tool nose or of the ball.", "mm", "r"),
            optional("allowed_mean_roughness", "Largest allowed mean roughness Ra.", "um", "Ra_zul"),
            optional("allowed_height", "Largest allowed height Rz.", "um", "Rz_zul"),
        ),
        outputs=(
            Output("mean_roughness", "Mean roughness.", "um", "Ra"),
            Output("total_height", "Height of the ridges.", "um", "Rz"),
            Output("rms_roughness", "Root mean square roughness.", "um", "Rq"),
            Output("largest_feed", "Largest feed for the wanted roughness.", "mm", "f_max"),
            Output("height_ratio", "Height over mean roughness.", "1", "Rz/Ra", intermediate=True),
        ),
        formulas=(
            "Rz = r − √(r² − f²/4) ≈ f²/(8·r)",
            "z(x) = r − √(r² − x²), z_m = (2/f)·∫ z dx from 0 to f/2",
            "Ra = (2/f)·∫ |z − z_m| dx ≈ f²/(18·√3·r)",
            "Rq = √[(2/f)·∫ (z − z_m)² dx] ≈ f²/(12·√5·r)",
        ),
        assumptions=(
            "Only the round nose cuts: the feed is not larger than its radius. The tool is sharp and does not vibrate.",
        ),
        limitations=(
            "Real surfaces are rougher, often by a third to a half at small feeds.",
            "Wiper inserts leave a much smoother surface and are not covered.",
            "The ratio of Rz to Ra of about 3.9 holds for this shape only. It is no general conversion.",
        ),
        sources=(SCALLOPS,),
        related=("mechanical/M-1415", "mechanical/M-2402"),
        formula=_formula,
    )
)
