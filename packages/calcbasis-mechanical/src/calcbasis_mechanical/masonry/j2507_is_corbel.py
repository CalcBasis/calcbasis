"""mechanical/J-2507 — brick corbel: projection and load (IS 1905)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import IS_SCOPE, is1905

CALC_ID = "mechanical/J-2507"


def _formula(v, ctx):
    whole, step = v["thickness"] / 3.0, min(v["unit_height"], v["built_in"]) / 2.0
    single = v["projection"] / v["courses"]
    stress = (v["wall_load"] + 4.0 * v["corbel_load"]) / v["thickness"]
    most = min(v["wall_load"] / 2.0, max(v["permissible"] * v["thickness"] - v["wall_load"], 0.0) / 4.0)
    shape = max(v["projection"] / whole, single / step)
    load = max(2.0 * v["corbel_load"] / v["wall_load"], stress / v["permissible"])
    if shape > 1.0 + 1e-9:
        ctx.warn("projects_too_far", "The corbel steps out too far, in one course or as a whole.")
    if load > 1.0 + 1e-9:
        ctx.warn("overloaded", "The corbel carries more than half the load of the wall, or the wall is overstressed.")
    return {
        "utilization": max(shape, load),
        "projection_limit": whole,
        "course_limit": step,
        "course_projection": single,
        "least_courses": float(math.ceil(v["projection"] / step - 1e-9)),
        "load_limit": most,
        "stress": stress,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Brick corbel: projection and load (IS 1905)",
        version="1.0.0",
        summary="Projection of a corbel of brick courses, the number of courses it needs, and the load that it may carry beside the load of the wall.",
        keywords=(
            "corbel",
            "corbelling",
            "oversailing courses",
            "projecting brick",
            "bearing for floor",
            "挑砖",
            "叠涩",
            "牛腿",
            "出挑长度",
            "IS 1905",
            "Indian Standard",
            "印度标准砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "projection",
                "Horizontal projection of the whole corbel.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("courses", "Number of courses that step out.", symbol="n", hard_min=1.0, whole=True),
            Param("unit_height", "Height of a brick.", unit="mm", symbol="h_u", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "built_in",
                "Length of a projecting brick that stays in the wall.",
                unit="mm",
                symbol="l_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "wall_load",
                "Load of the wall above the corbel.",
                unit="kN/m",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("corbel_load", "Load on the corbel.", unit="kN/m", symbol="w_c", hard_min=0.0),
            Param(
                "permissible",
                "Permissible compressive stress of the wall, from mechanical/J-1108.",
                unit="MPa",
                symbol="F_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("projection_limit", "Largest projection of the whole corbel.", "mm", "a_max"),
            Output("course_limit", "Largest projection of one course.", "mm", "a_1max"),
            Output("course_projection", "Projection of one course.", "mm", "a_1"),
            Output("least_courses", "Least number of courses for this projection.", "1", "n_min"),
            Output("load_limit", "Largest load on the corbel.", "kN/m", "w_cmax"),
            Output("stress", "Stress in the wall that the code compares.", "MPa", "f"),
        ),
        formulas=(
            "a_1 = a/n ≤ min(h_u/2, l_b/2)",
            "a ≤ t/3",
            "f = (w + 4·w_c)/t ≤ F_c",
            "w_c ≤ w/2",
        ),
        assumptions=("All courses step out by the same length.",),
        limitations=(
            IS_SCOPE,
            "The wall above must stand before the corbel is loaded.",
            "For a corbel along a wall. A single bracket under a beam needs its own calculation.",
        ),
        sources=(is1905("6.6.1, 6.6.2", "Projection of a unit and of the corbel, and the load on it."),),
        related=(
            "mechanical/J-1108",
            "mechanical/J-1310",
            "mechanical/J-2501",
        ),
        formula=_formula,
    )
)
