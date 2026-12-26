"""mechanical/J-8502 — timber stair: tread and stringer."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TIMBER_STATICS, scope_error

CALC_ID = "mechanical/J-8502"


def _formula(v, ctx):
    if v["tread_depth"] < v["going"]:
        raise scope_error(
            CALC_ID, "the tread is less deep than the going, so there is a gap.", "Check tread_depth and going."
        )
    span, going = 1000.0 * v["width"], v["going"]
    dead, live = v["dead_load"] / 1000.0 * going, v["load"] / 1000.0 * going  # N/mm
    single = 1000.0 * v["single_load"]
    deep, thick = v["tread_depth"], v["tread_thickness"]
    stiff = v["modulus"] * v["load_factor"]
    moment = max((dead + live) * span**2 / 8.0, dead * span**2 / 8.0 + single * span / 4.0)
    push = max((dead + live) * span / 2.0, dead * span / 2.0 + single)
    inertia = deep * thick**3 / 12.0
    sag = 5.0 * dead * span**4 / 384.0 + max(5.0 * live * span**4 / 384.0, single * span**3 / 48.0)
    out = {
        "tread_bending": 6.0 * moment / (deep * thick**2),
        "tread_shear": 1.5 * push / (deep * thick),
        "tread_deflection": sag / (stiff * inertia),
    }
    slope = math.atan(v["rise"] / going)
    long, wide, high = v["steps"] * going, v["stringer_width"], v["stringer_depth"]
    line = (v["dead_load"] + v["load"]) / 1000.0 * span / 2.0
    out |= {
        "stringer_bending": 6.0 * line * long**2 / 8.0 / (wide * high**2),
        "stringer_shear": 1.5 * line * long / 2.0 * math.cos(slope) / (wide * high),
        "stringer_deflection": 5.0 * line * long**4 / (384.0 * stiff * wide * high**3 / 12.0 * math.cos(slope)),
        "pitch": math.degrees(slope),
        "step_measure": 2.0 * v["rise"] + going,
        "reaction": line * long / 2000.0,
    }
    ratio = v["deflection_ratio"]
    out["utilization"] = max(
        max(out["tread_bending"], out["stringer_bending"]) / v["bending_strength"],
        max(out["tread_shear"], out["stringer_shear"]) / v["shear_strength"],
        out["tread_deflection"] * ratio / span,
        out["stringer_deflection"] * ratio * math.cos(slope) / long,
    )
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "A tread or a stringer is too weak or bends too much.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Timber stair: tread and stringer",
        version="1.0.0",
        summary="Bending, shear and deflection of the treads and the two stringers of a straight timber stair under a spread load and a single load.",
        keywords=(
            "stair",
            "staircase",
            "tread",
            "stringer",
            "step",
            "木楼梯",
            "踏步板",
            "梯梁",
            "斜梁",
            "楼梯活荷载",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "load",
                "Design live load for each square metre of plan.",
                unit="kPa",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("single_load", "Design single load on a tread.", unit="kN", symbol="Q", hard_min=0.0),
            Param(
                "dead_load",
                "Design weight of the stair for each square metre of plan.",
                unit="kPa",
                symbol="g",
                hard_min=0.0,
            ),
            Param(
                "load_factor",
                "Design load over service load, for the deflections.",
                symbol="γ",
                required=False,
                default=1.45,
                default_reason="mean of 1.3 for weight and 1.5 for live load",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the stair, between the stringers.",
                unit="m",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "going", "Horizontal depth of a step.", unit="mm", symbol="g_s", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("rise", "Height of a step.", unit="mm", symbol="r_s", hard_min=0.0, hard_min_exclusive=True),
            Param("steps", "Number of steps in the flight.", symbol="n", hard_min=1.0, whole=True),
            Param(
                "tread_depth",
                "Depth of a tread board, from front to back.",
                unit="mm",
                symbol="b_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tread_thickness", "Thickness of a tread.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "stringer_width",
                "Thickness of a stringer.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stringer_depth",
                "Depth of a stringer that is left below the cuts or grooves for the steps, at right angles to the slope.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength",
                "Design bending strength.",
                unit="MPa",
                symbol="f_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength",
                "Design shear strength.",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("modulus", "Modulus of elasticity.", unit="MPa", symbol="E", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "deflection_ratio",
                "Span over the largest deflection.",
                symbol="λ_w",
                required=False,
                default=250.0,
                default_reason="usual for floors",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization, the largest of the checks. Safe up to 1.", "1", "u"),
            Output("tread_bending", "Bending stress of a tread.", "MPa", "σ_t"),
            Output("tread_shear", "Shear stress of a tread.", "MPa", "τ_t"),
            Output("tread_deflection", "Deflection of a tread.", "mm", "w_t"),
            Output("stringer_bending", "Bending stress of a stringer.", "MPa", "σ_s"),
            Output("stringer_shear", "Shear stress of a stringer.", "MPa", "τ_s"),
            Output("stringer_deflection", "Vertical deflection of a stringer.", "mm", "w_s"),
            Output("pitch", "Slope of the stair.", "deg", "α"),
            Output("step_measure", "Two rises and one going.", "mm", "s_m"),
            Output("reaction", "Vertical load at each end of a stringer.", "kN", "R"),
        ),
        formulas=(
            "tread: M = max((g + q)·g_s·B²/8, g·g_s·B²/8 + Q·B/4)",
            "stringer: L = n·g_s, w = (g + q)·B/2, M = w·L²/8, V = w·L·cos α/2",
            "w_s = 5·w·L⁴/(384·γ·E·I·cos α)",
        ),
        assumptions=(
            "Treads rest freely on both stringers, and the risers do not help. One tread carries the whole single load at its middle.",
            "Each stringer carries half of the stair and rests freely at both ends on level seats.",
            "The small axial force in the stringers is left out.",
        ),
        limitations=(
            "Only statics, no code check. Take loads and strengths from the code that applies, for example mechanical/J-5001.",
            "The deflection does not contain creep. Fixings of the treads and the seats of the stringers need their own check.",
            "The step measure is only printed for comparison with the rules for comfort and safety of your building code.",
        ),
        sources=(TIMBER_STATICS,),
        related=(
            "mechanical/J-6101",
            "mechanical/J-8501",
            "mechanical/J-5001",
        ),
        formula=_formula,
    )
)
