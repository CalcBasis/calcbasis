"""mechanical/Y-6002 — plane strain forging: friction hill and force."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import PLANE_NOTES, SLAB, growth

CALC_ID = "mechanical/Y-6002"


def _formula(v, ctx):
    half, height, mu = 0.5 * v["width"], v["height"], v["friction"]
    plane = 2.0 * v["flow_stress"] / math.sqrt(3.0)
    if mu >= 0.5:
        slide = 0.0
    elif mu * half <= 1e-12 * height:
        slide = half
    else:
        slide = min(half, height / (2.0 * mu) * math.log(1.0 / (2.0 * mu)))
    stick = half - slide
    if stick < 1e-9 * half:
        slide, stick = half, 0.0
    x = 2.0 * mu * slide / height
    border = math.exp(x)  # pressure where sliding turns into sticking, over Y'
    share = slide * growth(x) + stick * border + stick**2 / (2.0 * height)
    factor = share / half
    if height > v["width"]:
        ctx.warn("high_block", "The bar is higher than wide: it bulges and shears, and the slab method does not hold.")
    return {
        "edge_pressure": plane,
        "peak_pressure": plane * (border + stick / height),
        "mean_pressure": plane * factor,
        "force": plane * factor * v["width"] * v["length"] / 1000.0,
        "pressure_factor": factor,
        "sticking_width": 2.0 * stick,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Plane strain forging: friction hill and force",
        version="1.0.0",
        summary="Pressure at the edge, in the middle and on average for a long bar pressed between flat dies, with sliding friction at the edge and sticking in the middle.",
        keywords=(
            "friction hill",
            "plane strain compression",
            "forging pressure",
            "slab method",
            "摩擦峰",
            "平面应变",
            "镦粗压力分布",
            "主应力法",
        ),
        inputs=(
            Param(
                "width",
                "Width of the contact, in the direction in which the metal flows.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("height", "Height at this moment.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "length",
                "Length of the bar, in the direction in which it does not flow.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow_stress",
                "Flow stress in uniaxial compression at this moment.",
                unit="MPa",
                symbol="σ_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("friction", "Coefficient of friction at the tools.", symbol="μ", hard_min=0.0, hard_max=1.0),
        ),
        outputs=(
            Output("edge_pressure", "Pressure at the edge.", "MPa", "p_e"),
            Output("peak_pressure", "Pressure in the middle.", "MPa", "p_max"),
            Output("mean_pressure", "Mean pressure.", "MPa", "p_m"),
            Output("force", "Force on the dies.", "kN", "F"),
            Output("pressure_factor", "Mean pressure over plane strain flow stress.", "1", "Q_p"),
            Output("sticking_width", "Width of the zone in the middle where the metal sticks.", "mm", "b_s"),
        ),
        formulas=(
            "Y' = 2·σ_f/√3",
            "p = Y'·exp(2·μ·(b/2 − x)/h) while μ·p < Y'/2",
            "b_s = b − (h/μ)·ln(1/(2·μ))",
            "p = Y'/(2·μ) + Y'·(b_s/2 − x)/h for x < b_s/2",
            "F = p_m·b·l",
        ),
        assumptions=(
            "Von Mises metal without hardening across the section; the pressure is the same over the height.",
            "The bar is much longer than wide, or held at its ends, so that it does not spread lengthwise.",
        ),
        limitations=(
            "Give the dimensions at the moment of interest; the width grows as the height falls.",
            "Friction can never be larger than the shear strength of the metal: that is where the sticking zone comes from.",
        ),
        sources=(
            PLANE_NOTES,
            SLAB,
        ),
        related=(
            "mechanical/Y-6003",
            "mechanical/Y-6001",
            "mechanical/Y-6102",
        ),
        formula=_formula,
    )
)
