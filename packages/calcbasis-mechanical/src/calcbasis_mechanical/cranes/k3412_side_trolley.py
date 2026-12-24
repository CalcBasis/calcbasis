"""mechanical/K-3412 — trolley beside a single girder."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3412"


def _formula(v, ctx):
    load = v["load_factor"] * v["load_mass"] * GRAVITY
    own = v["trolley_mass"] * GRAVITY
    weight = load + own
    tilt = load * v["hook_offset"] + own * v["trolley_offset"]
    if tilt < -1e-9 * weight:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the trolley leans toward the girder, so the rollers do not hold it.",
            hint="Offsets are positive on the side of the hook. Check the center of the trolley.",
        )
    tilt = max(0.0, tilt)
    pair = tilt / v["roller_distance"]
    main = weight + (pair if v["type"] == "vertical" else 0.0)
    return {
        "weight": weight,
        "tilting_moment": tilt,
        "main_force": main,
        "wheel_load": main / v["wheels"],
        "holding_force": pair,
        "roller_load": pair / v["rollers"],
        "girder_torque": tilt + weight * v["rail_offset"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Trolley beside a single crane girder: wheel loads",
        version="1.0.0",
        summary="Loads of the main wheels and of the rollers that keep a trolley from tipping when it hangs beside a single box girder, and the torque on the girder.",
        keywords=(
            "single girder gantry side trolley",
            "anti tip roller load crane trolley",
            "cantilever trolley wheel load torsion",
            "单主梁 侧置小车 轮压",
            "反滚轮 水平轮 轮压",
            "单主梁门式起重机 主梁扭矩",
        ),
        inputs=(
            Param(
                "type",
                "Rollers that hold the trolley: a pair of side rollers above each other (horizontal), or rollers that press up below a second rail (vertical).",
                kind="choice",
                choices=("horizontal", "vertical"),
            ),
            positive("load_mass", "Mass of load and hook block.", "t", "m_Q"),
            Param(
                "load_factor",
                "Dynamic factor on the load.",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive("hook_offset", "Side distance from the main rail to the hook.", "m", "a_Q"),
            positive("trolley_mass", "Mass of the trolley.", "t", "m_T"),
            Param(
                "trolley_offset",
                "Side distance from the main rail to its center. Negative: on the side of the girder.",
                unit="m",
                symbol="a_T",
            ),
            positive(
                "roller_distance",
                "Distance of the holding pair: height between upper and lower side rollers, or side distance from main rail to upward rollers.",
                "m",
                "b",
            ),
            Param("wheels", "Number of main wheels.", symbol="n", hard_min=1.0, hard_max=32.0),
            Param("rollers", "Number of rollers in one line.", symbol="n_r", hard_min=1.0, hard_max=32.0),
            optional_zero(
                "rail_offset",
                "Side distance from the center of the girder to the main rail.",
                "m",
                "e",
                "rail above the center",
            ),
        ),
        outputs=(
            Output("weight", "Weight of load and trolley.", "kN", "G"),
            Output("tilting_moment", "Moment about the main rail.", "kN*m", "M_K"),
            Output("main_force", "Force on all main wheels.", "kN", "V"),
            Output("wheel_load", "Load of one main wheel.", "kN", "P"),
            Output("holding_force", "Force of one line of rollers.", "kN", "H"),
            Output("roller_load", "Load of one roller.", "kN", "P_r"),
            Output("girder_torque", "Torque on the girder about its center.", "kN*m", "T"),
        ),
        formulas=(
            "G = g·(φ·m_Q + m_T), M_K = g·(φ·m_Q·a_Q + m_T·a_T)",
            "H = M_K/b",
            "V = G with side rollers, V = G + H with upward rollers",
            "P = V/n, P_r = H/n_r",
            "T = M_K + G·e",
        ),
        assumptions=(
            "The center of load and trolley lies midway between the wheels along the rail, so all wheels of a line share evenly.",
            "The center of twist of the box girder lies on its middle line.",
        ),
        limitations=(
            "Starting, braking, wind and a load that swings sideways add to the roller loads.",
            "The rollers press on thin plates. Check the plates and the rail welds below them.",
            "Uplift of a trolley without a load is seldom a problem, but check it for a heavy counterweight.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-3011", "mechanical/K-3308", "mechanical/K-3405", "mechanical/K-3007"),
        formula=_formula,
    )
)
