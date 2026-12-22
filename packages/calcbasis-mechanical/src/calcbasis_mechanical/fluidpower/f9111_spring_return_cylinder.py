"""mechanical/F-9111 — single-acting pneumatic cylinder with a spring."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._air import gauge
from ._common import BORE, MECHANICS, efficiency
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-9111"


def _formula(v, ctx):
    area = math.pi * v["bore_diameter"] ** 2 / 4.0  # mm²
    if v["spring_action"] == "spring_extends":
        rod = v["rod_diameter"]
        if rod is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the air acts on the rod side here; give rod_diameter.",
                hint="For a cylinder that the spring pulls back the rod does not matter.",
            )
        if rod >= v["bore_diameter"]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the rod must be thinner than the bore. No result is returned.",
                hint="Check that bore and rod diameter were not swapped.",
            )
        area -= math.pi * rod**2 / 4.0
    first = v["spring_preload"]
    last = first + v["spring_rate"] * v["stroke"]
    eta, load = v["cylinder_efficiency"], v["load_force"]
    push = 0.1 * v["pressure"] * area * eta
    if push <= last + load:
        ctx.warn(
            "stroke_not_finished",
            f"At {v['pressure']:g} bar the cylinder does not reach the end of its stroke against spring and load.",
        )
    patm = v["atmospheric_pressure"]
    swept = area * v["stroke"] / 1e6
    out = {
        "force_at_start": push - first,
        "force_at_end": push - last,
        "spring_force_at_end": last,
        "return_force": first,
        "pressure_needed": 10.0 * (last + load) / (area * eta),
        "air_per_cycle": swept * (v["pressure"] + patm) / patm,
        "air_force": push,
    }
    if v["cycle_rate"] is not None:
        out["air_consumption"] = out["air_per_cycle"] * v["cycle_rate"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Single-acting air cylinder with return spring: force, pressure and air",
        version="1.0.0",
        summary=(
            "Force of a single-acting pneumatic cylinder at the start and at the end of its stroke, where the "
            "spring takes a growing part of it, the pressure needed to finish the stroke, and the air for a "
            "cycle."
        ),
        keywords=(
            "single acting cylinder",
            "spring return cylinder",
            "return spring",
            "spring extend",
            "clamping cylinder spring",
            "单作用气缸",
            "弹簧复位气缸",
            "弹簧返回",
            "弹簧压出",
            "单作用缸推力",
            "复位弹簧",
        ),
        inputs=(
            Param(
                "spring_action",
                "spring_returns: air pushes the rod out, the spring pulls it in. spring_extends: the "
                "spring pushes it out, air on the rod side pulls it in.",
                kind="choice",
                choices=("spring_returns", "spring_extends"),
            ),
            BORE,
            positive(
                "rod_diameter", "Diameter of the piston rod, needed for spring_extends.", "mm", "d", required=False
            ),
            gauge("pressure", "Air pressure at the cylinder.", "p"),
            positive("stroke", "Stroke.", "mm", "s"),
            Param("spring_preload", "Force of the spring before the stroke.", unit="N", symbol="F_1", hard_min=0.0),
            Param("spring_rate", "Spring force added per millimetre of stroke.", unit="N/mm", symbol="c", hard_min=0.0),
            Param(
                "load_force",
                "Load at the end of the stroke, to get the pressure.",
                unit="N",
                symbol="F_L",
                required=False,
                default=0.0,
                default_reason="no load",
                hard_min=0.0,
            ),
            efficiency(
                "cylinder_efficiency",
                "Share of the air force left after the friction of the seals.",
                "η",
                required=False,
                default=1.0,
                default_reason="friction left out",
            ),
            positive("cycle_rate", "Cycles per minute, out and back.", "1/min", "z", required=False),
            ATMOSPHERE,
        ),
        outputs=(
            Output("force_at_start", "Force left for the load at the start of the stroke.", "N", "F_s"),
            Output("force_at_end", "Force left for the load at the end of the stroke.", "N", "F_e"),
            Output("spring_force_at_end", "Force of the spring at the end of the stroke.", "N", "F_2"),
            Output(
                "return_force", "Force of the spring at the end of the way back, friction not taken off.", "N", "F_r"
            ),
            Output(
                "pressure_needed",
                "Gauge pressure that just finishes the stroke against spring and load.",
                "bar",
                "p_min",
            ),
            Output("air_per_cycle", "Free air for one cycle.", "L", "V_n"),
            Output("air_consumption", "Free air per minute.", "L/min", "Q_n"),
            Output("air_force", "Force of the air after friction.", "N", "F_p", intermediate=True),
        ),
        formulas=(
            "A = π·D²/4, or π·(D² − d²)/4 when the spring extends",
            "F_p = p·A·η",
            "F_2 = F_1 + c·s",
            "F_s = F_p − F_1, F_e = F_p − F_2, F_r = F_1",
            "p_min = (F_2 + F_L)/(A·η)",
            "V_n = A·s·(p + p_atm)/p_atm, Q_n = V_n·z",
        ),
        assumptions=(
            ("The spring is linear, and the other chamber is open to the atmosphere."),
            ("Air is used on one way only."),
        ),
        limitations=(
            ("The tubing between valve and cylinder also fills with air: see mechanical/F-9103."),
            (
                "The spring is only meant to bring the cylinder back, not to move a load. Springs limit the "
                "stroke to about 100 mm in common cylinders."
            ),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/F-9101",
            "mechanical/F-9102",
            "mechanical/F-9103",
            "mechanical/F-3012",
        ),
        formula=_formula,
    )
)
