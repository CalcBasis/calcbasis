"""mechanical/C-1306 — Stress in the ground below a strip load or an embankment."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._gb import SCOPE_FREE, is8009, not_negative, positive, statics, zero

CALC_ID = "mechanical/C-1306"
SCOPE = SCOPE_FREE


def _stress(x, z, width, slope):
    """Vertical stress over the load at distance x from the centre: line loads summed over the strip and the two ramps."""
    angle = lambda s: math.atan2(s - x, z)  # noqa: E731
    even = lambda s: angle(s) + math.sin(angle(s)) * math.cos(angle(s))  # noqa: E731
    half = width / 2.0
    total = (even(half) - even(-half)) / math.pi
    if slope > 0.0:
        for side in (1.0, -1.0):
            toe = half + slope
            here = side * x
            low, high = math.atan2(half - here, z), math.atan2(toe - here, z)
            flat = high + math.sin(high) * math.cos(high) - low - math.sin(low) * math.cos(low)
            total += ((toe - here) * flat + z * (math.cos(high) ** 2 - math.cos(low) ** 2)) / (math.pi * slope)
    return total


def _formula(v, ctx):
    q, z, x, width, slope = v["load"], v["depth"], v["distance"], v["crest_width"], v["slope_width"]
    if width + slope <= 0.0:
        raise CalcError(
            "missing_input", f"{CALC_ID}: the load has no width.", hint="Give crest_width, slope_width or both."
        )
    here = _stress(x, z, width, slope)
    return {
        "stress": q * here,
        "stress_factor": here,
        "stress_centre": q * _stress(0.0, z, width, slope),
        "stress_crest_edge": q * _stress(width / 2.0, z, width, slope),
        "stress_toe": q * _stress(width / 2.0 + slope, z, width, slope),
        "line_load": q * (width + slope),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stress in the ground below a strip load or an embankment",
        version="1.0.0",
        summary="Vertical stress at any depth and distance below a long even load, with or without sloping sides, on elastic ground.",
        keywords=(
            "strip load",
            "embankment load",
            "trapezoidal load",
            "vertical stress increase",
            "Boussinesq",
            "Osterberg",
            "long footing",
            "fill",
            "条形荷载",
            "条形基础附加应力",
            "梯形荷载",
            "路堤荷载",
            "填方",
            "附加应力",
            "大面积堆载",
        ),
        inputs=(
            positive("load", "Pressure of the strip, or unit weight times height for a fill.", "kPa", "q"),
            not_negative(
                "crest_width",
                "Width over which the full pressure acts: the strip, or the crest of the fill. 0 for a triangular fill.",
                "m",
                "b",
            ),
            zero(
                "slope_width",
                "Width of the slope on each side, on plan. The pressure falls to zero over it.",
                "m",
                "a",
                "the load ends at once, as below a footing",
            ),
            positive("depth", "Depth below the load.", "m", "z"),
            zero(
                "distance",
                "Distance of the point from the centre line.",
                "m",
                "x",
                "the point lies below the centre line",
            ),
        ),
        outputs=(
            Output("stress", "Vertical stress from the load at the point.", "kPa", "σ_z"),
            Output("stress_factor", "This stress over the pressure.", "1", "I_z"),
            Output("stress_centre", "Stress at this depth below the centre line.", "kPa", "σ_c"),
            Output("stress_crest_edge", "Stress at this depth below the edge of the full pressure.", "kPa", "σ_e"),
            Output("stress_toe", "Stress at this depth below the toe of the slope.", "kPa", "σ_t"),
            Output("line_load", "Load per metre of length.", "kN/m", "p_l"),
        ),
        formulas=(
            "σ_z = ∫ 2·p(s)·z³/(π·((x − s)² + z²)²) ds",
            "strip: I_z = (θ_2 + sin θ_2·cos θ_2 − θ_1 − sin θ_1·cos θ_1)/π",
            "tan θ_1 = (−b/2 − x)/z, tan θ_2 = (b/2 − x)/z",
            "slope: p(s) = q·(b/2 + a − |s|)/a",
            "σ_z = q·I_z, p_l = q·(b + a)",
        ),
        assumptions=(
            "The ground is uniform and elastic and the load does not stiffen it.",
            "The load is very long. At a length of ten widths the difference is below one percent down to a depth of three widths.",
        ),
        limitations=(
            SCOPE,
            "The weight of the soil itself is not included.",
            "A stiff layer below raises the stress above it, and a stiff crust spreads the load.",
            "Near the end of the strip use rectangles (C-1303).",
        ),
        sources=(
            is8009(
                "Appendix on stress distribution, line load",
                "Boussinesq stress of a line load, summed here over the width.",
            ),
            statics,
        ),
        related=(
            "mechanical/C-1303",
            "mechanical/C-1302",
            "mechanical/C-3105",
        ),
        formula=_formula,
    )
)
