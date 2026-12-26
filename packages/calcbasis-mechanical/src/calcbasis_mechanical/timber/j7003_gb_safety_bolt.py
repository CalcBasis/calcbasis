"""mechanical/J-7003 — safety bolt of a step joint (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, STEP_ANGLE, STEP_FORCE, gb50005

CALC_ID = "mechanical/J-7003"


def _formula(v, ctx):
    count = int(v["bolts"])
    pull = v["force"] * math.tan(math.radians(60.0 - v["angle"]))
    strength = 1.25 * v["bolt_strength"]
    capacity = strength * count * v["thread_area"] / 1000.0
    if pull > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The bolts are too small.")
    return {
        "utilization": pull / capacity,
        "bolt_force": pull,
        "required_area": 1000.0 * pull / (strength * count),
        "capacity": capacity,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Safety bolt of a step joint (GB 50005)",
        version="1.0.0",
        summary="Pull in the bolts that hold a step joint together if the end of the chord shears off, and the thread area that they need.",
        keywords=(
            "safety bolt",
            "step joint",
            "保险螺栓",
            "齿连接",
            "GB 50005",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            STEP_FORCE,
            STEP_ANGLE,
            Param(
                "thread_area",
                "Stress area of one bolt in the thread, for example 157 mm² for M16 and 245 mm² for M20.",
                unit="mm**2",
                symbol="A_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bolts",
                "Number of bolts of the same size. Two are usual for a double step.",
                kind="choice",
                choices=("1", "2"),
                required=False,
                default="1",
                default_reason="a single step",
            ),
            Param(
                "bolt_strength",
                "Design tensile strength of the bolt from GB 50017.",
                unit="MPa",
                symbol="f_tb",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. The joint is safe up to 1.", "1", "U"),
            Output("bolt_force", "Pull in all bolts together.", "kN", "N_b"),
            Output("required_area", "Thread area that each bolt needs.", "mm**2", "A_n"),
            Output("capacity", "Design pull that the bolts carry.", "kN", "N_t"),
        ),
        formulas=(
            "N_b = N·tan(60° - α)",
            "N_b ≤ 1.25·f_tb·n·A_e",
        ),
        assumptions=(
            "The bolt stands at right angles to the strut.",
            "Two bolts share the pull evenly; the standard asks for no reduction here.",
        ),
        limitations=(
            GB_SCOPE,
            "The bolt is a reserve for sudden failure and never counts together with the notch.",
            "Use ductile steel such as Q235.",
        ),
        sources=(gb50005("6.1.4, 6.1.5", "Equation 6.1.5 and the factor 1.25 on the strength."),),
        related=(
            "mechanical/J-7001",
            "mechanical/J-7002",
            "mechanical/J-7013",
        ),
        formula=_formula,
    )
)
