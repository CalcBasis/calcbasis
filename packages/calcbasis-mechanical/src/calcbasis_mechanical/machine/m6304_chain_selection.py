"""mechanical/M-6304 — selection of a roller chain by ISO 10823."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._chain_drive import AUTODESK, ISO_10823, teeth
from ._drive import centre_distance, check_apart, exactly_one, positive, whole
from ._strength import need, optional

CALC_ID = "mechanical/M-6304"
APPLICATION = {
    ("smooth", "smooth"): 1.0,
    ("smooth", "slight"): 1.1,
    ("smooth", "moderate"): 1.3,
    ("moderate", "smooth"): 1.4,
    ("moderate", "slight"): 1.5,
    ("moderate", "moderate"): 1.7,
    ("heavy", "smooth"): 1.8,
    ("heavy", "slight"): 1.9,
    ("heavy", "moderate"): 2.1,
}
STRANDS = {"simplex": 1.0, "duplex": 1.7, "triplex": 2.5}


def _formula(v, ctx):
    first = whole(CALC_ID, v["driver_teeth"], "driver_teeth", 9)
    second = whole(CALC_ID, v["driven_teeth"], "driven_teeth", 9)
    speed, small = v["driver_speed"], min(first, second)
    given = exactly_one(CALC_ID, v, "power", "torque")
    power = v["power"] if given == "power" else v["torque"] * speed / 9550.0
    application = APPLICATION[v["driven_machine"], v["driver_machine"]]
    tooth = (v["chart_teeth"] / small) ** 1.08
    corrected = power * application * tooth
    ratio = second / first
    out = {
        "corrected_power": corrected,
        "chart_power": corrected / STRANDS[v["strands"]],
        "application_factor": application,
        "tooth_factor": tooth,
        "speed_ratio": ratio,
        "driven_speed": speed / ratio,
        "small_speed": speed * first / small,
        "power_result": power,
    }
    if v["chart_rating"] is not None:
        out["utilization"] = out["chart_power"] / v["chart_rating"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn(
                "chain_too_small", "The chain is rated below the chart power. Take a larger pitch or more strands."
            )
    pitch = v["pitch"]
    if pitch is not None:
        out["chain_speed"] = speed * first * pitch / 6e4
        if out["chain_speed"] > 0.0:
            out["chain_force"] = power / out["chain_speed"]
    if v["centre_distance"] is not None:
        need(CALC_ID, v, "the chain length", "pitch")
        circles = sorted(pitch * z / math.pi for z in (first, second))
        check_apart(CALC_ID, *circles, v["centre_distance"])
        wish = v["centre_distance"] / pitch
        exact = 2.0 * wish + (first + second) / 2.0 + ((second - first) / (2.0 * math.pi)) ** 2 / wish
        links = 2 * math.ceil(exact / 2.0 - 1e-9)
        out |= {
            "links_exact": exact,
            "links": float(links),
            "centre_distance_result": centre_distance(CALC_ID, *circles, links * pitch),
        }
    if small < 17:
        ctx.warn("few_teeth", "Good practice is at least 17 teeth; the chain runs less evenly and wears faster.")
    if max(first, second) > 114:
        ctx.warn("many_teeth", "Good practice is at most 114 teeth; a worn chain climbs the teeth of a larger wheel.")
    if v["driven_machine"] == "heavy" and small < 25:
        ctx.warn("impulse_load", "Under impulse loads the small wheel should have at least 25 hardened teeth.")
    if not 1.0 / 3.0 - 1e-9 <= ratio <= 3.0 + 1e-9:
        ctx.warn("ratio_outside", "The charts hold for ratios from 1:3 to 3:1. Ask the chain maker or use two stages.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Roller chain selection (ISO 10823)",
        version="1.0.0",
        summary="Corrected power for choosing a roller chain from the capacity chart of its maker, with the factors for shocks and "
        "for the teeth of the small wheel, and then speed, number of links and centre distance of the chain drive.",
        keywords=(
            "ISO 10823",
            "roller chain selection",
            "chain drive design",
            "chain application factor",
            "corrected power chain",
            "duplex chain rating",
            "choose chain size",
            "滚子链选型",
            "链传动设计计算",
            "链条工况系数",
            "小链轮齿数系数",
            "双排链",
            "GB/T 18150",
        ),
        inputs=(
            optional("power", "Power at the driving wheel. Give this or torque.", "kW", "P"),
            optional("torque", "Torque at the driving wheel.", "N*m", "M"),
            positive("driver_speed", "Speed of the driving wheel.", "rpm", "n_1"),
            teeth("driver_teeth", "Teeth of the driving wheel.", "z_1"),
            teeth("driven_teeth", "Teeth of the driven wheel.", "z_2"),
            Param(
                "driver_machine",
                "smooth: electric motor, turbine, engine with hydraulic coupling; slight: engine with six or more cylinders and "
                "mechanical coupling, motor started more than twice a day; moderate: engine with fewer than six cylinders.",
                kind="choice",
                choices=("smooth", "slight", "moderate"),
                default="smooth",
                default_reason="electric motor",
            ),
            Param(
                "driven_machine",
                "smooth: centrifugal pumps, fans, evenly loaded conveyors, mixers for liquids; moderate: pumps with three or more "
                "cylinders, concrete mixers, unevenly loaded conveyors; heavy: excavators, mills, presses, shears, pumps with one or "
                "two cylinders, drilling rigs.",
                kind="choice",
                choices=("smooth", "moderate", "heavy"),
            ),
            Param(
                "strands",
                "Number of strands of the chain.",
                kind="choice",
                choices=("simplex", "duplex", "triplex"),
                default="simplex",
                default_reason="single strand",
            ),
            Param(
                "chart_teeth",
                "Teeth of the small wheel for which the capacity chart is drawn: 19 in ISO 10823:2004, 25 in the edition of 1996.",
                symbol="z_c",
                default=19.0,
                default_reason="ISO 10823:2004",
                hard_min=9.0,
                hard_max=40.0,
            ),
            optional(
                "chart_rating",
                "Power that the chart of the maker allows for one strand at the speed of the small wheel.",
                "kW",
                "P_R",
            ),
            optional("pitch", "Pitch of the chosen chain.", "mm", "p"),
            optional("centre_distance", "Wanted centre distance.", "mm", "a_0"),
        ),
        outputs=(
            Output("corrected_power", "Corrected power.", "kW", "P_c"),
            Output("chart_power", "Power to look up in the chart of a single strand.", "kW", "P_1"),
            Output("application_factor", "Factor for shocks.", "1", "f_1"),
            Output("tooth_factor", "Factor for the teeth of the small wheel.", "1", "f_2"),
            Output("utilization", "Chart power over rating of the chain.", "1", "u"),
            Output("speed_ratio", "Speed ratio.", "1", "i"),
            Output("driven_speed", "Speed of the driven wheel.", "rpm", "n_2"),
            Output("small_speed", "Speed of the small wheel, for the chart.", "rpm", "n_s"),
            Output("power_result", "Power without factors.", "kW", "P_0"),
            Output("chain_speed", "Speed of the chain.", "m/s", "v"),
            Output("chain_force", "Pull of the chain without factors.", "kN", "F"),
            Output("links_exact", "Links before rounding.", "1", "X_0"),
            Output("links", "Links, rounded up to an even number.", "1", "X"),
            Output("centre_distance_result", "Largest centre distance with these links.", "mm", "a"),
        ),
        formulas=(
            "P_0 = M·n_1/9550, i = n_1/n_2 = z_2/z_1",
            "P_c = P_0·f_1·f_2, P_1 = P_c/m (m = 1, 1.7, 2.5 for one, two, three strands)",
            "f_1 = 1.0 to 2.1 from both machines; f_2 = (z_c/z_s)^1.08, z_s = min(z_1, z_2)",
            "u = P_1/P_R",
            "v = n_1·z_1·p/60000, F = P_0/v",
            "X_0 = 2·a_0/p + (z_1 + z_2)/2 + [(z_2 − z_1)/(2·π)]²·p/a_0",
            "a: X·p = length of the chain line around circles with the circumference z·p",
        ),
        assumptions=(
            "Two wheels on parallel horizontal shafts, in line, with a clean and well oiled chain between −5 °C and +70 °C.",
            "The chart stands for about 15 000 hours with 120 links.",
            "The factor for the teeth is the power law of the Autodesk help; the standard gives it as a graph.",
        ),
        limitations=(
            "The rating of the chain has to come from its maker or from mechanical/M-6305.",
            "At high speed the small wheel should have at least 25 hardened teeth.",
            "The edition of 1996 counts 1.75 instead of 1.7 for a duplex chain of type B.",
            "The oil supply is chosen with mechanical/M-6309.",
        ),
        sources=(ISO_10823, AUTODESK),
        related=("mechanical/M-6305", "mechanical/M-6309", "mechanical/M-6303", "mechanical/M-6307"),
        formula=_formula,
    )
)
