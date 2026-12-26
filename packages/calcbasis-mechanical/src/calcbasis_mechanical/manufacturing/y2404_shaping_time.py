"""mechanical/Y-2404 — shaping and planing: strokes, speed and time."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_SHAPING, one_of

CALC_ID = "mechanical/Y-2404"


def _formula(v, ctx):
    stroke, ratio = v["work_length"] + v["end_travel"], v["return_ratio"]
    if one_of(CALC_ID, v, ("cutting_speed", "stroke_rate")) == "cutting_speed":
        speed = v["cutting_speed"]
        rate = 1000.0 * speed / (stroke * (1.0 + ratio))
    else:
        rate = v["stroke_rate"]
        speed = rate * stroke * (1.0 + ratio) / 1000.0
    strokes = (v["work_width"] + v["side_travel"]) / v["feed"]
    return {
        "stroke": stroke,
        "strokes_per_minute": rate,
        "mean_cutting_speed": speed,
        "return_speed": speed / ratio,
        "strokes_per_pass": strokes,
        "time": v["passes"] * strokes / rate,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shaping and planing: strokes, speed and time",
        version="1.0.0",
        summary="Strokes per minute of a shaper, slotter or planer from the cutting speed and the ratio of return to cutting time, or the speed at a given stroke rate, with the machining time.",
        keywords=(
            "shaping",
            "planing",
            "slotting",
            "quick return",
            "strokes per minute",
            "刨削",
            "插削",
            "行程次数",
            "急回",
            "刨削工时",
        ),
        inputs=(
            Param(
                "work_length",
                "Length of the work along the stroke.",
                unit="mm",
                symbol="L_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "work_width",
                "Width of the work across the stroke.",
                unit="mm",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("end_travel", "Approach plus overrun of the stroke.", unit="mm", symbol="l_e", hard_min=0.0),
            Param(
                "side_travel",
                "Approach plus overrun across the stroke.",
                unit="mm",
                symbol="l_s",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param("feed", "Feed per double stroke.", unit="mm", symbol="f", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "return_ratio",
                "Time of the return stroke over the time of the cutting stroke.",
                symbol="q",
                required=False,
                default=1.0,
                default_reason="same speed both ways",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "cutting_speed",
                "Mean cutting speed. Give this or stroke_rate.",
                unit="m/min",
                symbol="v_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stroke_rate",
                "Double strokes per minute.",
                unit="1/min",
                symbol="n_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "passes",
                "Number of passes.",
                symbol="N",
                required=False,
                default=1.0,
                default_reason="one pass",
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("stroke", "Length of the stroke.", "mm", "L_s"),
            Output("strokes_per_minute", "Double strokes per minute.", "1/min", "n_s"),
            Output("mean_cutting_speed", "Mean cutting speed.", "m/min", "v_c"),
            Output("return_speed", "Mean speed of the return stroke.", "m/min", "v_r"),
            Output("strokes_per_pass", "Double strokes per pass.", "1", "z"),
            Output("time", "Machining time.", "min", "t"),
        ),
        formulas=(
            "L_s = L_w + l_e",
            "n_s = 1000·v_c/(L_s·(1 + q))",
            "t = N·(W + l_s)/(n_s·f)",
        ),
        assumptions=("The speeds are means over the stroke; a crank drive is faster in the middle.",),
        limitations=(
            "Time to reverse the heavy table of a planer is not included.",
            "Choose the next lower stroke rate that the machine has.",
        ),
        sources=(NPTEL_SHAPING,),
        related=(
            "mechanical/Y-2108",
            "mechanical/Y-2402",
            "mechanical/Y-5016",
        ),
        formula=_formula,
    )
)
