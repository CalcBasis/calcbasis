"""mechanical/C-8304 — Shock factor of a foundation for a single pulse, with damping (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, positive, statics
from ._machine import damping

CALC_ID = "mechanical/C-8304"
SCOPE = "One mass on a spring with a damper. The table of GB 50040-2020 covers pulses up to one natural period and damping ratios up to 0.5."
STEPS = 2000


def pulse(shape: str, x: float) -> float:
    """Force over its peak at the time x·t0."""
    if shape == "sawtooth":
        return x
    if shape == "triangle":
        return 2.0 * min(x, 1.0 - x)
    if shape == "half_sine":
        return math.sin(math.pi * x)
    if shape == "versine":
        return math.sin(math.pi * x) ** 2
    return 1.0


def shock(shape: str, ratio: float, damping: float) -> tuple[float, float, float]:
    """Largest displacement over that at rest, its time over the natural period, and the largest one after the pulse.

    The pulse is cut into straight pieces; each piece is solved exactly."""
    omega, h = 2.0 * math.pi, ratio / STEPS
    fast = omega * math.sqrt(1.0 - damping**2)
    fade, s, c = math.exp(-damping * omega * h), math.sin(fast * h), math.cos(fast * h)
    x = speed = best = when = 0.0
    low = pulse(shape, 0.0)
    for i in range(STEPS):
        high = pulse(shape, (i + 1) / STEPS)
        rise = (high - low) / h
        # steady part: a + rise·t, free part: fade·(p·cos + r·sin)
        a = low - 2.0 * damping * rise / omega
        p = x - a
        r = (speed - rise + damping * omega * p) / fast
        x = a + rise * h + fade * (p * c + r * s)
        speed = rise + fade * ((fast * r - damping * omega * p) * c - (fast * p + damping * omega * r) * s)
        low = high
        if abs(x) > abs(best):
            best, when = x, (i + 1) * h
    p, r = x, (speed + damping * omega * x) / fast
    t = math.atan2(fast * r - damping * omega * p, fast * p + damping * omega * r) % math.pi / fast
    after = abs(math.exp(-damping * omega * t) * (p * math.cos(fast * t) + r * math.sin(fast * t)))
    after = max(after, abs(x))
    if after > abs(best):
        best, when = after, ratio + t
    return abs(best), when, after


def _formula(v, ctx):
    period, zeta = v["natural_period"], v["damping_ratio"]
    if zeta >= 1.0 - 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: such a damped foundation does not vibrate.",
            hint="damping_ratio must be below 1.",
        )
    ratio = v["pulse_time"] / period
    if ratio > 20.0 or ratio < 1e-4:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pulse is {ratio:.3g} natural periods long.",
            hint="The calculation covers 0.0001 to 20 periods. A longer pulse acts like a sudden steady force.",
        )
    factor, when, after = shock(v["pulse_shape"], ratio, zeta)
    result = {"shock_factor": factor, "time_ratio": ratio, "peak_time": when * period, "free_factor": after}
    if ratio > 1.0 * (1.0 + 1e-9) or zeta > 0.5 * (1.0 + 1e-9):
        ctx.warn(
            "outside_table",
            "The tables of the standard end at one natural period and a damping ratio of 0.5. The value comes from the same equation.",
        )
    force, k = v["peak_force"], v["stiffness"]
    if force is not None:
        result["equivalent_force"] = factor * force
        if k is not None:
            result["displacement"] = 1000.0 * factor * force / k
    elif k is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the displacement needs peak_force.",
            hint="stiffness alone gives no displacement.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shock factor of a foundation for a single pulse, with damping (GB 50040)",
        version="1.0.0",
        summary="Largest displacement of a foundation on springs with damping under one force pulse, over the displacement from the same force at rest, for five pulse shapes, as in GB 50040-2020, Annex D.",
        keywords=(
            "sudden push on a foundation",
            "突然一推基础会动多少",
            "冲击力基础位移",
            "shock factor",
            "dynamic load factor",
            "pulse",
            "impact",
            "response spectrum",
            "half sine",
            "rectangular pulse",
            "triangular pulse",
            "press foundation",
            "动力系数",
            "冲击",
            "脉冲",
            "有阻尼动力系数",
            "后峰齿形",
            "正弦半波",
            "矩形脉冲",
            "锻锤",
            "压力机",
            "GB 50040",
        ),
        inputs=(
            Param(
                "pulse_shape",
                "Shape of the force over time. sawtooth: grows evenly and stops at its peak. triangle: grows and falls evenly. rectangle: sudden and steady. half_sine, versine: round shapes.",
                kind="choice",
                choices=("sawtooth", "triangle", "rectangle", "half_sine", "versine"),
            ),
            positive("pulse_time", "Time that the pulse lasts.", "ms", "t_0"),
            positive(
                "natural_period", "Natural period of the foundation in this direction, without damping.", "ms", "T_n"
            ),
            damping("damping_ratio", "Damping ratio in this direction (C-8003).", "ζ"),
            positive("peak_force", "Peak of the force.", "kN", "P", False),
            positive("stiffness", "Stiffness of the soil in this direction.", "kN/m", "K", False),
        ),
        outputs=(
            Output("shock_factor", "Largest displacement over that from the same force at rest.", "1", "η_max"),
            Output("time_ratio", "Length of the pulse over the natural period.", "1", "r_t"),
            Output("peak_time", "Time of the largest displacement after the start.", "ms", "t_m"),
            Output("free_factor", "Largest displacement after the pulse, over that at rest.", "1", "η_f"),
            Output("equivalent_force", "Force at rest that gives the same displacement.", "kN", "P_e"),
            Output("displacement", "Largest displacement.", "mm", "u_max"),
        ),
        formulas=(
            "r_t = t_0/T_n",
            "ẍ + 2·ζ·ω·ẋ + ω²·x = ω²·f(t), ω = 2·π/T_n",
            "η_max = max |x|, η_f = max |x| for t ≥ t_0",
            "P_e = η_max·P, u_max = P_e/K",
        ),
        assumptions=(
            "The foundation is at rest before the blow.",
            "The five shapes are those of Annex D; the shape and the time come from the maker or from GB/T 51228.",
        ),
        limitations=(
            SCOPE,
            "The factor comes from the equation of motion, not from the printed tables. Both agree within 0.1 %, except in the last row of the sawtooth table (pulse as long as the natural period): that row leaves out the movement after the pulse and is up to 1.5 % lower.",
            "For sliding with rocking use each natural mode with its own period and damping.",
            "A second blow before the first motion has faded can add to it.",
        ),
        sources=(
            gb50040("Annex D", "Shapes of the pulses and tables to compare with."),
            statics,
        ),
        related=(
            "mechanical/C-8301",
            "mechanical/C-8302",
            "mechanical/C-8101",
        ),
        formula=_formula,
    )
)
