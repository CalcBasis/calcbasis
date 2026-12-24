"""mechanical/K-5111 — load curve of a tower crane."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-5111"


def _formula(v, ctx):
    edge, reach, trolley = v["edge_distance"], v["jib_radius"], v["trolley_mass"]
    known, at, cap = v["known_load"], v["known_radius"], v["rope_capacity"]
    if at <= edge or v["radius"] <= edge:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a radius lies inside the reference edge.",
            hint="Both radii must be larger than edge_distance.",
        )
    if v["radius"] > reach or at > reach:
        raise CalcError("out_of_scope", f"{CALC_ID}: a radius is beyond the end of the jib.", hint="Check jib_radius.")
    if known > cap:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the known load is above the rope capacity.",
            hint="Check known_load and units.",
        )
    constant = (known + trolley) * (at - edge)

    def allowed(radius):
        return max(min(constant / (radius - edge) - trolley, cap), 0.0)

    load = allowed(v["radius"])
    full = min(edge + constant / (cap + trolley), reach)
    if load <= 0.0:
        ctx.warn("no_load_left", "Trolley and hook block use up the whole moment at this radius.")
    result = {
        "allowed_load": load,
        "full_load_radius": full,
        "end_load": allowed(reach),
        "load_moment": load * GRAVITY * v["radius"],
        "largest_moment": cap * GRAVITY * full,
        "reference_moment": constant * GRAVITY,
    }
    if v["planned_load"] is not None:
        planned = v["planned_load"]
        if planned <= cap:
            result["planned_radius"] = min(edge + constant / (planned + trolley), reach)
        if planned > load * (1.0 + 1e-9):
            ctx.warn("load_too_heavy", "The planned load is above the allowable load at this radius.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tower crane load curve: load at a radius",
        version="1.0.0",
        summary="Allowable load of a trolley jib tower crane at any radius from one known point of its load chart, the largest radius for full load and for a planned load.",
        keywords=(
            "tower crane load curve",
            "tower crane load chart",
            "load moment tower crane",
            "capacity at radius",
            "塔吊 起重性能曲线",
            "塔式起重机 起重力矩 幅度",
            "塔吊 各幅度 起重量",
        ),
        inputs=(
            positive("known_load", "Load at one point of the chart, on the falling part of the curve.", "t", "m_0"),
            positive("known_radius", "Radius of this point.", "m", "R_0"),
            positive("rope_capacity", "Largest load with this reeving of the hoist rope.", "t", "m_max"),
            positive("jib_radius", "Radius at the end of the jib.", "m", "R_e"),
            positive("radius", "Radius in question.", "m", "R"),
            optional_zero(
                "trolley_mass",
                "Mass of trolley and hook block, when the chart gives the load without them.",
                "t",
                "m_t",
                "included in the load",
            ),
            Param(
                "edge_distance",
                "Distance from the slewing axis to the point about which the moment is limited, such as the tipping edge or the jib foot. Zero for a limit at the axis.",
                unit="m",
                symbol="c",
                default=0.0,
                default_reason="moment about the slewing axis",
                hard_min=0.0,
            ),
            positive("planned_load", "Load that you want to lift.", "t", "m_p", required=False),
        ),
        outputs=(
            Output("allowed_load", "Allowable load at this radius.", "t", "m_R"),
            Output("full_load_radius", "Largest radius for the full rope capacity.", "m", "R_1"),
            Output("end_load", "Allowable load at the end of the jib.", "t", "m_e"),
            Output("load_moment", "Load moment at this radius.", "kN*m", "M_R"),
            Output("largest_moment", "Load moment at the largest radius for full load.", "kN*m", "M_1"),
            Output("reference_moment", "Moment that limits the falling part of the curve.", "kN*m", "M_0"),
            Output("planned_radius", "Largest radius for the planned load.", "m", "R_p"),
        ),
        formulas=(
            "M_0 = (m_0 + m_t)·g·(R_0 − c)",
            "m_R = (m_0 + m_t)·(R_0 − c)/(R − c) − m_t, not more than m_max",
            "R_1 = c + (m_0 + m_t)·(R_0 − c)/(m_max + m_t), not more than R_e",
            "R_p = c + (m_0 + m_t)·(R_0 − c)/(m_p + m_t), not more than R_e",
            "M_R = m_R·g·R",
        ),
        assumptions=(
            "One constant moment limits the load on the falling part of the curve.",
            "The hoist rope limits the load near the mast.",
        ),
        limitations=(
            "Use it to read between the points of a chart or for a first layout. The chart of the maker always counts.",
            "Jib strength, dynamic factors and wind can bend the real curve away from a constant moment.",
            "Compare a second point of the chart to find trolley_mass and edge_distance.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-5001", "mechanical/K-5108", "mechanical/K-7002", "mechanical/K-6012"),
        formula=_formula,
    )
)
