"""mechanical/L-4407 — wind and machine loads of air coolers, GB 51006-2014 5.4 and 7.4.8."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._gb51006 import CONDITIONS, design_pressure, gb51006

CALC_ID = "mechanical/L-4407"


def _formula(v, ctx):
    pressure = design_pressure(v, ctx) * v["height_factor"] * v["gust_factor"]
    count = int(v["count"])
    transverse = 1.3 * pressure * v["length"] * v["height"]
    out = {
        "force_on_long_side": transverse,
        "force_on_short_side": 1.3 * pressure * v["widest_width"] * v["height"],
        "design_pressure": pressure / (v["height_factor"] * v["gust_factor"]),
    }
    if v["fan_weight"] is not None:
        one = 0.3 * v["fan_weight"]
        out["machine_vertical_load"] = 1.5 * v["fan_weight"]
        out["machine_horizontal_load"] = one * (count if count <= 2 else max(2.0, math.sqrt(count)))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind and machine loads of air coolers (GB 51006)",
        version="1.0.0",
        summary="Wind force on air coolers on a frame and the equivalent static loads of their fans and motors to GB 51006-2014.",
        keywords=(
            "GB 51006",
            "air cooler wind load",
            "fin fan",
            "fan and motor equivalent load",
            "air-cooled heat exchanger",
            "空冷器风荷载",
            "风机电机当量荷载",
            "屋顶设备风荷载",
        ),
        inputs=(
            Param(
                "basic_wind_pressure",
                "Basic wind pressure of the site (mechanical/L-4001).",
                unit="kN/m^2",
                symbol="w_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "height_factor",
                "Height factor of the wind pressure at the level (mechanical/L-4003).",
                symbol="μ_z",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "condition",
                "Load condition; the water test uses 0.15 and work with an outdoor crane 0.30 kN/m² instead of the site pressure.",
                kind="choice",
                choices=CONDITIONS,
                default="operation",
                default_reason="Normal operation.",
            ),
            Param(
                "gust_factor",
                "Along-wind vibration factor at the level (mechanical/L-4201).",
                symbol="β_z",
                default=1.0,
                default_reason="Stiff structure, no vibration factor.",
                hard_min=1.0,
                hard_max=5.0,
            ),
            Param(
                "length",
                "Length of the long side that faces the wind.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=300.0,
            ),
            Param(
                "widest_width",
                "Width of the widest air cooler, the area for wind along the row.",
                unit="m",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "height",
                "Height of the air coolers.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "fan_weight",
                "Weight of one fan with its motor.",
                unit="kN",
                symbol="G_k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "count",
                "Number of equal fan and motor sets that act together.",
                symbol="n",
                whole=True,
                default=1,
                default_reason="One set.",
                hard_min=1,
                hard_max=500,
            ),
        ),
        outputs=(
            Output("force_on_long_side", "Wind force on the long side.", "kN", "F_L"),
            Output("force_on_short_side", "Wind force for wind along the row.", "kN", "F_B"),
            Output("design_pressure", "Basic wind pressure used.", "kN/m^2", "w_d"),
            Output(
                "machine_vertical_load", "Equivalent vertical load of one fan and motor, with its weight.", "kN", "F_vk"
            ),
            Output("machine_horizontal_load", "Equivalent horizontal load of all fans and motors.", "kN", "F_dk"),
        ),
        formulas=(
            "F_L = 1.3 β_z μ_z w_d L h, F_B = 1.3 β_z μ_z w_d B h",
            "F_vk = 1.5 G_k",
            "F_dk = 0.3 G_k for one set, 0.6 G_k for two, 0.3 G_k max(2, √n) for more",
            "w_d = max(w_0, 0.35) in operation and maintenance, 0.15 in the water test, 0.30 with an outdoor crane (kN/m²)",
        ),
        assumptions=(
            "All fan and motor sets have the same weight; the code combines more than two by the root of the sum of squares, with at least the two largest.",
        ),
        limitations=(
            "The machine loads belong to normal operation.",
            "The rows are counted once for wind along the row, with the widest cooler.",
        ),
        sources=(
            gb51006(
                "5.4.1, 5.4.2, 7.4.8, Eq. 5.4.1 to 5.4.2-3",
                "Shape coefficient 1.3 and equivalent loads of fans and motors.",
            ),
            gb51006(
                "7.4.1",
                "Basic wind pressure at least 0.35 kN/m² in operation and maintenance, 0.15 in the water test, 0.30 with an outdoor crane.",
            ),
        ),
        related=(
            "mechanical/L-4001",
            "mechanical/L-4003",
            "mechanical/L-4401",
            "mechanical/L-1217",
        ),
        formula=_formula,
    )
)
