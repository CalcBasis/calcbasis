"""mechanical/K-8001 — loads on the slewing ring of a crane."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-8001"


def _formula(v, ctx):
    radius, load = v["radius"], v["load_mass"]
    fixed = v["upper_mass"] + v["boom_mass"] + v["counterweight"]
    static = (
        v["upper_mass"] * v["upper_center"]
        + v["boom_mass"] * v["boom_center"]
        - v["counterweight"] * v["counterweight_radius"]
    )
    wind = v["wind_force"] * v["wind_height"]
    pull = v["load_side_force"] * v["head_height"]
    empty_axial = fixed * GRAVITY
    empty = static * GRAVITY
    work = GRAVITY * (static + v["dynamic_factor"] * load * radius)
    working = math.copysign(abs(work) + wind + pull, work)
    test = GRAVITY * (static + v["test_factor"] * load * radius)
    axial = empty_axial + v["dynamic_factor"] * load * GRAVITY
    return {
        "axial_load": axial,
        "tilting_moment": working,
        "radial_load": v["wind_force"] + v["load_side_force"],
        "eccentricity": abs(working) / axial,
        "empty_axial": empty_axial,
        "empty_moment": empty,
        "test_axial": empty_axial + v["test_factor"] * load * GRAVITY,
        "test_moment": test,
        "largest_moment": max(abs(working), abs(empty), abs(test)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Crane slewing ring: axial load and tilting moment",
        version="1.0.0",
        summary="Axial load, tilting moment and radial load on the slewing ring of a crane at work, without load and in the load test.",
        keywords=(
            "slewing ring load crane",
            "slew bearing tilting moment",
            "crane turntable axial load",
            "slewing bearing load case",
            "回转支承 载荷",
            "回转支承 倾覆力矩 轴向力",
            "起重机 转盘 受力",
        ),
        inputs=(
            positive("load_mass", "Mass of load, hook block and slings.", "t", "m_Q"),
            positive("radius", "Radius of the load from the slew axis.", "m", "R"),
            Param(
                "dynamic_factor",
                "Dynamic factor of the load.",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
            ),
            Param(
                "test_factor",
                "Load in the test over the rated load, from your crane code.",
                symbol="k_t",
                hard_min=1.0,
            ),
            positive("boom_mass", "Mass of the boom.", "t", "m_b"),
            positive("boom_center", "Center of the boom from the slew axis, at this radius.", "m", "x_b"),
            optional_zero("counterweight", "Mass of the counterweight.", "t", "m_c", "none"),
            optional_zero(
                "counterweight_radius", "Center of the counterweight behind the slew axis.", "m", "x_c", "not used"
            ),
            optional_zero("upper_mass", "Mass of the other parts that turn.", "t", "m_u", "not counted"),
            Param(
                "upper_center",
                "Center of these parts from the slew axis. Positive toward the load.",
                unit="m",
                symbol="x_u",
                default=0.0,
                default_reason="on the axis",
            ),
            optional_zero("wind_force", "Wind force on the turning part.", "kN", "W", "no wind"),
            optional_zero("wind_height", "Height of the wind force above the ring.", "m", "h_W", "at the ring"),
            optional_zero(
                "load_side_force",
                "Horizontal pull of the load at the head of the boom.",
                "kN",
                "F_h",
                "the load hangs straight",
            ),
            optional_zero("head_height", "Height of the head of the boom above the ring.", "m", "h_t", "at the ring"),
        ),
        outputs=(
            Output("axial_load", "Axial load at work.", "kN", "V"),
            Output("tilting_moment", "Tilting moment at work. Negative: toward the counterweight.", "kN*m", "M"),
            Output("radial_load", "Radial load at work, without the force of the pinion.", "kN", "H"),
            Output("eccentricity", "Tilting moment over axial load, without sign.", "m", "e"),
            Output("empty_axial", "Axial load without load.", "kN", "V_0"),
            Output("empty_moment", "Tilting moment without load and wind.", "kN*m", "M_0"),
            Output("test_axial", "Axial load in the test.", "kN", "V_t"),
            Output("test_moment", "Tilting moment in the test, without wind.", "kN*m", "M_te"),
            Output("largest_moment", "Largest moment of the three cases, without sign.", "kN*m", "M_max"),
        ),
        formulas=(
            "S = m_u·x_u + m_b·x_b − m_c·x_c",
            "V_0 = (m_u + m_b + m_c)·g, M_0 = S·g",
            "V = V_0 + φ·m_Q·g, M_s = g·(S + φ·m_Q·R), |M| = |M_s| + W·h_W + F_h·h_t",
            "H = W + F_h, e = |M|/V",
            "V_t = V_0 + k_t·m_Q·g, M_te = g·(S + k_t·m_Q·R)",
            "M_max = max(|M|, |M_0|, |M_te|)",
        ),
        assumptions=(
            "Wind and side pull act in the direction that makes the moment at work larger.",
            "All heights and distances count from the middle of the ring.",
        ),
        limitations=(
            "The choice of the ring needs the curves of its maker and the service factor of the crane.",
            "The force of the pinion on the gear adds to the radial load.",
            "Check the bolts for tension from the moment: use the page for bolt circles.",
        ),
        sources=(STATICS,),
        related=("mechanical/B-35", "mechanical/M-3120", "mechanical/K-4301", "mechanical/K-5108"),
        formula=_formula,
    )
)
