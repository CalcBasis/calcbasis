"""mechanical/Y-2405 — cutting-off time with band and circular saws."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MOTION, SHAPE, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-2405"


BLADE = ("blade_speed", "tooth_pitch", "chip_load")


def _section(v):
    """Area in mm² and height along the feed in mm, None when it is not known."""
    shape = v["shape"]
    used = {"round": ("width",), "tube": ("width", "wall"), "rectangle": ("width", "height"), "area": ("area",)}[shape]
    need(CALC_ID, v, used, shape)
    reject_unused(CALC_ID, v, tuple(x for x in ("width", "height", "wall", "area") if x not in used), shape)
    if shape == "round":
        return math.pi * v["width"] ** 2 / 4.0, v["width"]
    if shape == "tube":
        if v["wall"] > v["width"] / 2.0:
            raise scope_error(CALC_ID, "the wall is more than the radius.", "Check the wall.")
        return math.pi * v["wall"] * (v["width"] - v["wall"]), v["width"]
    if shape == "rectangle":
        return v["width"] * v["height"], v["height"]
    return v["area"], None


def _formula(v, ctx):
    area, height = _section(v)
    total = area * v["pieces_at_once"]
    out = {}
    if v["cutting_rate"] is not None:
        reject_unused(CALC_ID, v, ("blade_speed", "chip_load"), "a given cutting rate")
        one = total / (100.0 * v["cutting_rate"])
        if height is not None:
            out["mean_feed"] = height / one
    else:
        need(CALC_ID, v, BLADE, "a cut without a cutting rate")
        if height is None:
            raise scope_error(CALC_ID, "the feed needs the height of the section.", "Give the cutting rate instead.")
        out["mean_feed"] = 1000.0 * v["blade_speed"] * v["chip_load"] / v["tooth_pitch"]
        one = height / out["mean_feed"]
    if v["tooth_pitch"] is not None and height is not None:
        out["mean_teeth"] = total / (height * v["tooth_pitch"])
        if out["mean_teeth"] < 3.0:
            ctx.warn(
                "few_teeth", "Fewer than three teeth are in the cut on average: teeth may break. Use a finer pitch."
            )
    whole = v["cuts"] * (one + v["time_between"])
    return {
        "cut_area": total / 100.0,
        "cutting_rate": total / (100.0 * one),
        "time_per_cut": one,
        "total_time": whole,
        "time_per_piece": whole / (v["cuts"] * v["pieces_at_once"]),
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cutting-off time with band and circular saws",
        version="1.0.0",
        summary="Time to saw off round, tubular and rectangular stock from the cutting rate in cm² per minute or from tooth pitch, chip load and blade speed, with the time for a batch.",
        keywords=(
            "band saw",
            "circular saw",
            "cutting rate",
            "cut-off time",
            "带锯",
            "圆锯",
            "切断时间",
            "锯切效率",
        ),
        inputs=(
            Param("shape", "Section of the stock.", kind="choice", choices=("round", "tube", "rectangle", "area")),
            Param(
                "width",
                "Outer diameter of round stock and tubes; for a rectangle the side that the blade spans.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Side of the rectangle along the feed.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall",
                "Wall of the tube.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area",
                "Area of any other section.",
                unit="mm**2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pieces_at_once",
                "Bars cut together.",
                symbol="k",
                required=False,
                default=1.0,
                default_reason="single bar",
                hard_min=1.0,
                whole=True,
                hard_max=1000.0,
            ),
            Param(
                "cutting_rate",
                "Area cut per minute. Give this or the three values of the blade.",
                unit="cm**2/min",
                symbol="q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "blade_speed",
                "Speed of the blade.",
                unit="m/min",
                symbol="v_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tooth_pitch",
                "Distance between two teeth.",
                unit="mm",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "chip_load",
                "Advance per tooth: thickness of the layer that each tooth takes off.",
                unit="mm",
                symbol="f_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cuts",
                "Number of cuts.",
                symbol="N",
                required=False,
                default=1.0,
                default_reason="one cut",
                hard_min=1.0,
                whole=True,
                hard_max=1000000.0,
            ),
            Param(
                "time_between",
                "Time to feed, clamp and return for each cut.",
                unit="min",
                symbol="t_r",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("cut_area", "Area of one cut.", "cm**2", "A_c"),
            Output("cutting_rate", "Area cut per minute.", "cm**2/min", "q"),
            Output("time_per_cut", "Sawing time of one cut.", "min", "t_1"),
            Output("total_time", "Time for all cuts.", "min", "t"),
            Output("mean_feed", "Mean speed at which the blade goes through the stock.", "mm/min", "v_f"),
            Output("mean_teeth", "Mean number of teeth in the cut.", "1", "z_m"),
            Output("time_per_piece", "Time for one piece.", "min", "t_p"),
        ),
        formulas=(
            "A = π·b²/4 (round), π·s·(b − s) (tube), b·h (rectangle)",
            "A_c = k·A, t_1 = A_c/q",
            "v_f = v_c·f_z/p, t_1 = H/v_f",
            "z_m = A_c/(H·p)",
            "t = N·(t_1 + t_r), t_p = t/(N·k)",
        ),
        assumptions=(
            "The blade goes through the full height of the section at a steady feed, or at a steady area per minute.",
            "Bars cut together lie side by side.",
        ),
        limitations=(
            "The cutting rate depends on material, size and blade; take it from the blade maker.",
            "Run-in of a circular blade is not included.",
            "A circular blade cuts along an arc; its number of teeth in the cut is a little higher than given.",
        ),
        sources=(
            SHAPE,
            MOTION,
        ),
        related=(
            "mechanical/Y-2003",
            "mechanical/Y-1003",
            "mechanical/Y-3406",
        ),
        formula=_formula,
    )
)
