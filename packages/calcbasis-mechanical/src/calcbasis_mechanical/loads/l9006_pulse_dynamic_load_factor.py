"""mechanical/L-9006 — dynamic load factor of an elastic system under a pulse."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._dynamics import derivation

CALC_ID = "mechanical/L-9006"

PULSES = ("step", "ramp_step", "rectangular", "triangular", "half_sine")


def load_factor(pulse: str, ratio: float) -> float:
    """Largest displacement over static displacement, undamped; ratio = duration or rise time over period."""
    w = 2.0 * math.pi * ratio  # ω t_d
    if pulse == "step" or w == 0.0:
        return 2.0 if pulse in ("step", "ramp_step") else 0.0
    if pulse == "ramp_step":
        return 1.0 + abs(math.sin(w / 2.0)) / (w / 2.0)
    if pulse == "rectangular":
        return 2.0 if ratio >= 0.5 else 2.0 * math.sin(w / 2.0)
    if pulse == "triangular":  # starts at full value, falls to zero at t_d
        u = math.sin(w) / w - math.cos(w)
        speed = math.sin(w) + (math.cos(w) - 1.0) / w
        best = math.hypot(u, speed)
        peak = 2.0 * math.atan(w)  # ω t of the first zero of the velocity
        if peak <= w:
            best = max(best, 1.0 - math.cos(peak) + math.sin(peak) / w - peak / w)
        return best
    b = 0.5 / ratio  # half sine: T/(2 t_d)
    if abs(b - 1.0) < 1e-6:
        return math.pi / 2.0
    best = abs(2.0 * b * math.cos(math.pi / (2.0 * b)) / (1.0 - b * b))  # free vibration after the pulse
    for sign in (1.0, -1.0):
        count = 1
        while (angle := abs(2.0 * math.pi * count * b / (1.0 + sign * b))) <= math.pi:
            best = max(best, (math.sin(angle) - b * math.sin(angle / b)) / (1.0 - b * b))
            count += 1
    return best


def _formula(v, ctx):
    pulse = v["pulse"]
    out = {}
    if pulse == "step":
        factor = 2.0
    else:
        if v["duration"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: pulse {pulse} needs duration.", hint="Rise time for ramp_step."
            )
        ratio = v["duration"] / v["period"]
        if ratio > 1000.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the duration is {ratio:.3g} periods; the load is static.",
                hint="Use a static analysis, or pulse step for a sudden start.",
            )
        factor = load_factor(pulse, ratio)
        out["duration_ratio"] = ratio
    if v["peak_force"] is not None:
        out["equivalent_static_force"] = factor * v["peak_force"]
    if v["static_displacement"] is not None:
        out["peak_displacement"] = factor * v["static_displacement"]
    return {"dynamic_load_factor": factor, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Dynamic load factor for a suddenly applied load or pulse",
        version="1.0.0",
        summary="Largest elastic response of a single-degree-of-freedom structure to a suddenly applied load, a load with a rise time, or a rectangular, triangular or half-sine pulse, as a factor on the static response.",
        keywords=(
            "dynamic load factor",
            "DLF",
            "impulsive load",
            "shock spectrum",
            "suddenly applied load",
            "blast pulse",
            "rise time",
            "突加荷载动力系数",
            "冲击荷载动力系数",
            "三角形脉冲",
            "矩形脉冲",
            "半正弦脉冲",
        ),
        inputs=(
            Param(
                "pulse",
                "step: sudden and constant; ramp_step: rises linearly, then constant; rectangular; triangular: sudden peak, falls linearly to zero; half_sine.",
                kind="choice",
                choices=PULSES,
            ),
            Param(
                "period",
                "Natural period of the structure.",
                unit="s",
                symbol="T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "duration",
                "Duration of the pulse; rise time for ramp_step. Not used for step.",
                unit="s",
                symbol="t_d",
                required=False,
                hard_min=0.0,
            ),
            Param("peak_force", "Peak value of the load.", unit="kN", symbol="F_0", required=False, hard_min=0.0),
            Param(
                "static_displacement",
                "Displacement if the peak load acted statically.",
                unit="mm",
                symbol="u_st",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("dynamic_load_factor", "Dynamic load factor.", "1", "DLF"),
            Output("duration_ratio", "Duration over period.", "1", "t_d/T"),
            Output("equivalent_static_force", "Equivalent static force.", "kN", "F_eq"),
            Output("peak_displacement", "Largest displacement.", "mm", "u_max"),
        ),
        formulas=(
            "step: DLF = 2",
            "ramp: DLF = 1 + |sin(π t_d/T)|/(π t_d/T)",
            "rectangular: DLF = 2 sin(π t_d/T), 2 for t_d ≥ T/2",
            "triangular: DLF = max[1 − cos ωt + sin ωt/(ω t_d) − t/t_d], or the free vibration after t_d",
            "half sine: DLF = max[(sin(πt/t_d) − β sin ωt)/(1 − β²)], β = T/(2 t_d), or 2β cos(π/(2β))/(1 − β²) after t_d",
        ),
        assumptions=("Linear elastic, undamped, one degree of freedom, at rest before the load.",),
        limitations=(
            "Yielding structures need an elastic-plastic analysis with a ductility limit.",
            "Damping lowers the factor slightly for loads that last many periods.",
        ),
        sources=(
            derivation(
                "Response to a pulse",
                "Duhamel integral of each pulse without damping; the peak is searched during the pulse and in the free vibration after it.",
            ),
        ),
        related=(
            "mechanical/L-9005",
            "mechanical/L-9109",
            "mechanical/L-9001",
        ),
        formula=_formula,
    )
)
