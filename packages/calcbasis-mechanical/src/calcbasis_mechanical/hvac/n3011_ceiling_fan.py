"""mechanical/N-3011 — ceiling fan: size, power and the setting it allows."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_FANS

CALC_ID = "mechanical/N-3011"


_SIZES = (
    (13.94, 1066.8),
    (20.90, 1219.2),
    (34.84, 1320.8),
)  # m² served, mm diameter (150, 225 and 375 ft²; 42, 48 and 52 in)


def _diameter(area):
    if area <= _SIZES[0][0]:
        return _SIZES[0][1]
    if area >= _SIZES[-1][0]:
        return _SIZES[-1][1]
    for index in range(len(_SIZES) - 1):
        low, high = _SIZES[index], _SIZES[index + 1]
        if low[0] <= area <= high[0]:
            share = (area - low[0]) / (high[0] - low[0])
            return low[1] + share * (high[1] - low[1])
    return _SIZES[-1][1]


def _formula(v, ctx):
    area = v["floor_area"]
    fans = max(1.0, math.ceil(area / _SIZES[-1][0]))
    each = area / fans
    diameter = _diameter(each)
    rise = v["raised_setting"] - v["base_setting"]
    if rise <= 0.0:
        ctx.warn("no_rise", "The setting with the fan is not higher than the one without it, so the fan saves nothing.")
    height = v["room_height"] - 0.3
    blade = min(2.4, height)
    out = {
        "diameter": diameter,
        "fans": fans,
        "area_each": each,
        "setting_rise": rise,
        "saving_low": 0.30,
        "saving_high": 0.45,
        "blade_height": blade,
        "ceiling_gap": v["room_height"] - blade,
    }
    if v["room_height"] - blade < 0.3:
        ctx.warn(
            "low_ceiling",
            "The room is too low to leave the 1 ft to 2 ft between the blades and the ceiling that the lecture asks for.",
        )
    if v["fan_flow"] is not None:
        power = v["fan_flow"] * v["fan_pressure"] / v["fan_efficiency"]
        out["power"] = power
        out["total_power"] = power * fans
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Ceiling fan for a room: blade size by the area it serves, the power it takes and the raised "
            "thermostat setting"
        ),
        version="1.0.0",
        summary=(
            "Ceiling fan of a room after section 40.6 of the NPTEL lecture: the blade diameter that goes with the "
            "area one fan serves, the number of fans a room needs, the power a ventilating fan takes from its "
            "flow and its pressure, and the higher thermostat setting that a fan allows with the saving the "
            "lecture reports."
        ),
        keywords=(
            "ceiling fan size",
            "fan diameter by area",
            "raised thermostat setting",
            "fan power",
            "air movement for comfort",
            "吊扇直径",
            "吊扇服务面积",
            "提高设定温度",
            "风扇功率",
            "室内空气流动",
        ),
        inputs=(
            Param(
                "floor_area",
                "Floor area the fans have to serve.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fan_flow",
                "Air a fan moves, to work out the power it takes. Leave it out where only the size is looked for.",
                unit="m**3/s",
                symbol="Q_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
                required=False,
            ),
            Param(
                "fan_pressure",
                "Pressure the fan raises.",
                unit="Pa",
                symbol="ΔP_f",
                hard_min=0.0,
                hard_max=10000.0,
                default=20.0,
                default_reason="a fan that blows into a room",
            ),
            Param(
                "fan_efficiency",
                "Efficiency of the fan with its motor. The lecture gives about 0.35 for a small single phase motor and up to 0.85 for a large three phase one.",
                unit="1",
                symbol="η_f",
                hard_min=0.1,
                hard_max=0.9,
                default=0.35,
                default_reason="a small single phase motor, as the lecture gives",
            ),
            Param(
                "base_setting",
                "Thermostat setting without the fan.",
                unit="degC",
                symbol="t_0",
                hard_min=16.0,
                hard_max=32.0,
                default=25.0,
                default_reason="the 25 °C of the lecture",
            ),
            Param(
                "raised_setting",
                "Thermostat setting with the fan running. The lecture reports that it may go to 29 °C or 30 °C.",
                unit="degC",
                symbol="t_1",
                hard_min=16.0,
                hard_max=34.0,
                default=29.0,
                default_reason="the lower of the two the lecture reports",
            ),
            Param(
                "room_height",
                "Height of the room, to report the height the fan is hung at.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
                default=3.0,
                default_reason="a usual room",
            ),
        ),
        outputs=(
            Output("diameter", "Blade diameter that table 40.1 gives for the area one fan serves.", "mm", "d"),
            Output("fans", "Fans the room needs at the area of the table.", "1", "n"),
            Output("area_each", "Floor area one fan serves.", "m**2", "a"),
            Output("power", "Power one fan takes.", "W", "W_f"),
            Output("total_power", "Power of all the fans.", "W", "W_t"),
            Output("setting_rise", "How much higher the thermostat may be set.", "K", "Δt"),
            Output("saving_low", "Bottom of the saving the lecture reports.", "1", "s_1"),
            Output("saving_high", "Top of the saving the lecture reports.", "1", "s_2"),
            Output(
                "blade_height",
                "Height above the floor the blades should hang at, which the lecture puts at 7 ft to 8 ft.",
                "m",
                "h_b",
            ),
            Output("ceiling_gap", "Gap that is left between the blades and the ceiling at that height.", "m", "g"),
        ),
        formulas=(
            "table 40.1: 42 in for 150 ft², 48 in for 225 ft², 52 in for 375 ft²",
            "W_f = Q_f·ΔP_f/η_f",
            "Δt = t_1 − t_0",
        ),
        assumptions=(
            "One fan serves the area of table 40.1; a larger room gets as many fans as that area divides into.",
            (
                "The fan does not cool the room. It only moves the air over the people, so the thermostat may stand "
                "higher."
            ),
            (
                "The saving of 30 % to 45 % is the one the lecture reports for a fan used together with air "
                "conditioning."
            ),
        ),
        limitations=(
            (
                "Table 40.1 holds three sizes only, in square feet and inches. Between them the diameter is "
                "interpolated; outside them the nearest size is reported."
            ),
            (
                "The table and the saving are from a lecture, not from a standard. They are a guide for a first "
                "estimate."
            ),
            (
                "What the moving air does to comfort is not worked out here. For the effect of air velocity on "
                "comfort use mechanical/N-1101 or mechanical/N-1108."
            ),
            "The power of the fan ends up as heat in the room, which this calculation does not add to the load.",
        ),
        sources=(NPTEL_FANS,),
        related=(
            "mechanical/N-1101",
            "mechanical/N-1108",
            "mechanical/N-3004",
            "mechanical/Q-6109",
        ),
        formula=_formula,
    )
)
