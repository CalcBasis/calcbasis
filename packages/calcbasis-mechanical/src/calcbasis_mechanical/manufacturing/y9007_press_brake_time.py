"""mechanical/Y-9007 — time per part on a press brake."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MIT_HANDLING, PRESS_CYCLE

CALC_ID = "mechanical/Y-9007"


def _formula(v, ctx):
    handling = 3.8 + 0.011 * (v["part_length"] + v["part_width"])
    cycle = handling + v["bends"] * v["stroke_time"] + (v["bends"] - 1.0) * v["turn_time"]
    each = cycle + 60.0 * v["setup_time"] / v["lot_size"]
    out = {
        "handling_time": handling,
        "cycle_time": cycle,
        "part_time": each,
        "lot_time": each * v["lot_size"] / 3600.0,
        "parts_per_hour": 3600.0 / cycle,
    }
    if v["hourly_rate"] is not None:
        out["part_cost"] = each * v["hourly_rate"] / 3600.0
    if v["part_length"] + v["part_width"] > 2000.0:
        ctx.warn("large_part", "A part of this size needs a second person or a lifting aid; the handling takes longer.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Time per part on a press brake",
        version="1.0.0",
        summary="Time to load, bend and remove a sheet part by hand on a press brake, with set-up shared over the lot.",
        keywords=(
            "press brake time",
            "bending time",
            "how long to bend a part",
            "bend a bracket",
            "handling time",
            "sheet metal cost",
            "折弯工时",
            "折弯时间",
            "折弯多少秒",
            "折弯零件",
            "上下料时间",
            "钣金工时",
            "单件工时",
        ),
        inputs=(
            Param("part_length", "Length of the part.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param("part_width", "Width of the part.", unit="mm", symbol="W", hard_min=0.0, hard_min_exclusive=True),
            Param("bends", "Number of bends.", symbol="n", hard_min=1.0, whole=True),
            Param(
                "stroke_time",
                "Time of one stroke of the press with positioning.",
                unit="s",
                symbol="t_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "turn_time",
                "Time to turn the part between two bends.",
                unit="s",
                symbol="t_w",
                required=False,
                default=0.0,
                default_reason="included in the stroke",
                hard_min=0.0,
            ),
            Param(
                "setup_time",
                "Time to set the tools for the lot.",
                unit="min",
                symbol="t_r",
                required=False,
                default=0.0,
                default_reason="tools stand ready",
                hard_min=0.0,
            ),
            Param(
                "lot_size",
                "Parts in the lot.",
                symbol="N",
                required=False,
                default=1.0,
                default_reason="single part",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "hourly_rate",
                "Cost of machine and worker per hour, in any currency.",
                unit="1/hour",
                symbol="k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("handling_time", "Time to load and remove the part.", "s", "t_h"),
            Output("cycle_time", "Time per part without set-up.", "s", "t_c"),
            Output("part_time", "Time per part with its share of the set-up.", "s", "t_p"),
            Output("lot_time", "Time for the lot.", "hour", "t_N"),
            Output("parts_per_hour", "Parts per hour without set-up.", "1/hour", "q"),
            Output("part_cost", "Cost per part in that currency.", "1", "K"),
        ),
        formulas=(
            "t_h = 3.8 + 0.11·(L + W), L and W in cm",
            "t_c = t_h + n·t_s + (n − 1)·t_w",
            "t_p = t_c + t_r/N",
        ),
        assumptions=(
            "One worker loads and removes each part by hand.",
            "The part is handled once and stays at the machine for all of its bends.",
        ),
        limitations=(
            "The handling time is a fit for small parts of sheet metal.",
            "Breaks and faults are not in here; see mechanical/Y-9001 for a full time per piece.",
        ),
        sources=(
            MIT_HANDLING,
            PRESS_CYCLE,
        ),
        related=(
            "mechanical/Y-9001",
            "mechanical/Y-9008",
            "mechanical/Y-5101",
        ),
        formula=_formula,
    )
)
