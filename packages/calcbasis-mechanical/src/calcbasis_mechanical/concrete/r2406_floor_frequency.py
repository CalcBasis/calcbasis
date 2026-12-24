"""mechanical/R-2406 — Natural frequency of a concrete floor (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    SCOPE,
    gb50010,
    jgj3,
    statics,
)

CALC_ID = "mechanical/R-2406"
ROOTS = {"simple": math.pi**2, "fixed": 22.3733, "fixed_simple": 15.4182, "cantilever": 3.51602}
LIMITS = {"home": 5.0, "office": 4.0, "public": 3.0}


def _formula(v, ctx):
    span, stiffness, mass = v["span"], v["stiffness"] * 1000.0, v["mass"]
    alone = ROOTS[v["ends"]] / (2.0 * math.pi) * math.sqrt(stiffness / (mass * span**4))
    support = v["support_frequency"]
    whole = alone if support is None else 1.0 / math.sqrt(1.0 / alone**2 + 1.0 / support**2)
    limit = LIMITS[v["use"]]
    result = {"frequency": whole, "limit": limit, "utilization": 100.0 * limit / whole, "own_frequency": alone}
    room = 1.0 / limit**2 - (0.0 if support is None else 1.0 / support**2)
    if room > 0.0:
        result["needed_stiffness"] = v["stiffness"] / room / alone**2
    else:
        ctx.warn("soft_support", "The supports alone are below the limit. A stiffer floor strip does not help.")
    if whole < limit * (1.0 - 1e-9):
        ctx.warn("too_soft", f"The floor swings at {whole:.3g} Hz. The advice for this use is at least {limit:g} Hz.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Natural frequency of a concrete floor (GB/T 50010)",
        version="1.0.0",
        summary="Lowest upright natural frequency of a concrete floor strip or beam from its stiffness and mass, with yielding supports, against the limits of GB/T 50010, 3.4.6, and JGJ 3, 3.7.7.",
        keywords=(
            "floor vibration",
            "natural frequency",
            "floor frequency",
            "comfort",
            "long span floor",
            "Dunkerley",
            "楼盖自振频率",
            "竖向振动",
            "楼板舒适度",
            "大跨度楼盖",
            "自振频率限值",
            "GB 50010",
            "JGJ 3",
        ),
        inputs=(
            positive("span", "Span of the strip or beam.", "m", "L"),
            positive(
                "stiffness", "Bending stiffness of the strip or beam with the slab that works with it.", "kN*m**2", "B"
            ),
            positive(
                "mass",
                "Mass that swings, per length: own weight, finish and the part of the live load that is really there.",
                "kg/m",
                "m",
            ),
            Param(
                "ends",
                "Ends of the strip. fixed_simple: one end held, the other one free to turn.",
                kind="choice",
                choices=("simple", "fixed", "fixed_simple", "cantilever"),
                default="simple",
                default_reason="the lowest frequency of a span",
            ),
            Param(
                "use",
                "Use of the floor. office stands for hotels too, public for public buildings with a long span.",
                kind="choice",
                choices=("home", "office", "public"),
            ),
            positive(
                "support_frequency",
                "Frequency of the beams that carry the strip, with the mass on them, if they are not stiff.",
                "Hz",
                "f_b",
                False,
            ),
        ),
        outputs=(
            Output("frequency", "Lowest frequency of the floor.", "Hz", "f"),
            Output("limit", "Least frequency for this use.", "Hz", "f_lim"),
            Output("utilization", "Limit over frequency.", "percent", "η"),
            Output("own_frequency", "Frequency on stiff supports.", "Hz", "f_1"),
            Output("needed_stiffness", "Stiffness that just reaches the limit.", "kN*m**2", "B_n"),
        ),
        formulas=(
            "f_1 = λ_1/(2·π)·√(B/(m·L⁴))",
            "λ_1 = π² on two supports, 22.37 with both ends held, 15.42 with one end held, 3.516 for a cantilever",
            "1/f² = 1/f_1² + 1/f_b²",
            "f_lim = 5 Hz for homes, 4 Hz for offices and hotels, 3 Hz for public buildings with a long span",
            "η = f_lim/f, B_n = B/(f_1²·(1/f_lim² − 1/f_b²))",
        ),
        assumptions=(
            "Stiffness and mass are the same over the span.",
            "Strip and support beams swing together (Dunkerley); this gives a frequency slightly on the low side.",
        ),
        limitations=(
            SCOPE,
            "The code gives the limits and leaves the method open. The formula is beam theory.",
            "Below 3 Hz, and for halls with dancing or sport, JGJ 3 asks for the acceleration as well.",
            "Factories with sensitive machines follow GB 50190.",
        ),
        sources=(
            gb50010("3.4.6", "Least frequencies for the use of the floor."),
            jgj3("3.7.7", "At least 3 Hz for the floors of tall buildings."),
            statics,
        ),
        related=("mechanical/R-2403",),
        formula=_formula,
    )
)
