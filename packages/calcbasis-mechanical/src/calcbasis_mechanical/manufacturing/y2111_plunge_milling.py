"""mechanical/Y-2111 — plunge milling: section, power and time."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import POWER, SHAPE, many, scope_error, spindle_speed

CALC_ID = "mechanical/Y-2111"


def _formula(v, ctx):
    radius, step = v["tool_diameter"] / 2.0, v["step"]
    if v["wall_depth"] > radius * (1.0 + 1e-12):
        raise scope_error(CALC_ID, "the stock is wider than half of the cutter.", "Plunge in several rows.")
    if step > 2.0 * radius:
        raise scope_error(CALC_ID, "the step is larger than the cutter.", "Take a smaller step.")
    chord = math.sqrt(max(0.0, radius**2 - step**2 / 4.0))
    ridge = radius - chord
    if ridge >= v["wall_depth"]:
        raise scope_error(CALC_ID, "ridges as high as the stock would be left.", "Take a smaller step.")
    left = radius * step - step / 2.0 * chord - radius**2 * math.asin(min(1.0, step / (2.0 * radius)))
    section = v["wall_depth"] * step - left
    rpm = spindle_speed(v["cutting_speed"], v["tool_diameter"])
    feed = v["feed_per_tooth"] * v["teeth"] * rpm
    rate = section * feed / 1000.0
    power = v["specific_force"] * rate / 60000.0
    plunges = many(CALC_ID, v["wall_length"] / step, "plunges")
    back = 0.0 if v["retract_feed"] is None else v["plunge_depth"] / v["retract_feed"]
    return {
        "section": section,
        "ridge": ridge,
        "feed_rate": feed,
        "removal_rate": rate,
        "power": power,
        "torque": 30000.0 * power / (math.pi * rpm),
        "plunges": plunges,
        "time": plunges * (v["plunge_depth"] / feed + back),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Plunge milling: section, power and time",
        version="1.0.0",
        summary="Section removed per plunge, ridges left on the wall, removal rate, power, torque and time of plunge milling along a wall from the step, the depth into the wall and the feed.",
        keywords=(
            "plunge milling",
            "z-axis milling",
            "step over",
            "scallop height",
            "removal rate",
            "插铣",
            "轴向铣削",
            "步距",
            "残留高度",
        ),
        inputs=(
            Param(
                "tool_diameter", "Diameter of the cutter.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "wall_depth",
                "Stock across the wall, up to half of the cutter.",
                unit="mm",
                symbol="a_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "step",
                "Step along the wall between plunges.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("teeth", "Teeth.", symbol="z", hard_min=1.0, whole=True),
            Param(
                "feed_per_tooth",
                "Feed per tooth along the axis.",
                unit="mm",
                symbol="f_z",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("cutting_speed", "Cutting speed.", unit="m/min", symbol="v_c", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "specific_force",
                "Specific cutting force at this feed.",
                unit="MPa",
                symbol="k_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plunge_depth",
                "Depth of the plunge with the approach.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("wall_length", "Length of the wall.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "retract_feed",
                "Feed rate on the way back.",
                unit="mm/min",
                symbol="v_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("section", "Section removed per plunge.", "mm**2", "A"),
            Output("ridge", "Height of the ridges on the wall.", "mm", "h_r"),
            Output("feed_rate", "Feed rate.", "mm/min", "v_f"),
            Output("removal_rate", "Removal rate in the cut.", "cm**3/min", "Q"),
            Output("power", "Cutting power.", "kW", "P_c"),
            Output("torque", "Torque.", "N*m", "M_c"),
            Output("plunges", "Plunges for the wall.", "1", "i"),
            Output("time", "Time without the moves to the next place.", "min", "t"),
        ),
        formulas=(
            "h_r = R − √(R² − s²/4), R = D/2",
            "A = a_e·s − (R·s − s/2·√(R² − s²/4) − R²·asin(s/(2·R)))",
            "Q = A·v_f, P_c = k_c·Q",
            "i = ⌈L/s⌉",
        ),
        assumptions=("Every plunge follows one beside it, so the section is that of steady work.",),
        limitations=(
            "The first plunge cuts a larger section.",
            "The cutter must be made for plunging: its inserts cut only over their radial width.",
        ),
        sources=(
            SHAPE,
            POWER,
        ),
        related=(
            "mechanical/Y-2103",
            "mechanical/Y-2107",
            "mechanical/Y-1201",
        ),
        formula=_formula,
    )
)
