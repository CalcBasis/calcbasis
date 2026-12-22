"""mechanical/S-5012 — agitation intensity on the scale from 1 to 10."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, register

from ._common import AGITATION_SCALE, MECHANICS, positive

CALC_ID = "mechanical/S-5012"

FEET_PER_MINUTE = 0.3048 / 60.0


def _formula(v, ctx):
    if v["speed"] is None and v["wanted_scale"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give speed or wanted_scale.",
            hint="With the speed you get the level, with the level the speed.",
        )
    d, tank = v["impeller_diameter"] / 1000.0, v["tank_diameter"] / 1000.0
    # bulk velocity for one revolution per second
    unit = v["flow_number"] * d**3 / (math.pi * tank**2 / 4.0)
    step = 6.0 * FEET_PER_MINUTE
    out = {}
    if v["wanted_scale"] is not None:
        out["needed_speed"] = v["wanted_scale"] * step / unit * 60.0
    n = v["speed"] if v["speed"] is not None else out["needed_speed"]
    velocity = unit * n / 60.0
    scale = velocity / step
    out |= {
        "scale": scale,
        "bulk_velocity": velocity * 60.0,
        "pumping_rate": v["flow_number"] * n * 60.0 * d**3,
        "speed_per_level": step / unit * 60.0,
    }
    if scale < 1.0 - 1e-9:
        ctx.warn("too_mild", "Below level 1 part of the liquid may stand still.")
    elif scale > 10.0 + 1e-9:
        ctx.warn("beyond_scale", "Above level 10 the agitation is stronger than is practical.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Agitation intensity on the scale from 1 to 10",
        version="1.0.0",
        summary=(
            "Intensity of agitation on the industrial scale from 1 (just in motion) to 10 (as strong as "
            "practical), from the mean liquid velocity that the impeller gives. Also the speed for a wanted "
            "level."
        ),
        keywords=(
            "scale of agitation",
            "agitation intensity",
            "ChemScale",
            "mild medium violent agitation",
            "bulk fluid velocity agitator",
            "agitator speed for intensity",
            "搅拌强度",
            "搅拌等级",
            "搅拌强度分级",
            "主体流速",
            "搅拌转速",
        ),
        inputs=(
            positive("flow_number", "Flow number of the impeller, see mechanical/S-5004.", "1", "N_Q"),
            positive("impeller_diameter", "Diameter of the impeller.", "mm", "D"),
            positive("tank_diameter", "Inside diameter of the tank.", "mm", "T_k"),
            positive("speed", "Speed of the impeller. Give this, wanted_scale or both.", "rpm", "N", required=False),
            positive("wanted_scale", "Level wanted, 1 to 10.", "1", "S_g", required=False, hard_max=10.0),
        ),
        checks=(
            Check(
                "impeller_fits",
                "hard",
                "The impeller must be smaller than the tank",
                lambda v: v["impeller_diameter"] < v["tank_diameter"],
                hint="Check whether the two diameters were swapped.",
            ),
        ),
        outputs=(
            Output("scale", "Level on the scale.", "1", "S_a"),
            Output("bulk_velocity", "Pumping rate over the cross-section of the tank.", "m/min", "v_b"),
            Output("pumping_rate", "Flow through the impeller.", "m**3/h", "Q"),
            Output("needed_speed", "Speed for the wanted level.", "rpm", "N_g"),
            Output("speed_per_level", "Speed that adds one level.", "rpm", "N_1"),
        ),
        formulas=(
            "Q = N_Q·N·D³, v_b = 4·Q/(π·T_k²), N = N_g if no speed is given",
            "S_a = v_b/(6 ft/min) = v_b/(1.8288 m/min)",
            "N_1 = 6 ft/min·π·T_k²/(4·N_Q·D³), N_g = S_g·N_1",
        ),
        assumptions=(
            ("One impeller in turbulent flow; the liquid is about as deep as the tank is wide."),
            ("Levels 1 to 2 are mild, 3 to 6 medium, 7 to 10 violent."),
        ),
        limitations=(
            (
                "The scale is for blending and motion of liquids. Suspending solids or dispersing gas needs its "
                "own check, for example mechanical/S-5006."
            ),
            ("In thick liquids the flow number falls; take the value for the Reynolds number."),
        ),
        sources=(
            AGITATION_SCALE,
            MECHANICS,
        ),
        related=(
            "mechanical/S-5004",
            "mechanical/S-5005",
            "mechanical/S-5001",
        ),
        formula=_formula,
    )
)
