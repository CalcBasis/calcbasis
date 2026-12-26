"""mechanical/Y-3002 — grinding time: surface, traverse and plunge grinding."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MOTION, SHAPE, many, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-3002"


OWN = {
    "surface": ("infeed", "length", "width", "wheel_width", "cross_feed", "table_speed"),
    "traverse": ("infeed", "length", "work_rpm", "traverse_feed"),
    "plunge": ("plunge_rate",),
}
EXTRA = {
    "surface": ("spark_out_passes", "overtravel"),
    "traverse": ("spark_out_passes", "overtravel"),
    "plunge": ("dwell",),
}


def _formula(v, ctx):
    process = v["process"]
    need(CALC_ID, v, OWN[process], f"{process} grinding")
    mine = OWN[process] + EXTRA[process]
    others = {x for names in (*OWN.values(), *EXTRA.values()) for x in names if x not in mine}
    reject_unused(CALC_ID, v, tuple(sorted(others)), f"{process} grinding")
    if process == "plunge":
        out = {}
        time = v["stock"] / v["plunge_rate"] + (v["dwell"] or 0.0)
    else:
        travel = v["length"] + (v["overtravel"] or 0.0)
        if process == "surface":
            if v["cross_feed"] > v["wheel_width"]:
                raise scope_error(CALC_ID, "the cross feed is wider than the wheel.", "The wheel would leave ridges.")
            one = travel * (v["width"] + v["wheel_width"]) / (1000.0 * v["table_speed"] * v["cross_feed"])
        else:
            one = travel / (v["work_rpm"] * v["traverse_feed"])
        passes = many(CALC_ID, v["stock"] / v["infeed"], "passes") + (v["spark_out_passes"] or 0.0)
        out = {"passes": passes, "time_per_pass": one}
        time = passes * one
    return {**out, "grinding_time": time, "total_time": time + v["handling_time"]}


register(
    Calculation(
        id=CALC_ID,
        name="Grinding time: surface, traverse and plunge grinding",
        version="1.0.0",
        summary="Time for surface grinding with a reciprocating table, for traverse grinding of shafts and bores, and for plunge grinding, with spark-out passes or dwell.",
        keywords=(
            "grinding time",
            "surface grinding",
            "cylindrical grinding",
            "spark-out",
            "磨削时间",
            "平面磨",
            "外圆磨",
            "无火花磨削",
        ),
        inputs=(
            Param(
                "process",
                "surface: reciprocating table. traverse: shaft or bore with the wheel moving along it. plunge: the wheel is fed in without moving along.",
                kind="choice",
                choices=("surface", "traverse", "plunge"),
            ),
            Param(
                "stock",
                "Layer to remove; on the radius for round work.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "infeed",
                "Infeed per pass, on the radius for round work (surface, traverse).",
                unit="mm",
                symbol="a_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spark_out_passes",
                "Passes without infeed (surface, traverse).",
                symbol="N_s",
                required=False,
                hard_min=0.0,
                hard_max=1000.0,
                whole=True,
            ),
            Param(
                "length",
                "Length of the work along the table or the axis (surface, traverse).",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "overtravel",
                "Extra travel of the table or the wheel in both directions together.",
                unit="mm",
                symbol="U",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "width",
                "Width of the work (surface).",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wheel_width",
                "Width of the wheel (surface).",
                unit="mm",
                symbol="b_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cross_feed",
                "Cross feed per stroke of the table (surface).",
                unit="mm",
                symbol="f_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "table_speed",
                "Speed of the table (surface).",
                unit="m/min",
                symbol="v_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "work_rpm",
                "Speed of the work (traverse).",
                unit="rpm",
                symbol="n_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "traverse_feed",
                "Travel of the wheel along the axis per turn of the work (traverse).",
                unit="mm",
                symbol="f_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plunge_rate",
                "Infeed rate, on the radius (plunge).",
                unit="mm/min",
                symbol="v_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("dwell", "Dwell at the final size (plunge).", unit="min", symbol="t_d", required=False, hard_min=0.0),
            Param(
                "handling_time",
                "Time for loading and measuring.",
                unit="min",
                symbol="t_h",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("passes", "Passes over the surface, with those for spark-out.", "1", "N"),
            Output("time_per_pass", "Time for one pass over the whole surface.", "min", "t_1"),
            Output("grinding_time", "Grinding time.", "min", "t_g"),
            Output("total_time", "Grinding and handling time.", "min", "t"),
        ),
        formulas=(
            "N = ⌈s/a_e⌉ + N_s",
            "t_1 = (L + U)·(b + b_s)/(1000·v_w·f_c) (surface)",
            "t_1 = (L + U)/(n_w·f_a) (traverse)",
            "t_g = N·t_1; t_g = s/v_r + t_d (plunge)",
            "t = t_g + t_h",
        ),
        assumptions=(
            "The table is fed across at every stroke, forward and back, and moves at a steady speed.",
            "In surface grinding the wheel starts and ends beside the work.",
            "In traverse grinding the infeed is set at one end or at both; give the infeed of one pass.",
        ),
        limitations=(
            "Time to reverse table and wheel is not included; short strokes take longer.",
            "Machine and work bend under the force, so more spark-out may be needed than planned.",
            "Dressing of the wheel is not included.",
        ),
        sources=(
            SHAPE,
            MOTION,
        ),
        related=(
            "mechanical/Y-3001",
            "mechanical/Y-3007",
            "mechanical/Y-2002",
        ),
        formula=_formula,
    )
)
