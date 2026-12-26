"""mechanical/N-4201 — pressurisation air of stairs and lobbies."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_51251, GB_55036, missing, scope_error

CALC_ID = "mechanical/N-4201"


SPEED = {"stair_and_lobby": 0.7, "stair_alone": 1.0, "lobby_and_stair": 0.7, "fire_lift_lobby": 1.0}  # clause 3.4.6
PRESSURE = {0.7: 6.0, 1.0: 12.0}  # Pa, clause 3.4.7


def _formula(v, ctx):
    system, floors, wide, high = v["system"], v["floors"], v["door_width"], v["door_height"]
    stair, tall, below = system.startswith("stair"), v["stair_height"], v["underground"] == "yes"
    if system == "lobby_alone":
        if v["stair_door_area"] is None or v["lobby_door_area"] is None:
            raise missing(
                CALC_ID, "a lobby alone needs the areas of its doors.", "Give stair_door_area and lobby_door_area."
            )
        speed = 0.6 * (v["stair_door_area"] / v["lobby_door_area"] + 1.0)
    else:
        speed = SPEED[system]
    opened = 3
    if stair:
        if below:
            opened = 1
        elif tall is None:
            raise missing(CALC_ID, "the height of the stair is missing.", "It sets how many doors stand open.")
        elif tall < 24.0:
            opened = 2
    opened = min(opened, int(floors))
    closed = int(floors) - opened
    doors = v["doors_per_floor"]
    gaps = v["gap"] / 1000.0 * (2.0 * wide + (3.0 if v["leaves"] == "two" else 2.0) * high)
    out = {}
    through = 3600.0 * doors * wide * high * speed * opened
    if stair:
        leak = 3600.0 * 0.827 * gaps * math.sqrt(PRESSURE[speed]) * 1.25 * doors * closed
        out["gap_area"] = gaps
    else:
        if v["damper_area"] is None:
            raise missing(CALC_ID, "the area of the supply dampers is missing.", "Give damper_area of one floor.")
        leak = 3600.0 * 0.083 * v["damper_area"] * closed
    flow = through + leak
    if v["table_flow"] is not None:
        flow = max(flow, v["table_flow"])
    elif not below and tall is not None and tall > 24.0:
        ctx.warn(
            "compare_with_table",
            "Above 24 m compare the result with table 3.4.2 of the standard and use the "
            "larger flow; enter it as table_flow.",
        )
    if v["direct_supply"] == "yes":
        if not stair:
            raise scope_error(CALC_ID, "direct supply is for stairs only.", "Set direct_supply to no.")
        if tall is not None and tall > 50.0:
            ctx.warn("direct_supply_too_high", "Direct supply is for buildings up to 50 m (clause 3.3.3).")
        flow *= 1.2
    if tall is not None and tall > 100.0:
        ctx.warn("divide_stair", "Above 100 m the stair has to be divided into parts with separate systems.")
    return {
        "supply_flow": flow,
        "door_flow": through,
        "leakage_flow": leak,
        "door_speed": speed,
        "open_floors": opened,
        "leaking_floors": closed,
        "fan_flow": 1.2 * flow,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressurisation air of escape stairs and lobbies (GB 51251)",
        version="1.0.0",
        summary=(
            "Outdoor air that keeps smoke out of an escape stair or its lobby after clauses 3.4.5 to 3.4.8 of GB "
            "51251: air through the open doors, leaks of the closed doors and dampers, and the flow of the fan."
        ),
        keywords=(
            "stair pressurization",
            "pressurized lobby",
            "smokeproof stair supply air",
            "fire lift lobby pressurisation",
            "加压送风量",
            "楼梯间加压送风",
            "前室加压送风",
            "合用前室",
            "门洞风速",
            "送风阀漏风量",
        ),
        inputs=(
            Param(
                "system",
                "What is supplied: stair_and_lobby (stair, lobby supplied as well), stair_alone (stair, lobby with one door not supplied), lobby_and_stair (lobby, stair supplied as well), fire_lift_lobby, or lobby_alone (lobby, stair with windows).",
                kind="choice",
                choices=("stair_and_lobby", "stair_alone", "lobby_and_stair", "fire_lift_lobby", "lobby_alone"),
                default="stair_and_lobby",
                default_reason="both supplied",
            ),
            Param(
                "door_width",
                "Width of the door opening.",
                unit="m",
                symbol="B_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "door_height",
                "Height of the door opening.",
                unit="m",
                symbol="H_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "leaves",
                "Leaves of the door.",
                kind="choice",
                choices=("one", "two"),
                default="one",
                default_reason="single door",
            ),
            Param(
                "doors_per_floor",
                "Doors of this kind on each floor.",
                symbol="n_d",
                hard_min=1.0,
                hard_max=20.0,
                whole=True,
                default=1.0,
                default_reason="one door",
            ),
            Param("floors", "Floors served by the system.", symbol="n_f", hard_min=1.0, hard_max=200.0, whole=True),
            Param(
                "stair_height",
                "Height of the stair above ground; needed for a stair above ground.",
                unit="m",
                symbol="H_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "underground",
                "Whether the stair lies below ground.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="stair above ground",
            ),
            Param(
                "gap",
                "Width of the gaps around closed doors.",
                unit="mm",
                symbol="δ_g",
                hard_min=0.0,
                hard_max=20.0,
                soft_min=2.0,
                soft_max=4.0,
                range_reason="2 to 4 mm in the standard",
                default=4.0,
                default_reason="upper value of the standard",
            ),
            Param(
                "damper_area",
                "Area of the supply damper of one floor, for lobbies.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "stair_door_area",
                "Area of all doors from the lobby to the stair, for a lobby alone.",
                unit="m**2",
                symbol="A_l",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "lobby_door_area",
                "Area of all doors from the corridor to the lobby, for a lobby alone.",
                unit="m**2",
                symbol="A_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "table_flow",
                "Flow of table 3.4.2 of the standard for this height, for systems above 24 m.",
                unit="m**3/h",
                symbol="V_t",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "direct_supply",
                "Whether the stair is supplied directly, without a shaft and several outlets.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="supply through a shaft",
            ),
        ),
        outputs=(
            Output("supply_flow", "Calculated flow.", "m**3/h", "L"),
            Output("door_flow", "Air through the open doors.", "m**3/h", "L_1"),
            Output("leakage_flow", "Air through closed doors or dampers.", "m**3/h", "L_2"),
            Output("door_speed", "Speed of the air in the open doors.", "m/s", "v"),
            Output("open_floors", "Floors with open doors.", "1", "N_1"),
            Output("leaking_floors", "Floors with closed doors or dampers.", "1", "N_2"),
            Output("gap_area", "Area of the gaps of one door.", "m**2", "A_s"),
            Output("fan_flow", "Least flow of the fan.", "m**3/h", "L_f"),
        ),
        formulas=(
            "L = max(L_1 + L_2, V_t), times 1.2 with direct supply",
            "L_1 = 3600·n_d·B_d·H_d·v·N_1",
            "L_2 = 3600·0.827·A_s·Δp^(1/2)·1.25·n_d·N_2 for stairs, 3600·0.083·A_f·N_2 for lobbies",
            (
                "v = 0.7 m/s with stair and lobby supplied, 1.0 m/s for a stair alone and a fire lift lobby, "
                "0.6·(A_l/A_g + 1) for a lobby alone"
            ),
            "N_1 = 3; for stairs 2 below 24 m and 1 below ground",
            "N_2 = n_f − N_1",
            "A_s = δ_g·(2·B_d + 2·H_d), plus δ_g·H_d for two leaves",
            "L_f = 1.2·L",
        ),
        assumptions=(
            "The mean pressure Δp at the closed doors is 6 Pa at 0.7 m/s and 12 Pa at 1.0 m/s.",
            "All floors have the same doors.",
        ),
        limitations=(
            "Above 24 m the standard asks for the larger of this result and its tables 3.4.2-1 to 3.4.2-4.",
            (
                "The pressure must be 40 to 50 Pa in stairs and 25 to 30 Pa in lobbies, and people must still be able "
                "to open the doors: see mechanical/N-4203."
            ),
            "Stairs above 100 m are divided into parts with a system for each.",
            "For the lobby of a residential stair count the area of one door only.",
        ),
        sources=(
            GB_51251,
            GB_55036,
        ),
        related=(
            "mechanical/N-4203",
            "mechanical/N-4108",
        ),
        formula=_formula,
    )
)
