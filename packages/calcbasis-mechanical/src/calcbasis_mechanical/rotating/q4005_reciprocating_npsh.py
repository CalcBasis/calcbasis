"""mechanical/Q-4005 — suction head of a reciprocating pump with acceleration head."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FLUID_COLUMN, KINEMATICS, G, circle

CALC_ID = "mechanical/Q-4005"


def _formula(v, ctx):
    n, lam = round(v["cylinders"]), v["rod_ratio"]
    area = circle(v["pipe_diameter"])
    velocity = v["flow"] / 3600.0 / area
    omega = 2.0 * math.pi * v["speed"] / 60.0
    column = v["pipe_length"] * velocity * omega / G
    steps = 720 * n
    accelerations, losses = [], []
    for j in range(steps // n):
        flow = rate = 0.0
        for i in range(n):
            k = (j + 720 * i) % steps
            if k < steps // 2:  # this plunger draws
                s, c = math.sin(2.0 * math.pi * k / steps), math.cos(2.0 * math.pi * k / steps)
                root = math.sqrt(1.0 - (lam * s) ** 2)
                flow += s + lam * s * c / root
                rate += c + lam * (c * c - s * s + lam * lam * s**4) / root**3
        accelerations.append(column * math.pi / n * rate)
        losses.append(accelerations[-1] + v["friction_loss"] * (math.pi / n * flow) ** 2)
    static = 1000.0 * (v["surface_pressure"] - v["vapour_pressure"]) / (v["density"] * G) + v["suction_height"]
    available = static - max(losses)
    out = {
        "available_suction_head": available,
        "mean_suction_head": static - v["friction_loss"],
        "acceleration_head": max(accelerations),
        "worst_loss": max(losses),
        "mean_velocity": velocity,
    }
    need = v["required_suction_head"]
    if available <= 0.0:
        ctx.warn(
            "column_breaks", "The liquid column breaks at this crank angle: shorten or widen the line or fit a damper."
        )
    elif need is not None and available < need:
        ctx.warn("not_enough", "Less suction head than the pump needs: shorten or widen the line or fit a damper.")
    if need is not None:
        out["margin"] = available - need
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Suction head of a reciprocating pump with acceleration head",
        version="1.0.0",
        summary="Least net positive suction head at a piston or plunger pump without a damper, with the head that the pulsing liquid column in the suction line takes at the worst crank angle.",
        keywords=(
            "acceleration head",
            "NPSH reciprocating pump",
            "plunger pump suction line",
            "suction pulsation",
            "加速度头",
            "往复泵汽蚀余量",
            "惯性水头",
            "柱塞泵吸入管",
        ),
        inputs=(
            Param(
                "cylinders",
                "Number of plungers, evenly spaced on the crankshaft, single acting.",
                symbol="n",
                hard_min=1.0,
                whole=True,
                hard_max=12.0,
            ),
            Param("flow", "Mean flow.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param("speed", "Speed of the crankshaft.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "rod_ratio",
                "Crank radius over the length of the connecting rod.",
                symbol="λ",
                required=False,
                default=0.0,
                default_reason="long rod, sine motion",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "pipe_length",
                "Length of the suction line between the vessel or damper and the pump.",
                unit="m",
                symbol="L",
                hard_min=0.0,
            ),
            Param(
                "pipe_diameter",
                "Inner diameter of the suction line.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "surface_pressure",
                "Absolute pressure on the liquid in the suction vessel.",
                unit="kPa",
                symbol="p_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_height",
                "Height of the liquid level above the pump; negative for suction lift.",
                unit="m",
                symbol="H_z",
            ),
            Param(
                "friction_loss",
                "Friction loss of the suction line at the mean flow.",
                unit="m",
                symbol="h_f",
                hard_min=0.0,
            ),
            Param("vapour_pressure", "Vapour pressure of the liquid.", unit="kPa", symbol="p_v", hard_min=0.0),
            Param(
                "density", "Density of the liquid.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "required_suction_head",
                "Suction head that the pump needs.",
                unit="m",
                symbol="NPSH_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("available_suction_head", "Suction head at the worst crank angle.", "m", "NPSH_a"),
            Output(
                "mean_suction_head", "Suction head with the mean flow alone, as for a centrifugal pump.", "m", "NPSH_m"
            ),
            Output("acceleration_head", "Largest head to speed up the liquid column.", "m", "h_a"),
            Output("worst_loss", "Largest sum of acceleration and friction at one crank angle.", "m", "h_w"),
            Output("mean_velocity", "Mean velocity in the suction line.", "m/s", "v"),
            Output("margin", "Suction head above what the pump needs.", "m", "ΔH"),
        ),
        formulas=(
            "q(φ) = (π·Q/n)·Σ_j max(0, x'(φ_j)), x' = sin φ + λ·sin φ·cos φ/√(1 − λ²·sin² φ)",
            "h(φ) = L/(g·A)·dq/dt + h_f·(q/Q)², h_w = max h(φ)",
            "NPSH_m = (p_s − p_v)/(ρ·g) + H_z − h_f",
            "NPSH_a = (p_s − p_v)/(ρ·g) + H_z − h_w",
        ),
        assumptions=(
            "The liquid column is rigid and the pipe stiff, which is on the safe side for a short line.",
            "No air vessel or damper lies between the length given and the pump.",
            "The valves open and close at the dead centres.",
        ),
        limitations=(
            "In long lines pressure waves decide; the rigid column then gives too much.",
            "Rules of thumb with constants for the kind of pump and liquid give other values; here all follows from the crank motion.",
        ),
        sources=(
            FLUID_COLUMN,
            KINEMATICS,
        ),
        related=(
            "mechanical/Q-4003",
            "mechanical/Q-4001",
            "mechanical/P-337",
            "mechanical/P-345",
        ),
        formula=_formula,
    )
)
