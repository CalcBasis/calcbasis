"""mechanical/N-1203 — carbon dioxide and fresh air."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import missing, own, scope_error

CALC_ID = "mechanical/N-1203"


def _formula(v, ctx):
    source = v["persons"] * v["generation"] / 1000.0  # m³/h
    outdoor, limit, flow = v["outdoor_level"] * 1e-6, v["limit"], v["fresh_air"]
    out = {}
    if limit is not None:
        limit *= 1e-6
        if limit <= outdoor:
            raise scope_error(CALC_ID, "the limit is not above the concentration outdoors.", "Raise the limit.")
        out["needed_flow"] = source / (limit - outdoor)
        out["needed_per_person"] = out["needed_flow"] / v["persons"]
    elif flow is None:
        raise missing(CALC_ID, "neither a limit nor a flow is given.", "Give limit or fresh_air.")
    if flow is None:
        return out
    steady = outdoor + source / flow if flow > 0.0 else math.inf
    if flow > 0.0:
        if steady > 1.0:
            raise scope_error(CALC_ID, "the steady state would be more than pure carbon dioxide.", "Check the flow.")
        out["steady_level"] = steady * 1e6
        if limit is not None and steady > limit * (1.0 + 1e-9):
            ctx.warn("limit_exceeded", "In the long run the concentration passes the limit.")
    volume, time = v["volume"], v["duration"]
    if volume is None:
        if time is not None or flow == 0.0:
            raise missing(CALC_ID, "the rise with time needs the volume.", "Give volume.")
        return out
    start = outdoor if v["start_level"] is None else v["start_level"] * 1e-6
    rate = flow / volume  # 1/h
    if flow > 0.0:
        out["time_constant"] = 60.0 / rate
    if time is not None:
        hours = time / 60.0
        level = steady + (start - steady) * math.exp(-rate * hours) if flow > 0.0 else start + source * hours / volume
        if level > 1.0:
            raise scope_error(CALC_ID, "the room would hold only carbon dioxide.", "Check time and volume.")
        out["level"] = level * 1e6
    if limit is not None and start < limit < steady:
        hours = (
            math.log((steady - start) / (steady - limit)) / rate if flow > 0.0 else (limit - start) * volume / source
        )
        out["time_to_limit"] = 60.0 * hours
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Carbon dioxide in a room: fresh air, steady level and rise with time",
        version="1.0.1",
        summary=(
            "Fresh air that keeps the carbon dioxide of the persons in a room below a limit, the steady "
            "concentration at a given flow of fresh air, and how the concentration rises during a meeting or a "
            "lesson."
        ),
        keywords=(
            "CO2 concentration classroom",
            "carbon dioxide ventilation rate",
            "indoor air quality ppm",
            "demand controlled ventilation",
            "CO2 rise in a meeting room",
            "二氧化碳浓度",
            "室内CO2",
            "新风量反算",
            "教室二氧化碳",
            "需求控制通风",
        ),
        inputs=(
            Param("persons", "Number of persons.", symbol="n_p", hard_min=1.0, whole=True),
            Param(
                "generation",
                "Carbon dioxide that one person breathes out. It grows with activity and body size.",
                unit="L/h",
                symbol="g_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outdoor_level",
                "Concentration outdoors, as volume share (420 ppm = 0.00042).",
                unit="ppm",
                symbol="c_o",
                hard_min=0.0,
                hard_max=100000.0,
                soft_min=350.0,
                soft_max=700.0,
                range_reason="usual outdoor air",
            ),
            Param(
                "limit",
                "Highest concentration wanted.",
                unit="ppm",
                symbol="c_l",
                hard_min=0.0,
                hard_max=100000.0,
                required=False,
            ),
            Param(
                "fresh_air",
                "Fresh air of the room, with leaks.",
                unit="m**3/h",
                symbol="L_f",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "volume",
                "Volume of air in the room, for the rise with time.",
                unit="m**3",
                symbol="V_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "start_level",
                "Concentration when the persons enter; that outdoors if left out.",
                unit="ppm",
                symbol="c_s",
                hard_min=0.0,
                hard_max=100000.0,
                required=False,
            ),
            Param(
                "duration", "Time since the persons entered.", unit="min", symbol="t_d", hard_min=0.0, required=False
            ),
        ),
        outputs=(
            Output("needed_flow", "Fresh air that keeps the limit for any length of stay.", "m**3/h", "L_n"),
            Output("needed_per_person", "The same per person.", "m**3/h", "v_n"),
            Output("steady_level", "Concentration after a long time.", "ppm", "c_e"),
            Output("time_constant", "Time in which 63 % of the change has passed.", "min", "t_c"),
            Output("level", "Concentration after the given time.", "ppm", "c_t"),
            Output("time_to_limit", "Time until the limit is reached.", "min", "t_l"),
        ),
        formulas=(
            "G = n_p·g_c",
            "L_n = G/(c_l − c_o), v_n = L_n/n_p",
            "c_e = c_o + G/L_f",
            "t_c = V_r/L_f",
            "c_t = c_e + (c_s − c_e)·exp(−t_d/t_c)",
            "c_t = c_s + G·t_d/V_r (L_f = 0)",
            "t_l = t_c·ln[(c_e − c_s)/(c_e − c_l)]",
        ),
        assumptions=(
            "The air in the room is fully mixed.",
            "The number of persons and the flow stay the same.",
        ),
        limitations=(
            (
                "Carbon dioxide shows how much air a person shares with others. It says nothing of dust, fumes of "
                "materials or infection by itself."
            ),
            "Behind doors and in corners the level can be higher than the mean.",
            "The breath of a person is an input: take it from the standard that sets your limit.",
            "The concentrations and times need fresh_air, 0 for a closed room. With a limit alone only the needed flow is given.",
        ),
        sources=(own("Balance of carbon dioxide", "Conservation of volume of carbon dioxide in a mixed room."),),
        related=(
            "mechanical/N-1201",
            "mechanical/N-1204",
        ),
        formula=_formula,
    )
)
