"""mechanical/Y-2002 — turning time with several passes."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MOTION, NPTEL_TIME, need, reject_unused, scope_error, spindle_speed

CALC_ID = "mechanical/Y-2002"


def _formula(v, ctx):
    d1, d2 = v["start_diameter"], v["end_diameter"]
    passes, step = 1, 0.0
    if d2 is None:
        reject_unused(CALC_ID, v, ("depth_of_cut",), "one pass without end_diameter")
    else:
        need(CALC_ID, v, ("depth_of_cut",), "the number of passes")
        if d1 == d2:
            raise scope_error(CALC_ID, "both diameters are equal, so there is nothing to cut.", "Check them.")
        ratio = abs(d1 - d2) / (2.0 * v["depth_of_cut"])
        if ratio > 1000.0:
            raise scope_error(CALC_ID, "this needs more than 1000 passes.", "Check diameters and depth of cut.")
        passes = max(1, math.ceil(ratio * (1.0 - 1e-9)))
        step = (d2 - d1) / passes  # change of diameter per pass, negative outside
    # The edge meets the larger diameter of each pass: before the cut outside, after it inside.
    largest = [d1 + step * (k if step < 0.0 else k + 1) for k in range(passes)]
    reference = largest if v["control"] == "constant_surface_speed" else [max(largest)] * passes
    speeds = [spindle_speed(v["cutting_speed"], d) for d in reference]
    limit = v["highest_speed"]
    if limit is not None and max(speeds) > limit * (1.0 + 1e-12):
        ctx.warn("speed_limited", "The highest spindle speed is reached; the cutting speed falls below the one given.")
        speeds = [min(n, limit) for n in speeds]
    path = v["length"] + v["approach"] + v["overrun"]
    time = sum(path / (v["feed_per_turn"] * n) for n in speeds)
    out = {
        "passes": passes,
        "first_spindle_speed": speeds[0],
        "last_spindle_speed": speeds[-1],
        "cutting_time": time,
        "total_time": time + passes * v["return_time"],
    }
    if d2 is not None:
        out["depth_per_pass"] = abs(step) / 2.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Turning time with several passes",
        version="1.0.1",
        summary="Cutting time of longitudinal turning or boring with approach and overrun, from one or several passes, at a constant spindle speed or at a constant cutting speed that follows the diameter.",
        keywords=(
            "turning time",
            "machining time lathe",
            "number of passes",
            "constant surface speed",
            "车削时间",
            "车削工时",
            "走刀次数",
            "恒线速",
        ),
        inputs=(
            Param(
                "start_diameter",
                "Diameter before the first pass.",
                unit="mm",
                symbol="D_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_diameter",
                "Diameter after the last pass; larger than the first when boring. Leave it out for one pass.",
                unit="mm",
                symbol="D_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth_of_cut",
                "Largest depth per pass, on the radius. Needed with end_diameter.",
                unit="mm",
                symbol="a_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length", "Length of the turned surface.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "approach",
                "Distance before the cut that is run at feed speed.",
                unit="mm",
                symbol="L_a",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "overrun",
                "Distance after the cut that is run at feed speed.",
                unit="mm",
                symbol="L_o",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param("feed_per_turn", "Feed per turn.", unit="mm", symbol="f", hard_min=0.0, hard_min_exclusive=True),
            Param("cutting_speed", "Cutting speed.", unit="m/min", symbol="v_c", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "control",
                "constant_rpm keeps one spindle speed, set by the largest diameter that is cut (first pass outside, last pass in a bore); constant_surface_speed sets a new one for each pass.",
                kind="choice",
                choices=("constant_rpm", "constant_surface_speed"),
                required=False,
                default="constant_rpm",
                default_reason="usual on a manual lathe",
            ),
            Param(
                "highest_speed",
                "Highest spindle speed of the machine.",
                unit="rpm",
                symbol="n_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "return_time",
                "Time to go back and set the next depth, per pass.",
                unit="min",
                symbol="t_r",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("passes", "Number of passes.", "1", "i"),
            Output("depth_per_pass", "Depth of each pass, all equal.", "mm", "a"),
            Output("first_spindle_speed", "Spindle speed in the first pass.", "rpm", "n_1"),
            Output("last_spindle_speed", "Spindle speed in the last pass.", "rpm", "n_i"),
            Output("cutting_time", "Time at feed speed, all passes.", "min", "t_c"),
            Output("total_time", "With the time for going back.", "min", "t"),
        ),
        formulas=(
            "i = ⌈|D_1 − D_2|/(2·a_p)⌉",
            "n = min(1000·v_c/(π·D); n_max)",
            "t_c = Σ (L + L_a + L_o)/(f·n)",
            "t = t_c + i·t_r",
        ),
        assumptions=(
            "The cutting speed holds at the largest diameter that is cut in a pass.",
            "All passes have the same length, feed and depth.",
        ),
        limitations=(
            "Loading, tool changes and measuring are not included.",
            "A finishing pass with another feed must be added as a second calculation.",
        ),
        sources=(
            NPTEL_TIME,
            MOTION,
        ),
        related=(
            "mechanical/Y-1001",
            "mechanical/Y-1003",
            "mechanical/Y-1404",
            "mechanical/Y-2003",
        ),
        formula=_formula,
    )
)
