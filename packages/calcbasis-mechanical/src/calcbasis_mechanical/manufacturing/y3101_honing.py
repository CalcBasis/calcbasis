"""mechanical/Y-3101 — honing: cross-hatch angle, strokes and time."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MOTION, need, one_of, reject_unused, scope_error, spindle_speed, surface_speed

CALC_ID = "mechanical/Y-3101"


def _formula(v, ctx):
    stroke = v["bore_length"] + 2.0 * v["overrun"] - v["stone_length"]
    if stroke <= 1e-9 * v["bore_length"]:
        raise scope_error(CALC_ID, "the stones are as long as the bore with its overrun.", "Take shorter stones.")
    if one_of(CALC_ID, v, ("spindle_speed", "cross_angle")) == "spindle_speed":
        need(CALC_ID, v, ("stroke_rate",), "with the spindle speed")
        reject_unused(CALC_ID, v, ("cutting_speed",), "the spindle speed is given")
        axial = 2.0 * stroke * v["stroke_rate"] / 1000.0
        around = surface_speed(v["spindle_speed"], v["bore_diameter"])
    else:
        need(CALC_ID, v, ("cutting_speed",), "with the cross-hatch angle")
        reject_unused(CALC_ID, v, ("stroke_rate",), "the angle is given")
        half = math.radians(v["cross_angle"] / 2.0)
        axial, around = v["cutting_speed"] * math.sin(half), v["cutting_speed"] * math.cos(half)
    if v["overrun"] >= v["stone_length"] / 2.0:
        ctx.warn("large_overrun", "The stones leave the bore by half or more: they may tilt and open the ends.")
    out = {
        "angle": 2.0 * math.degrees(math.atan2(axial, around)),
        "rpm": spindle_speed(around, v["bore_diameter"]),
        "strokes": 500.0 * axial / stroke,
        "stroke_length": stroke,
        "axial_speed": axial,
        "surface_speed_result": around,
        "mark_speed": math.hypot(axial, around),
    }
    if v["stock"] is not None:
        need(CALC_ID, v, ("removal_rate",), "with the stock")
        out["time"] = v["stock"] / v["removal_rate"]
        out["stroke_count"] = out["strokes"] * out["time"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Honing: cross-hatch angle, strokes and time",
        version="1.0.0",
        summary="Cross-hatch angle from spindle speed and stroke rate, or both from a wanted angle and cutting speed, with the stroke length for the stones and the honing time from the removal rate.",
        keywords=(
            "honing",
            "cross-hatch angle",
            "stroke rate",
            "hone stones",
            "cylinder bore",
            "珩磨",
            "交叉角",
            "网纹角",
            "往复次数",
            "油石",
        ),
        inputs=(
            Param(
                "bore_diameter", "Diameter of the bore.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("bore_length", "Length of the bore.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "stone_length", "Length of the stones.", unit="mm", symbol="l_s", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("overrun", "Overrun of the stones at each end.", unit="mm", symbol="l_u", hard_min=0.0),
            Param(
                "spindle_speed",
                "Spindle speed.",
                unit="rpm",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stroke_rate",
                "Double strokes per minute.",
                unit="1/min",
                symbol="n_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cross_angle",
                "Angle between the marks, measured across the bore axis, to get the speeds.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=170.0,
            ),
            Param(
                "cutting_speed",
                "Speed along the marks, with the angle.",
                unit="m/min",
                symbol="v_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stock",
                "Stock on the diameter.",
                unit="um",
                symbol="z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "removal_rate",
                "Growth of the diameter per minute, from a trial.",
                unit="um/min",
                symbol="w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("angle", "Cross-hatch angle.", "deg", "α_r"),
            Output("rpm", "Spindle speed.", "rpm", "n_r"),
            Output("strokes", "Double strokes per minute.", "1/min", "n_d"),
            Output("stroke_length", "Stroke length.", "mm", "l_h"),
            Output("axial_speed", "Speed along the axis.", "m/min", "v_a"),
            Output("surface_speed_result", "Speed around the bore.", "m/min", "v_u"),
            Output("mark_speed", "Speed along the marks.", "m/min", "v_r"),
            Output("time", "Honing time.", "min", "t"),
            Output("stroke_count", "Double strokes in this time.", "1", "N_h"),
        ),
        formulas=(
            "l_h = L + 2·l_u − l_s",
            "v_a = 2·l_h·n_h, v_u = π·D·n",
            "tan(α/2) = v_a/v_u",
            "v_r = √(v_a² + v_u²)",
            "t = z/w",
        ),
        assumptions=("The mean axial speed stands for the whole stroke; at its ends the marks lie flatter.",),
        limitations=(
            "Some drawings give the angle to the bore axis instead: that is 180° less this angle.",
            "The removal rate depends on stones, pressure and material; take it from a trial.",
        ),
        sources=(MOTION,),
        related=(
            "mechanical/Y-3102",
            "mechanical/Y-3002",
            "mechanical/Y-2004",
        ),
        formula=_formula,
    )
)
