"""mechanical/R-9110 — Water in a rectangular pool during an earthquake (Housner)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..foundations._gb import positive
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-9110"
GRAVITY = 9.80665
HOUSNER = Source(
    title="Housner, G. W., Dynamic pressures on accelerated fluid containers",
    publisher="Bulletin of the Seismological Society of America, vol. 47, no. 1, pp. 15-35",
    license_status="method_cited",
    year=1957,
    section="Rectangular container, equations 12 to 30",
    url="https://authors.library.caltech.edu/records/a7hff-9b288",
    note="Masses, heights, period and pressures. Read in the copy of the Caltech library.",
)


def _formula(v, ctx):
    half, h, w = v["length"] / 2.0, v["depth"], v["width"]
    if h > 1.5 * half * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the water is deeper than 1.5 times half the length.",
            hint="These equations end at this depth. A deep pool needs the change that Housner gives for slender tanks.",
        )
    weight = v["liquid_weight"]
    whole = weight * 2.0 * half * h * w
    a, b = math.sqrt(3.0) * half / h, math.sqrt(2.5) * h / half
    fixed = math.tanh(a) / a
    sway = math.tanh(b) / b * 2.5 / 3.0
    slow = math.sqrt(2.5) * GRAVITY / half * math.tanh(b)
    first, second = v["wall_acceleration"], v["wave_acceleration"]
    low_fixed = 0.375 * h
    low_sway = h * (1.0 - (math.cosh(b) - 1.0) / (b * math.sinh(b)))
    high_fixed = 0.375 * h * (1.0 + 4.0 / 3.0 * (1.0 / fixed - 1.0))
    high_sway = h * (1.0 - (math.cosh(b) - 2.0) / (b * math.sinh(b)))
    push, wave = fixed * whole * first, sway * whole * second
    room = 1.0 - math.sqrt(2.5) * second * math.tanh(b)
    top = 5.0 / 6.0 * half * second / room if room > 0.0 else math.inf
    if top > h * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wave would be higher than the water is deep.",
            hint="The theory of small waves ends there. Use a lower wave_acceleration, or put baffles in the pool.",
        )
    wall = (push / 2.0 / w, wave / 2.0 / w)
    result = {
        "water_weight": whole,
        "fixed_share": 100.0 * fixed,
        "wave_share": 100.0 * sway,
        "wave_period": 2.0 * math.pi / math.sqrt(slow),
        "fixed_wall_force": wall[0],
        "wave_wall_force": wall[1],
        "wall_force": math.hypot(*wall),
        "wall_moment": math.hypot(wall[0] * low_fixed, wall[1] * low_sway),
        "still_water_force": weight * h**2 / 2.0,
        "base_pressure": first * weight * h * math.sqrt(3.0) / 2.0 * math.tanh(a),
        "total_force": math.hypot(push, wave),
        "base_moment": math.hypot(push * high_fixed, wave * high_sway),
        "wave_height": top,
    }
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Water in a rectangular pool during an earthquake (Housner)",
        version="1.0.0",
        summary="Pressure of the water on the end walls of a rectangular pool in an earthquake, its share that moves with the pool and its share that sloshes, the period and height of the waves, and the moment on the base.",
        keywords=(
            "sloshing",
            "rectangular tank",
            "pool",
            "earthquake",
            "impulsive",
            "convective",
            "hydrodynamic pressure",
            "Housner",
            "freeboard",
            "矩形水池",
            "地震动水压力",
            "晃动",
            "脉冲压力",
            "对流压力",
            "超高",
        ),
        inputs=(
            positive("length", "Length of the pool inside, along the earthquake.", "m", "L"),
            positive("width", "Width of the pool inside, across the earthquake.", "m", "B"),
            positive("depth", "Depth of the water.", "m", "h"),
            Param(
                "liquid_weight",
                "Unit weight of the liquid.",
                unit="kN/m**3",
                symbol="γ",
                default=9.81,
                default_reason="water",
                hard_min=0.0,
            ),
            Param(
                "wall_acceleration",
                "Acceleration of the walls over gravity. For a stiff pool in the ground this is the acceleration of the ground.",
                unit="1",
                symbol="k_0",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "wave_acceleration",
                "Acceleration of the spectrum at the period of the waves over gravity, for 0.5 % damping.",
                unit="1",
                symbol="k_1",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("water_weight", "Weight of the water.", "kN", "W"),
            Output("fixed_share", "Part of the water that moves with the pool.", "percent", "W_0/W"),
            Output("wave_share", "Part of the water that sloshes.", "percent", "W_1/W"),
            Output("wave_period", "Period of the waves.", "s", "T_1"),
            Output(
                "fixed_wall_force", "Extra force on one end wall from the first part, for each metre.", "kN/m", "P_0"
            ),
            Output("wave_wall_force", "The same from the waves.", "kN/m", "P_1"),
            Output("wall_force", "Both together.", "kN/m", "P"),
            Output("wall_moment", "Extra moment at the foot of the end wall.", "kN*m/m", "M_w"),
            Output("still_water_force", "Force of the water at rest, for comparison.", "kN/m", "P_s"),
            Output("base_pressure", "Extra pressure at the foot of the end wall from the first part.", "kPa", "p_0"),
            Output("total_force", "Force of the water on the whole pool.", "kN", "F"),
            Output(
                "base_moment", "Moment on the ground under the pool, with the pressure on the floor.", "kN*m", "M_g"
            ),
            Output("wave_height", "Height of the wave at the wall.", "m", "d"),
        ),
        formulas=(
            "l = L/2, a = √3·l/h, b = √2.5·h/l",
            "W_0/W = tanh(a)/a, W_1/W = (5/6)·tanh(b)/b",
            "ω² = √2.5·g/l·tanh(b), T_1 = 2·π/ω",
            "h_0 = 0.375·h, h_1 = h·(1 − (cosh b − 1)/(b·sinh b))",
            "P_0 = k_0·W_0/(2·B), P_1 = k_1·W_1/(2·B), P = √(P_0² + P_1²), M_w = √((P_0·h_0)² + (P_1·h_1)²)",
            "p_0 = k_0·γ·h·(√3/2)·tanh(a)",
            "h'_0 = 0.375·h·(1 + (4/3)·(W/W_0 − 1)), h'_1 = h·(1 − (cosh b − 2)/(b·sinh b))",
            "F = √((k_0·W_0)² + (k_1·W_1)²), M_g = √((k_0·W_0·h'_0)² + (k_1·W_1·h'_1)²)",
            "d = (5/6)·l·k_1/(1 − √2.5·k_1·tanh(b))",
        ),
        assumptions=(
            "The walls are stiff and the ground moves along the length of the pool.",
            "The two parts do not peak at the same time, so they are joined by the root of the sum of the squares.",
            "The wall on the other side gets less pressure by the same amount.",
        ),
        limitations=(
            "The water may not be deeper than 1.5 times half the length.",
            "This is the method of Housner from 1957, not a code. Codes add factors for ductility and importance, and may join the two parts in another way.",
            "Equation 27 of the paper has a printing error. The page takes the height of the wave force on the wall from the pressure of equation 23.",
            "The mass of the walls, the soil outside and water at rest come on top.",
            "If the wave is higher than the freeboard, water spills or presses on the roof.",
        ),
        sources=(
            HOUSNER,
            statics,
        ),
        related=(
            "mechanical/R-9102",
            "mechanical/T-6104",
            "mechanical/R-9101",
        ),
        formula=_formula,
    )
)
