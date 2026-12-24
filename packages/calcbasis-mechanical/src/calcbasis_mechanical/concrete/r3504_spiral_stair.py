"""mechanical/R-3504 — Spiral stair slab with fixed ends."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-3504"

STEPS = 240
"""parts of one half of the stair in Simpson's rule"""


def twist_factor(b, h):
    """J of a rectangle over (short side)³·(long side)"""
    short, long = min(b, h), max(b, h)
    total = sum(math.tanh(n * math.pi * long / (2.0 * short)) / n**5 for n in range(1, 40, 2))
    return (1.0 - 192.0 * short / (math.pi**5 * long) * total) / 3.0


def parts(x, r, slope, load):
    """Bending across the slab, bending in its plane and twist at the angle x from the middle, each for the unit moment and the
    unit push in the middle and for the load. The middle of the stair lies on the first axis."""
    sin, cos, tan = math.sin(x), math.cos(x), math.tan(slope)
    cs, sn = math.cos(slope), math.sin(slope)
    # moment vectors about the point at the angle x, on the axes outwards at the middle, along the run there, and upwards
    unit = (1.0, 0.0, 0.0)
    push = (0.0, -r * x * tan, r * sin)
    weight = (load * r**2 * (1.0 - cos - x * sin), load * r**2 * (x * cos - sin), 0.0)
    tangent = (-sin * cs, cos * cs, sn)
    outward = (cos, sin, 0.0)
    normal = (sin * sn, -cos * sn, cs)

    def dot(a, b):
        return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

    return [[dot(m, axis) for m in (unit, push, weight)] for axis in (outward, normal, tangent)]


def _formula(v, ctx):
    r, half, slope = v["radius"], math.radians(v["angle"]) / 2.0, math.radians(v["slope"])
    b, h = 1000.0 * v["width"], v["thickness"]
    if h > b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the slab is thicker than it is wide.",
            hint="width is in m and thickness in mm.",
        )
    if v["width"] >= 2.0 * r:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the stair is wider than twice its radius.",
            hint="The radius goes to the middle of the width.",
        )
    flat, tall = b * h**3 / 12.0, h * b**3 / 12.0
    twist = twist_factor(b, h) * h**3 * b * v["torsion_share"]
    soft = (1.0 / flat, 1.0 / tall, 2.0 * (1.0 + v["poisson"]) / twist)
    q = v["line_load"]
    grid = [half * i / STEPS for i in range(STEPS + 1)]
    rows = [parts(x, r, slope, q) for x in grid]
    whole = [[0.0] * 3 for _ in range(3)]
    for i, row in enumerate(rows):
        rule = 1.0 if i in (0, STEPS) else (4.0 if i % 2 else 2.0)
        for a in range(2):
            for c in range(3):
                whole[a][c] += rule * sum(s * m[a] * m[c] for s, m in zip(soft, row, strict=True))
    (aa, ab, al), (ba, bb, bl) = whole[0], whole[1]
    base = aa * bb - ab * ba
    middle, push = (-al * bb + bl * ab) / base, (-bl * aa + al * ba) / base

    def total(row):
        return [middle * m[0] + push * m[1] + m[2] for m in row]

    forces = [total(row) for row in rows]
    end = forces[-1]
    cs, sn = math.cos(slope), math.sin(slope)
    drop = q * r * half
    return {
        "middle_moment": forces[0][0],
        "middle_push": push,
        "end_moment": end[0],
        "end_side_moment": end[1],
        "end_torsion": end[2],
        "largest_moment": max(abs(f[0]) for f in forces),
        "largest_side_moment": max(abs(f[1]) for f in forces),
        "largest_torsion": max(abs(f[2]) for f in forces),
        "end_axial": abs(drop * sn - push * math.sin(half) * cs),
        "end_vertical": drop,
        "length": 2.0 * r * half / cs,
        "height": 2.0 * r * half * math.tan(slope),
        "stiffness_ratio": soft[2] / soft[0],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Spiral stair slab with fixed ends",
        version="1.0.0",
        summary="Moments, twisting moment and forces of a free spiral stair slab of concrete that is built in at its top and bottom, under an even load, from the energy of the slab.",
        keywords=(
            "spiral stair",
            "helical stair",
            "helicoidal slab",
            "free stair",
            "fixed ends",
            "螺旋楼梯",
            "旋转楼梯",
            "无支承螺旋板",
            "扭矩",
            "楼梯内力",
        ),
        inputs=(
            positive("radius", "Radius of the middle line of the stair on the plan.", "m", "R"),
            Param(
                "angle",
                "Angle of the whole stair on the plan.",
                unit="deg",
                symbol="θ_0",
                hard_min=30.0,
                hard_max=360.0,
            ),
            Param(
                "slope",
                "Slope of the middle line from the horizontal.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_max=50.0,
            ),
            positive("width", "Width of the stair.", "m", "b"),
            positive("thickness", "Thickness of the slab at right angles to its slope.", "mm", "h"),
            positive(
                "line_load",
                "Even design load on one metre of the middle line on the plan, for the whole width.",
                "kN/m",
                "q",
            ),
            Param(
                "torsion_share",
                "Torsion stiffness that is left over the full value.",
                unit="1",
                symbol="k_t",
                default=1.0,
                default_reason="the uncracked slab",
                hard_min=0.05,
                hard_max=1.0,
            ),
            Param(
                "poisson",
                "Poisson ratio of concrete.",
                unit="1",
                symbol="ν",
                default=0.2,
                default_reason="GB/T 50010, 4.1.8",
                hard_min=0.0,
                hard_max=0.3,
            ),
        ),
        outputs=(
            Output("middle_moment", "Moment of the slab in the middle of the stair.", "kN*m", "M_0"),
            Output("middle_push", "Horizontal force in the middle, along the radius.", "kN", "H"),
            Output(
                "end_moment",
                "Moment of the slab at the ends. The sign is opposite to M_0 when the top is pulled there.",
                "kN*m",
                "M_e",
            ),
            Output("end_side_moment", "Moment in the plane of the slab at the upper end.", "kN*m", "M_n"),
            Output("end_torsion", "Twisting moment at the upper end.", "kN*m", "T_e"),
            Output("largest_moment", "Largest moment of the slab, without its sign.", "kN*m", "M_max"),
            Output(
                "largest_side_moment", "Largest moment in the plane of the slab, without its sign.", "kN*m", "M_nmax"
            ),
            Output("largest_torsion", "Largest twisting moment, without its sign.", "kN*m", "T_max"),
            Output("end_axial", "Axial force at the ends, a pull at one end and a push at the other.", "kN", "N_e"),
            Output("end_vertical", "Vertical load on each end.", "kN", "V"),
            Output("length", "Length along the slope.", "m", "l"),
            Output("height", "Height of the stair.", "m", "H_s"),
            Output("stiffness_ratio", "Bending stiffness across the slab over its torsion stiffness.", "1", "κ"),
        ),
        formulas=(
            "Middle of the stair: only M_0 and H are not zero, because the stair looks the same after half a turn about the radius there",
            "Moment vector at φ: M_0·(1, 0, 0) + H·R·(0, −φ·tan(α), sin(φ)) + q·R²·(1 − cos(φ) − φ·sin(φ), φ·cos(φ) − sin(φ), 0)",
            "M, M_n and T: its parts along the radius (cos φ, sin φ, 0), the normal of the slab (sin φ·sin α, −cos φ·sin α, cos α) and the axis (−sin φ·cos α, cos φ·cos α, sin α)",
            "∫(M·∂M/E·I + M_n·∂M_n/E·I_n + T·∂T/G·J)dφ = 0 for M_0 and for H, φ from 0 to θ_0/2",
            "I = b·h³/12, I_n = h·b³/12, G·J = k_t·E/[2·(1 + ν)]·β·h³·b, β as in R-2903",
            "V = q·R·θ_0/2, l = R·θ_0/cos(α), H_s = R·θ_0·tan(α)",
            "N_e = |V·sin(α) − H·sin(θ_0/2)·cos(α)|, κ = E·I/(G·J)",
        ),
        assumptions=(
            "The ends cannot move, turn or twist. The slab bends like a rod along its middle line.",
            "The load is even and acts on the middle line. A load on one side of the stair twists the slab more.",
            "Shear and axial forces do not change the length or shape of the slab.",
        ),
        limitations=(
            "For a wide stair with a small radius, the centre of the load lies outside the middle line. Put that extra twist into a shell model.",
            "The end moments depend on supports that really hold. A slab or beam at the ends that turns gives larger moments in the middle.",
            "Design the slab for all three moments together. Check the swing of a slim stair too.",
        ),
        sources=(statics,),
        related=(
            "mechanical/R-2903",
            "mechanical/R-3501",
            "mechanical/R-3502",
        ),
        formula=_formula,
    )
)
