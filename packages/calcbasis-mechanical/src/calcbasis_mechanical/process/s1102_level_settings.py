"""mechanical/S-1102 — liquid level settings of a separator or drum."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, VERTICAL_HEIGHTS, positive, segment_area

CALC_ID = "mechanical/S-1102"


def _formula(v, ctx):
    d, flow = v["diameter"] / 1000.0, v["liquid_flow"] / 60.0
    gap, start = v["least_gap"] / 1000.0, v["low_trip_level"] / 1000.0
    lying = v["orientation"] == "horizontal"
    if lying and v["length"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: length is needed for a horizontal vessel.",
            hint="Give the length between the head seams.",
        )
    if lying and start + 3.0 * gap >= d:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the levels with their least gaps do not fit into the vessel. No result is returned.",
            hint="Take a larger diameter, or smaller gaps if the instruments allow them.",
        )

    def volume(level):
        if lying:
            return segment_area(d, level) * v["length"]
        return math.pi * d**2 / 4.0 * level

    def level_of(content):
        if not lying:
            return content / (math.pi * d**2 / 4.0)
        if content >= volume(d):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the times need more liquid than the vessel holds. No result is returned.",
                hint="Take a larger vessel or shorter times.",
            )
        low, high = 0.0, d
        for _ in range(200):
            middle = 0.5 * (low + high)
            if volume(middle) < content:
                low = middle
            else:
                high = middle
        return 0.5 * (low + high)

    levels = [start]
    for time in (v["response_time"], v["control_time"], v["response_time"]):
        levels.append(max(levels[-1] + gap, level_of(volume(levels[-1]) + flow * time)))
    held = [volume(x) for x in levels]
    normal = 0.5 * (levels[1] + levels[2])
    if lying and levels[3] >= d:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the highest level is above the top of the vessel. No result is returned.",
            hint="Take a larger vessel or shorter times.",
        )
    out = {
        "low_alarm_level": levels[1] * 1000.0,
        "normal_level": normal * 1000.0,
        "high_alarm_level": levels[2] * 1000.0,
        "high_trip_level": levels[3] * 1000.0,
        "low_response": (held[1] - held[0]) / flow,
        "control_range_time": (held[2] - held[1]) / flow,
        "high_response": (held[3] - held[2]) / flow,
        "normal_volume": volume(normal),
    }
    if lying:
        out["highest_filling"] = levels[3] / d
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Liquid level settings of a separator or drum",
        version="1.0.0",
        summary=(
            "Heights of the low alarm, normal level, high alarm and high trip above the bottom of a vessel, from "
            "the time that each step must give and the least distance between two instruments."
        ),
        keywords=(
            "level settings separator",
            "high high liquid level",
            "low low liquid level",
            "level alarm setpoint",
            "operator response time",
            "level instrument spacing",
            "液位设定",
            "高高液位",
            "低低液位",
            "报警液位",
            "联锁液位",
            "液位间隔",
        ),
        inputs=(
            Param(
                "orientation",
                "How the vessel stands.",
                kind="choice",
                choices=("vertical", "horizontal"),
                required=False,
                default="vertical",
                default_reason="upright vessel",
            ),
            positive("diameter", "Inside diameter of the vessel.", "mm", "D"),
            positive(
                "length",
                "Length between the head seams of a horizontal vessel; the heads are left out.",
                "m",
                "L",
                required=False,
            ),
            positive("liquid_flow", "Largest liquid flow that can fill or empty the vessel, in m³/h.", "m**3/h", "Q_l"),
            positive(
                "low_trip_level",
                "Height of the low trip above the bottom, at which the outlet closes.",
                "mm",
                "h_1",
                required=False,
                default=300,
                default_reason="one foot, rounded",
            ),
            positive(
                "response_time",
                "Time from an alarm to the trip, for the operator to act.",
                "min",
                "t_r",
                required=False,
                default=5,
                default_reason="lower end of the 5 to 10 min that the source names for hold-up and surge",
            ),
            positive(
                "control_time",
                "Time to fill the range between the two alarms.",
                "min",
                "t_c",
                required=False,
                default=5,
                default_reason="lower end of the 5 to 10 min that the source names for hold-up and surge",
            ),
            positive(
                "least_gap",
                "Least distance between two levels, for the instruments.",
                "mm",
                "s_g",
                required=False,
                default=300,
                default_reason="12 in in the source, rounded",
            ),
        ),
        outputs=(
            Output("low_alarm_level", "Height of the low alarm.", "mm", "h_2"),
            Output("normal_level", "Height of the normal level, in the middle between the alarms.", "mm", "h_n"),
            Output("high_alarm_level", "Height of the high alarm.", "mm", "h_3"),
            Output("high_trip_level", "Height of the high trip.", "mm", "h_4"),
            Output("low_response", "Time from the low alarm to the low trip.", "min", "t_2"),
            Output("control_range_time", "Time between the two alarms.", "min", "t_3"),
            Output("high_response", "Time from the high alarm to the high trip.", "min", "t_4"),
            Output("normal_volume", "Liquid at the normal level, without the heads.", "m**3", "V_n"),
            Output("highest_filling", "High trip over the diameter of a horizontal vessel.", "1", "x_h"),
        ),
        formulas=(
            "V(h) = π·D²·h/4 (vertical), S(h)·L (horizontal)",
            "h_2 = max(h_1 + s_g, h[V(h_1) + Q_l·t_r])",
            "h_3 = max(h_2 + s_g, h[V(h_2) + Q_l·t_c])",
            "h_4 = max(h_3 + s_g, h[V(h_3) + Q_l·t_r])",
            "h_n = (h_2 + h_3)/2, V_n = V(h_n)",
            "t_2 = [V(h_2) − V(h_1)]/Q_l, t_3 = [V(h_3) − V(h_2)]/Q_l, t_4 = [V(h_4) − V(h_3)]/Q_l",
            "x_h = h_4/D",
        ),
        assumptions=(
            ("The full flow enters while the outlet is shut, or leaves while the inlet is shut."),
            ("The volume of the heads is left out, which is on the safe side for the times."),
        ),
        limitations=(
            ("The times are choices, not a rule of the source: plants differ, so enter the rule of your own."),
            (
                "The highest level must stay below the inlet nozzle and leave room for the gas, see "
                "mechanical/S-2002 and S-2101."
            ),
        ),
        sources=(
            VERTICAL_HEIGHTS,
            MECHANICS,
        ),
        related=(
            "mechanical/S-1106",
            "mechanical/S-2002",
            "mechanical/S-1103",
        ),
        formula=_formula,
    )
)
