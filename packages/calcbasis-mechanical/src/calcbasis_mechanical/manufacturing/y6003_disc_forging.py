"""mechanical/Y-6003 — disc forging: friction hill and force."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DISC_NOTES, SLAB, growth

CALC_ID = "mechanical/Y-6003"


def _ring_share(x: float) -> float:
    """(eˣ − 1 − x)/x², also for small x."""
    if x < 1e-3:
        return 0.5 + x / 6.0 + x * x / 24.0
    return (math.expm1(x) - x) / (x * x)


def _formula(v, ctx):
    radius, height, mu, stress = 0.5 * v["diameter"], v["height"], v["friction"], v["flow_stress"]
    root = math.sqrt(3.0)
    if root * mu >= 1.0:
        slide = 0.0
    elif mu * radius <= 1e-12 * height:
        slide = radius
    else:
        slide = min(radius, height / (2.0 * mu) * math.log(1.0 / (root * mu)))
    stick = radius - slide
    if stick < 1e-9 * radius:
        slide, stick = radius, 0.0
    x = 2.0 * mu * slide / height
    border = math.exp(x)
    # ∫p·r dr over the sliding ring and over the sticking disc, over σ_f
    ring = slide**2 * _ring_share(x) + stick * slide * growth(x)
    middle = border * stick**2 / 2.0 + stick**3 / (3.0 * root * height)
    mean = stress * 2.0 * (ring + middle) / radius**2
    if height > v["diameter"]:
        ctx.warn("high_block", "The piece is higher than wide: use the simple rule in mechanical/Y-6001.")
    return {
        "edge_pressure": stress,
        "peak_pressure": stress * (border + 2.0 * stick / (root * height)),
        "mean_pressure": mean,
        "force": mean * math.pi * radius**2 / 1000.0,
        "approximate_pressure": stress * (1.0 + 2.0 * mu * radius / (3.0 * height)),
        "sticking_diameter": 2.0 * stick,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Disc forging: friction hill and force",
        version="1.0.0",
        summary="Pressure at the edge, in the middle and on average for a round disc between flat dies, with sliding friction at the edge and sticking in the middle.",
        keywords=(
            "disc forging",
            "friction hill",
            "coin pressing",
            "forging pressure",
            "圆盘镦粗",
            "摩擦峰",
            "圆饼锻造",
            "压力分布",
        ),
        inputs=(
            Param("diameter", "Diameter at this moment.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param("height", "Height at this moment.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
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
            Output("approximate_pressure", "Mean pressure by the short formula for little friction.", "MPa", "p_a"),
            Output("sticking_diameter", "Diameter of the zone in the middle where the metal sticks.", "mm", "D_s"),
        ),
        formulas=(
            "p = σ_f·exp(2·μ·(D/2 − r)/h) while μ·p < σ_f/√3",
            "D_s = D − (h/μ)·ln(1/(√3·μ))",
            "p = σ_f/(√3·μ) + 2·σ_f·(D_s/2 − r)/(√3·h) for r < D_s/2",
            "F = ∫p·2·π·r dr = p_m·π·D²/4",
            "p_a = σ_f·(1 + μ·D/(3·h))",
        ),
        assumptions=(
            "Von Mises metal without hardening over the radius; the pressure is the same over the height.",
            "Flat, parallel dies wider than the disc.",
        ),
        limitations=(
            "Give the dimensions at the moment of interest; the diameter grows as the height falls.",
            "The source sets the shear strength equal to the pressure at the edge for sticking; here it is the von Mises value, flow stress over √3.",
        ),
        sources=(
            DISC_NOTES,
            SLAB,
        ),
        related=(
            "mechanical/Y-6001",
            "mechanical/Y-6002",
            "mechanical/Y-6005",
        ),
        formula=_formula,
    )
)
