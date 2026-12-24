"""mechanical/C-8104 — Total vibration of a machine foundation from several forces (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040
from ._machine import SCOPE, angular

CALC_ID = "mechanical/C-8104"


def _formula(v, ctx):
    omega = angular(v["speed"])
    first = sum(r["displacement"] for r in v["first_order"] or ())
    second = sum(r["displacement"] for r in v["second_order"] or ())
    if first + second <= 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: there is no displacement to add.",
            hint="Give first_order, second_order or both.",
        )
    size = math.hypot(first, second)
    velocity = math.hypot(omega * first, 2.0 * omega * second) / 1e3
    return {
        "displacement": size,
        "velocity": velocity,
        "first_sum": first,
        "second_sum": second,
        "largest_displacement": first + second,
        "largest_velocity": omega * (first + 2.0 * second) / 1e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Total vibration of a machine foundation from several forces (GB 50040)",
        version="1.0.0",
        summary="Total displacement and velocity at a point of a machine foundation from the parts of the first and of the second order, to GB 50040-2020, 5.2.5.",
        keywords=(
            "一阶和二阶振动叠加",
            "压缩机一阶二阶振动",
            "machine foundation",
            "total vibration",
            "first and second order",
            "superposition",
            "vibration velocity",
            "动力机器基础",
            "振动叠加",
            "一谐扰力",
            "二谐扰力",
            "总振动位移",
            "振动速度",
            "往复式机器",
            "GB 50040",
        ),
        inputs=(
            Param("speed", "Speed of the machine.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "first_order",
                "Displacements at the point in one direction from the forces and moments of the first order.",
                kind="table",
                min_rows=1,
                max_rows=50,
                required=False,
                fields=(Param("displacement", "Amplitude of one part.", unit="um", symbol="u_j", hard_min=0.0),),
            ),
            Param(
                "second_order",
                "Displacements at the same point and in the same direction from the second order.",
                kind="table",
                min_rows=1,
                max_rows=50,
                required=False,
                fields=(Param("displacement", "Amplitude of one part.", unit="um", symbol="u_k", hard_min=0.0),),
            ),
        ),
        outputs=(
            Output("displacement", "Total displacement.", "um", "u"),
            Output("velocity", "Total velocity.", "mm/s", "v"),
            Output("first_sum", "Sum of the first order.", "um", "u_1"),
            Output("second_sum", "Sum of the second order.", "um", "u_2"),
            Output("largest_displacement", "Upper bound when both orders peak together.", "um", "u_m"),
            Output("largest_velocity", "Upper bound of the velocity.", "mm/s", "v_m"),
        ),
        formulas=(
            "u_1 = Σ u_j, u_2 = Σ u_k",
            "u = √(u_1² + u_2²)",
            "ω = 2·π·n/60",
            "v = √((ω·u_1)² + (2·ω·u_2)²)",
            "u_m = u_1 + u_2, v_m = ω·(u_1 + 2·u_2)",
        ),
        assumptions=(
            "Parts of the same order add up in full.",
            "The two orders combine as the root of the sum of squares.",
        ),
        limitations=(
            SCOPE,
            "Do this for each direction and each point on its own.",
            "The standard rounds 2·π/60 to 0.105, which gives a velocity 0.3 % higher.",
        ),
        sources=(gb50040("5.2.5", "Total displacement and velocity from both orders."),),
        related=(
            "mechanical/C-8101",
            "mechanical/C-8102",
            "mechanical/C-8103",
            "mechanical/C-8008",
        ),
        formula=_formula,
    )
)
