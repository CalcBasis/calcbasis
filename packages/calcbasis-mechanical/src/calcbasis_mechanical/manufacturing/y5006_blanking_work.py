"""mechanical/Y-5006 — blanking work, and force with a sheared punch."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import POWER, SHEARING, need, scope_error

CALC_ID = "mechanical/Y-5006"


def _formula(v, ctx):
    depth = v["penetration"] * v["thickness"]
    height, force = v["shear_height"], v["flat_force"]
    ratio = min(1.0, depth / height) if height > 0.0 else 1.0
    work = force * depth
    out = {
        "work": work,
        "peak_force": force * ratio,
        "force_ratio": ratio,
        "working_travel": depth + height,
    }
    if 0.0 < height <= depth:
        ctx.warn("no_relief", "The edge is lower than the depth of the cut: it does not reduce the largest force.")
    drive = v["press_efficiency"]
    if v["stroke_rate"] is not None:
        need(CALC_ID, v, ("press_efficiency",), "the power")
        out["average_power"] = work * v["stroke_rate"] / 60.0 / drive / 1000.0
    if v["flywheel_inertia"] is not None or v["flywheel_speed"] is not None:
        need(CALC_ID, v, ("flywheel_inertia", "flywheel_speed", "press_efficiency"), "the flywheel")
        stored = v["flywheel_inertia"] * (math.pi * v["flywheel_speed"] / 30.0) ** 2 / 2.0
        share = work / drive / stored
        if share >= 1.0:
            raise scope_error(
                CALC_ID,
                "the stroke takes more energy than the flywheel holds.",
                "The press would stall: take a larger one.",
            )
        out["speed_drop"] = 1.0 - math.sqrt(1.0 - share)
        if out["speed_drop"] > 0.2:
            ctx.warn("large_drop", "The flywheel loses more than a fifth of its speed in one stroke.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Blanking work, and force with a sheared punch",
        version="1.0.0",
        summary="Work of one blanking stroke, force and stroke with an edge ground at an angle, and the average power and the drop in speed of the flywheel.",
        keywords=(
            "blanking work",
            "punch shear",
            "flywheel energy",
            "press power",
            "冲裁功",
            "斜刃冲裁",
            "飞轮能量",
            "冲床功率",
        ),
        inputs=(
            Param(
                "flat_force",
                "Blanking force with flat edges.",
                unit="kN",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "penetration",
                "Depth over which the full force acts, over the thickness.",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "shear_height",
                "Height difference along the inclined edge; 0 for a flat edge.",
                unit="mm",
                symbol="H",
                required=False,
                default=0.0,
                default_reason="flat edges",
                hard_min=0.0,
            ),
            Param(
                "stroke_rate",
                "Strokes with a cut in a minute.",
                unit="1/min",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "press_efficiency",
                "Efficiency of the press.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "flywheel_inertia",
                "Moment of inertia of the flywheel.",
                unit="kg*m**2",
                symbol="J",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flywheel_speed",
                "Speed of the flywheel before the stroke.",
                unit="rpm",
                symbol="n_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("work", "Work of one stroke.", "J", "W"),
            Output("peak_force", "Largest force with the inclined edge.", "kN", "F_h"),
            Output("force_ratio", "The same over the force of a flat edge.", "1", "r_F"),
            Output("working_travel", "Travel of the punch under load.", "mm", "s"),
            Output("average_power", "Average power of the motor.", "kW", "P"),
            Output("speed_drop", "Drop of the flywheel speed in one stroke, over its speed.", "1", "Δ"),
        ),
        formulas=(
            "W = F·p·t",
            "F_h = F·min(1, p·t/H)",
            "s = p·t + H",
            "P = W·n/(60·η)",
            "Δ = 1 − √(1 − 2·W/(η·J·ω²)), ω = π·n_f/30",
        ),
        assumptions=(
            "The full shear force acts from contact to separation at each point of the cut; the penetration covers the real, rounder curve.",
            "The edge slopes evenly along the whole length of the cut.",
            "The motor brings back the energy of the flywheel between two strokes.",
        ),
        limitations=(
            "An inclined edge bends the piece on its side: slope the die for blanks and the punch for holes.",
            "One-sided slopes push the punch sideways.",
        ),
        sources=(
            SHEARING,
            POWER,
        ),
        related=(
            "mechanical/Y-5001",
            "mechanical/Y-5016",
            "mechanical/Y-5012",
        ),
        formula=_formula,
    )
)
