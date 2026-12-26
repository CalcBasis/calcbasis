"""mechanical/Y-3302 — ultrasonic machining: removal rate."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_ULTRASONIC, scope_error

CALC_ID = "mechanical/Y-3302"


def _formula(v, ctx):
    grit, bulge = v["grit_diameter"] / 1000.0, v["bulge_diameter"] / 1000.0  # mm
    if bulge > grit:
        raise scope_error(CALC_ID, "the bulges are larger than the grain.", "Give a smaller bulge_diameter.")
    grains = 6.0 * v["active_share"] * v["tool_area"] * v["concentration"] / (math.pi * grit**2)
    ratio = v["work_strength"] / v["tool_strength"]
    swing = v["amplitude"] / 1000.0
    depth = math.sqrt(8.0 * v["feed_force"] * swing / (math.pi * grains * v["work_strength"] * bulge * (1.0 + ratio)))
    if depth > bulge / 2.0:
        raise scope_error(CALC_ID, "the dents are deeper than half a bulge.", "Lower the force or give larger bulges.")
    if depth * (1.0 + ratio) > swing:
        ctx.warn("force_too_high", "The dents are deeper than the amplitude: the tool no longer lifts off the grit.")
    rate = 2.0 / 3.0 * math.pi * (bulge * depth) ** 1.5 * grains * v["frequency"] * 60000.0
    return {
        "removal_rate": rate,
        "penetration_rate": rate / v["tool_area"],
        "work_indent": 1000.0 * depth,
        "tool_indent": 1000.0 * depth * ratio,
        "grains": grains,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ultrasonic machining: removal rate",
        version="1.0.0",
        summary="Removal rate and penetration rate of ultrasonic machining of brittle work from feed force, amplitude, frequency, grit and slurry, with the dents in work and tool.",
        keywords=(
            "ultrasonic machining",
            "USM",
            "Shaw model",
            "slurry",
            "amplitude",
            "超声加工",
            "去除率",
            "磨料悬浮液",
            "振幅",
        ),
        inputs=(
            Param(
                "feed_force", "Static force on the tool.", unit="N", symbol="F", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "amplitude", "Amplitude of the tool.", unit="um", symbol="a_0", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("frequency", "Frequency.", unit="kHz", symbol="f_u", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "tool_area", "Face area of the tool.", unit="mm**2", symbol="A", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "grit_diameter",
                "Mean diameter of the grit.",
                unit="um",
                symbol="d_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bulge_diameter",
                "Diameter of the small bulges on a grain that touch the work.",
                unit="um",
                symbol="d_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "concentration",
                "Share of the slurry volume that is grit.",
                symbol="c_v",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "work_strength",
                "Flow strength of the work.",
                unit="MPa",
                symbol="σ_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tool_strength",
                "Flow strength of the tool.",
                unit="MPa",
                symbol="σ_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "active_share",
                "Share of the grains in the gap that cut in each stroke.",
                symbol="k_a",
                required=False,
                default=1.0,
                default_reason="upper limit, every grain cuts",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("removal_rate", "Volume removed per minute.", "mm**3/min", "Q"),
            Output("penetration_rate", "Speed at which the tool sinks in.", "mm/min", "v_p"),
            Output("work_indent", "Depth of a dent in the work.", "um", "δ_w"),
            Output("tool_indent", "Depth of a dent in the tool.", "um", "δ_t"),
            Output("grains", "Grains that cut under the tool.", "1", "N"),
        ),
        formulas=(
            "N = 6·k_a·A·c_v/(π·d_g²)",
            "δ_w = √(8·F·a_0/(π·N·σ_w·d_b·(1 + σ_w/σ_t)))",
            "Q = (2/3)·π·(d_b·δ_w)^1.5·N·f_u",
        ),
        assumptions=(
            "One layer of equal grains between tool and work, each pressed in once per stroke during the last part of the quarter wave.",
            "The work breaks out a half sphere as wide as the dent; the tool only dents.",
        ),
        limitations=(
            "Gives trends well and absolute values poorly: calibrate the active share or the bulge size with a test.",
            "Above a certain force the slurry is no longer renewed and the rate falls.",
        ),
        sources=(NPTEL_ULTRASONIC,),
        related=(
            "mechanical/Y-3301",
            "mechanical/Y-3201",
        ),
        formula=_formula,
    )
)
