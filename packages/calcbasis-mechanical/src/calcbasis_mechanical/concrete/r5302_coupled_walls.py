"""mechanical/R-5302 — Coupled walls with a row of coupling beams."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-5302"


def _formula(v, ctx):
    high, storey, clear = v["height"] * 1000.0, v["storey_height"] * 1000.0, v["clear_span"] * 1000.0
    apart = v["axis_distance"] * 1000.0
    if clear >= apart:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: clear_span must be below axis_distance.",
            hint="axis_distance runs between the centres of the two walls.",
        )
    modulus = v["modulus"]
    a1, a2, i1, i2 = v["area_1"], v["area_2"], v["inertia_1"], v["inertia_2"]
    both = i1 + i2
    # a beam that bends in double curvature, softer by its own shear
    beam = v["beam_inertia"]
    if v["beam_area"] is not None:
        beam /= 1.0 + 12.0 * modulus * beam * 1.2 / (0.4 * modulus * v["beam_area"] * clear**2)
    squash = 1.0 / a1 + 1.0 / a2
    gamma = 12.0 * beam * apart / (storey * clear**3 * both)
    k2 = gamma * (apart + both * squash / apart)
    k = math.sqrt(k2)
    base = v["base_shear"] * 1000.0
    shape = v["load_shape"]

    def outer(z):
        """Moment of the load at height z and its first two derivatives."""
        if shape == "point":
            return base * (high - z), -base, 0.0
        if shape == "uniform":
            w = base / high
            return w * (high - z) ** 2 / 2.0, -w * (high - z), w
        w = 2.0 * base / high
        return (
            w * (high**2 / 3.0 - high * z / 2.0 + z**3 / (6.0 * high)),
            w * (z * z / (2.0 * high) - high / 2.0),
            w * z / high,
        )

    def part(z):
        m, m1, m2 = outer(z)
        third = 2.0 * base / high**2 if shape == "triangle" else 0.0
        return gamma / k2 * (m + m2 / k2), gamma / k2 * (m1 + third / k2)

    # scaled with the height, so that large values of k·H stay finite
    slope = -part(0.0)[1] / k
    top = -part(high)[0]

    def force(z):
        """Axial force of the walls and its derivative."""
        value, first = part(z)
        up, down = math.exp(-k * (high - z)), math.exp(-k * z)
        end = math.exp(-k * high)
        # N = Np + a·exp(-k(H - z)) + c·exp(-k·z)
        c = (top * end - slope) / (1.0 + end * end)
        a = top - c * end
        return value + a * up + c * down, first + k * (a * up - c * down)

    if k * high < 0.05:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the beams are too soft to couple the walls.",
            hint="Work out each wall as a cantilever and share the load by the moments of inertia.",
        )
    # the beam with the largest shear force: a coarse search, then halving on the slope of the shear flow
    steps = 400
    best = max(range(steps + 1), key=lambda n: -force(n * high / steps)[1])
    low, up = max(best - 1, 0) * high / steps, min(best + 1, steps) * high / steps
    for _ in range(60):
        mid = (low + up) / 2.0
        if k2 * force(mid)[0] < gamma * outer(mid)[0]:
            low = mid
        else:
            up = mid
    place = (low + up) / 2.0
    flow = -force(place)[1]
    whole = outer(0.0)[0]
    axial = force(0.0)[0]
    rest = whole - axial * apart
    shear = flow * storey
    # sway of a cantilever without beams, times E·I
    alone = base * high**3 * {"point": 1.0 / 3.0, "uniform": 1.0 / 8.0, "triangle": 11.0 / 60.0}[shape]
    sway = (alone - apart * (gamma * alone - axial) / k2) / (modulus * both)
    return {
        "wall_force": axial / 1000.0,
        "moment_1": rest * i1 / both / 1e6,
        "moment_2": rest * i2 / both / 1e6,
        "beam_shear": shear / 1000.0,
        "beam_moment": shear * clear / 2.0 / 1e6,
        "beam_place": place / 1000.0,
        "sway": sway,
        "coupling": 100.0 * axial * apart / whole,
        "stiffness_number": k * high,
        "base_moment": whole / 1e6,
        "beam_inertia_used": beam,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Coupled walls with a row of coupling beams",
        version="1.0.0",
        summary="Axial forces, moments, beam shear and sway of two walls that coupling beams join, with the beams spread evenly over the height (continuous medium method).",
        keywords=(
            "coupled shear walls",
            "coupling beams",
            "continuous medium",
            "coupling ratio",
            "degree of coupling",
            "lateral load",
            "双肢剪力墙",
            "联肢墙",
            "连续连杆法",
            "连梁剪力",
            "整体性系数",
        ),
        inputs=(
            positive("base_shear", "Lateral load on the pair of walls, all of it.", "kN", "V_0"),
            Param(
                "load_shape",
                "uniform: even load, as from wind on a low building. triangle: load that grows evenly from zero at the base, as from an earthquake. point: one force at the top.",
                kind="choice",
                choices=("uniform", "triangle", "point"),
            ),
            positive("height", "Height of the walls.", "m", "H"),
            positive("storey_height", "Height of a storey, the distance of the beams.", "m", "h"),
            positive("axis_distance", "Distance between the centres of the two walls.", "m", "l"),
            positive(
                "clear_span",
                "Span of the beams. Clear distance between the walls, often with half of the beam height added.",
                "m",
                "l_b",
            ),
            positive("area_1", "Area of wall 1.", "mm**2", "A_1"),
            positive("area_2", "Area of wall 2.", "mm**2", "A_2"),
            positive("inertia_1", "Moment of inertia of wall 1.", "mm**4", "I_1"),
            positive("inertia_2", "Moment of inertia of wall 2.", "mm**4", "I_2"),
            positive(
                "beam_inertia",
                "Moment of inertia of a coupling beam, for cracked beams with a reduced value.",
                "mm**4",
                "I_b",
            ),
            positive(
                "beam_area", "Area of a coupling beam, to count its own shear deformation.", "mm**2", "A_b", False
            ),
            positive("modulus", "Elastic modulus of the concrete.", "MPa", "E"),
        ),
        outputs=(
            Output("wall_force", "Axial force at the base: pull in one wall, push in the other.", "kN", "N"),
            Output("moment_1", "Moment at the base of wall 1.", "kN*m", "M_1"),
            Output("moment_2", "Moment at the base of wall 2.", "kN*m", "M_2"),
            Output("beam_shear", "Largest shear force of a coupling beam.", "kN", "V_b"),
            Output("beam_moment", "Moment at the ends of this beam.", "kN*m", "M_b"),
            Output("beam_place", "Height of this beam above the base.", "m", "z_m"),
            Output("sway", "Sway at the top from bending and axial forces of the walls.", "mm", "Δ"),
            Output("coupling", "Share of the overturning moment that the axial forces take.", "percent", "p_N"),
            Output(
                "stiffness_number",
                "Number for the coupling: below 1 the walls act alone, above 10 almost like one wall.",
                "1",
                "α_H",
            ),
            Output("base_moment", "Overturning moment at the base.", "kN*m", "M_0"),
            Output("beam_inertia_used", "Moment of inertia of the beam with its shear deformation.", "mm**4", "I_b0"),
        ),
        formulas=(
            "I_b0 = I_b/(1 + 12·E·I_b·1.2/(0.4·E·A_b·l_b²))",
            "γ = 12·I_b0·l/(h·l_b³·I), I = I_1 + I_2",
            "k² = γ·(l + I·(1/A_1 + 1/A_2)/l), α_H = k·H",
            "N″ − k²·N = −γ·M(z), N(H) = 0, N′(0) = 0",
            "V_b = max(−N′)·h, M_b = V_b·l_b/2",
            "M_1 = (M_0 − N·l)·I_1/I, M_2 = (M_0 − N·l)·I_2/I",
            "E·I·y″ = M(z) − N·l, Δ = y(H)",
            "p_N = N·l/M_0",
            "uniform: M_0 = V_0·H/2, triangle: M_0 = 2·V_0·H/3, point: M_0 = V_0·H",
        ),
        assumptions=(
            "The beams are spread evenly over the height, all are the same, and they have their point of zero moment in the middle.",
            "Both walls have the same section over the whole height, are fixed at the base and sway together.",
        ),
        limitations=(
            "Elastic theory without a design code. For few storeys, below about five, a frame analysis is more exact.",
            "The shear deformation of the walls is left out, so the sway is a little too small for low walls.",
            "A beam at the top or the base with half the stiffness is not modelled. The values of single beams differ a little from the smooth curve.",
        ),
        sources=(statics,),
        related=(
            "mechanical/R-5301",
            "mechanical/R-5304",
            "mechanical/R-5202",
        ),
        formula=_formula,
    )
)
