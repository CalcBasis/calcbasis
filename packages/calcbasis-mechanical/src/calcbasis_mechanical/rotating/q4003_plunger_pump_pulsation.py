"""mechanical/Q-4003 — flow pulsation of a reciprocating pump."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import KINEMATICS

CALC_ID = "mechanical/Q-4003"


def _velocity(angle: float, ratio: float) -> float:
    """Velocity of the plunger over crank radius and angular speed."""
    s, c = math.sin(angle), math.cos(angle)
    return s * (1.0 + ratio * c / math.sqrt(1.0 - (ratio * s) ** 2))


def _travel(angle: float, ratio: float) -> float:
    s = math.sin(angle)
    return 1.0 - math.cos(angle) + ratio * s * s / (1.0 + math.sqrt(1.0 - (ratio * s) ** 2))


def _largest(f, low: float, high: float) -> float:
    """Largest value of a smooth function on a piece, both ends included."""
    count = 240
    step = (high - low) / count
    best = max(range(count + 1), key=lambda i: f(low + i * step))
    a, b = low + max(best - 1, 0) * step, low + min(best + 1, count) * step
    golden = (math.sqrt(5.0) - 1.0) / 2.0
    for _ in range(60):
        c, d = b - golden * (b - a), a + golden * (b - a)
        if f(c) >= f(d):
            b = d
        else:
            a = c
    return max(f(low), f(high), f(low + best * step), f(0.5 * (a + b)))


def _formula(v, ctx):
    n, ratio = round(v["cylinders"]), v["rod_ratio"]
    pitch = 2.0 * math.pi / n
    mean = n / math.pi

    def flow(angle: float) -> float:
        return sum(max(0.0, _velocity((angle + j * pitch) % (2.0 * math.pi), ratio)) for j in range(n))

    def surplus(angle: float) -> float:
        total = 0.0
        for j in range(n):
            turn, place = divmod(angle + j * pitch, 2.0 * math.pi)
            total += 2.0 * turn + (_travel(place, ratio) if place < math.pi else 2.0)
        return total - mean * angle

    # A stroke ends at every multiple of pi/n; between two such angles the flow is smooth.
    pieces = [(i * math.pi / n, (i + 1) * math.pi / n) for i in range(2)]
    tiny = 1e-12
    top = max(_largest(flow, a + tiny, b - tiny) for a, b in pieces)
    low = -max(_largest(lambda x: -flow(x), a + tiny, b - tiny) for a, b in pieces)
    volume = max(_largest(surplus, a, b) for a, b in pieces) + max(
        _largest(lambda x: -surplus(x), a, b) for a, b in pieces
    )
    out = {
        "largest_ratio": top / mean,
        "smallest_ratio": max(low, 0.0) / mean,
        "pulsation": (top - max(low, 0.0)) / mean,
        "volume_ratio": volume / 2.0,
    }
    if v["mean_flow"] is not None:
        out["largest_flow"] = v["mean_flow"] * out["largest_ratio"]
        out["smallest_flow"] = v["mean_flow"] * out["smallest_ratio"]
        if v["speed"] is not None:
            stroke_volume = v["mean_flow"] * 1000.0 / 60.0 / v["speed"] / n
            out["fluctuating_volume"] = out["volume_ratio"] * stroke_volume
    if n in (2, 4):
        ctx.warn(
            "even_number", "With an even number of cylinders the flow pulses more than with one cylinder less or more."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flow pulsation of a reciprocating pump",
        version="1.0.0",
        summary="Largest and smallest momentary flow of a pump with one to twelve plungers from the motion of the crank, the pulsation about the mean and the volume that a damper has to take up in each beat.",
        keywords=(
            "reciprocating pump pulsation",
            "instantaneous flow plunger pump",
            "flow ripple triplex",
            "crank connecting rod flow",
            "damper fluctuating volume",
            "往复泵脉动",
            "瞬时流量",
            "流量不均匀系数",
            "三缸泵",
            "柱塞泵脉动",
        ),
        inputs=(
            Param(
                "cylinders",
                "Number of single acting cylinders with evenly spaced cranks; count a double acting one twice only when the rod is thin and the number is odd.",
                symbol="n",
                hard_min=1.0,
                whole=True,
                hard_max=12.0,
            ),
            Param(
                "rod_ratio",
                "Crank radius over length of the connecting rod.",
                symbol="λ",
                required=False,
                default=0.0,
                default_reason="very long rod, pure sine motion",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "mean_flow",
                "Mean flow of the pump.",
                unit="m**3/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed",
                "Speed of the crank.",
                unit="rpm",
                symbol="N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("largest_ratio", "Largest momentary flow over the mean.", "1", "q_max/Q"),
            Output("smallest_ratio", "Smallest momentary flow over the mean.", "1", "q_min/Q"),
            Output("pulsation", "Largest less smallest flow, over the mean.", "1", "δ"),
            Output(
                "volume_ratio",
                "Volume above the mean in one beat over the stroke volume of one cylinder.",
                "1",
                "ΔV/V_h",
            ),
            Output("largest_flow", "Largest momentary flow.", "m**3/h", "q_max"),
            Output("smallest_flow", "Smallest momentary flow.", "m**3/h", "q_min"),
            Output("fluctuating_volume", "Volume above the mean in one beat.", "L", "ΔV"),
        ),
        formulas=(
            "x(φ) = 1 − cos φ + [1 − √(1 − λ²·sin² φ)]/λ",
            "q(φ) = Σ_j max(0, dx/dφ at φ + 2·π·j/n)",
            "q_m = n/π, δ = (q_max − q_min)/q_m",
            "ΔV = max_φ ∫(q − q_m)dφ − min_φ ∫(q − q_m)dφ",
        ),
        assumptions=(
            "Each cylinder delivers exactly while its plunger moves in; valves open and close without delay.",
            "The liquid is not compressible and the volumetric efficiency spreads evenly.",
        ),
        limitations=(
            "Valve delay and compressibility at high pressure make the real pulsation larger.",
            "Standing waves in the pipe are a separate matter.",
        ),
        sources=(KINEMATICS,),
        related=(
            "mechanical/Q-4001",
            "mechanical/F-6108",
            "mechanical/F-2011",
            "mechanical/P-345",
        ),
        formula=_formula,
    )
)
