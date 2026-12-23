"""mechanical/K-3305 — wheel loads of a bridge crane."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3305"


def _formula(v, ctx):
    span, approach = v["span"], v["hook_approach"]
    if approach > span / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: hook_approach is more than half of the span.",
            hint="Give the smallest distance from the hook to a rail.",
        )
    cab, place = v["extra_mass"], v["extra_distance"]
    if place > span:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the extra mass is outside of the span.", hint="Check extra_distance."
        )
    wheels = v["wheels_per_rail"]
    near_cab, far_cab = cab * (span - place) / span, cab * place / span
    heavy_cab, light_cab = max(near_cab, far_cab), min(near_cab, far_cab)
    half = v["bridge_mass"] / 2.0
    trolley, load = v["trolley_mass"], v["load_mass"]
    near = (span - approach) / span
    unit = GRAVITY / wheels
    top = (half + heavy_cab + (trolley + load) * near) * unit
    opposite = (half + light_cab + (trolley + load) * (1.0 - near)) * unit
    least = (half + light_cab + trolley * (1.0 - near)) * unit
    middle = (half + heavy_cab + (trolley + load) / 2.0) * unit
    return {
        "largest_load": top,
        "opposite_load": opposite,
        "least_load": least,
        "middle_load": middle,
        "rail_load": top * wheels,
        "mean_load": (2.0 * top + least) / 3.0,
        "total_weight": (v["bridge_mass"] + trolley + load + cab) * GRAVITY,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wheel loads of a bridge or gantry crane",
        version="1.0.0",
        summary="Largest and smallest static wheel load of a bridge crane from the masses of bridge, trolley, load and cab, with the trolley at the end of its travel.",
        keywords=(
            "crane wheel load calculation",
            "maximum wheel load overhead crane",
            "minimum wheel load",
            "hook approach wheel load",
            "end truck reaction",
            "起重机轮压计算",
            "最大轮压",
            "最小轮压",
        ),
        inputs=(
            positive("span", "Span of the crane, rail to rail.", "m", "l"),
            positive("bridge_mass", "Mass of the bridge without trolley and cab.", "t", "m_b"),
            positive("trolley_mass", "Mass of the trolley or hoist.", "t", "m_t"),
            positive("load_mass", "Rated load with hook block and lifting gear.", "t", "m_Q"),
            positive("hook_approach", "Smallest distance from the hook to a rail.", "m", "e"),
            Param(
                "wheels_per_rail",
                "Wheels on one rail.",
                symbol="n",
                default=2,
                default_reason="usual four-wheel crane",
                hard_min=1,
                hard_max=64,
                whole=True,
            ),
            optional_zero("extra_mass", "Mass of a cab or electric cabinet at a fixed place.", "t", "m_c", "no cab"),
            optional_zero("extra_distance", "Distance of this mass from the nearest rail.", "m", "x_c", "at the rail"),
        ),
        outputs=(
            Output("largest_load", "Largest wheel load.", "kN", "R_max"),
            Output("least_load", "Smallest wheel load, crane without load.", "kN", "R_min"),
            Output("opposite_load", "Wheel load on the other rail at the same time as the largest.", "kN", "R_2"),
            Output("middle_load", "Wheel load with trolley and load at midspan.", "kN", "R_m"),
            Output(
                "mean_load",
                "Mean load for wheel wear and life, two thirds largest and one third smallest.",
                "kN",
                "R_e",
            ),
            Output("rail_load", "Load on one rail at the largest wheel load.", "kN", "V"),
            Output("total_weight", "Weight of crane and load.", "kN", "W"),
        ),
        formulas=(
            "R_max = g/n·(m_b/2 + m_c·(l − x_c)/l + (m_t + m_Q)·(l − e)/l)",
            "R_2 = g/n·(m_b/2 + m_c·x_c/l + (m_t + m_Q)·e/l)",
            "R_min = g/n·(m_b/2 + m_c·x_c/l + m_t·e/l)",
            "R_m = g/n·(m_b/2 + m_c·(l − x_c)/l + (m_t + m_Q)/2)",
            "R_e = (2·R_max + R_min)/3, V = n·R_max, W = g·(m_b + m_t + m_Q + m_c)",
        ),
        assumptions=(
            "The bridge is symmetric and all wheels on one rail share the load equally.",
            "The cab counts on the rail where it makes the result worse. If it sits past midspan, the sides are swapped.",
        ),
        limitations=(
            "Static loads only. Impact, skewing, wind and braking come on top.",
            "A trolley that hangs to one side of the bridge, or a rigid bridge on an uneven track, loads the wheels of one rail unequally.",
            "The mean load is a common rule for wheel and bearing life. Check that your code uses it.",
        ),
        sources=(STATICS,),
        related=("mechanical/G-8201", "mechanical/G-8205", "mechanical/M-1406", "mechanical/K-1301"),
        formula=_formula,
    )
)
