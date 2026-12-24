"""mechanical/K-7202 — load table for the foundation of a crane."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import STATICS, positive

CALC_ID = "mechanical/K-7202"


def _formula(v, ctx):
    long, wide = v["base_length"], v["base_width"]
    rows = []
    for k, r in enumerate(v["cases"], 1):
        middle = r["factor"] * r["vertical"] / 4.0
        swing = r["factor"] * (abs(r["moment_long"]) / (2.0 * long) + abs(r["moment_wide"]) / (2.0 * wide))
        level = r["factor"] * math.hypot(r["level_long"], r["level_wide"])
        rows.append((k, middle + swing, middle - swing, level, level / (4.0 * middle)))
    most = max(rows, key=lambda r: r[1])
    least = min(rows, key=lambda r: r[2])
    push = max(rows, key=lambda r: r[3])
    slide = max(rows, key=lambda r: r[4])
    if least[2] < 0.0:
        ctx.warn("corner_lifts", "At least one corner lifts. It needs an anchor or more ballast.")
    return {
        "largest_corner": most[1],
        "largest_case": most[0],
        "least_corner": least[2],
        "least_case": least[0],
        "ballast": 4.0 * max(0.0, -least[2]),
        "largest_level": push[3],
        "level_case": push[0],
        "needed_friction": slide[4],
        "friction_case": slide[0],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Crane support loads from several load cases",
        version="1.0.0",
        summary="Largest and least corner load, level force and needed friction of a crane on four supports, picked from a table of load cases for the foundation or the building.",
        keywords=(
            "crane foundation load table load cases",
            "crane corner reactions load combinations",
            "loads from crane on building supports",
            "起重机 基础 反力表 工况",
            "支承反力 工况组合 最大 最小",
            "起重机作用于建筑物的载荷",
        ),
        inputs=(
            positive("base_length", "Distance between the supports along the crane.", "m", "a"),
            positive("base_width", "Distance between the supports across the crane.", "m", "b"),
            Param(
                "cases",
                "Load cases, with all forces at the middle of the base.",
                kind="table",
                min_rows=1,
                max_rows=20,
                fields=(
                    Param("factor", "Factor of the load case.", symbol="γ_i", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "vertical",
                        "Vertical force, down.",
                        unit="kN",
                        symbol="V_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("moment_long", "Moment that tips along the crane.", unit="kN*m", symbol="M_a"),
                    Param("moment_wide", "Moment that tips across the crane.", unit="kN*m", symbol="M_b"),
                    Param("level_long", "Level force along the crane.", unit="kN", symbol="H_a"),
                    Param("level_wide", "Level force across the crane.", unit="kN", symbol="H_b"),
                ),
            ),
        ),
        outputs=(
            Output("largest_corner", "Largest load on a corner.", "kN", "R_1"),
            Output("largest_case", "Load case that gives it.", "1", "i_1"),
            Output("least_corner", "Least load on a corner, negative if it lifts.", "kN", "R_2"),
            Output("least_case", "Load case that gives it.", "1", "i_2"),
            Output("ballast", "Extra weight in the middle that keeps every corner down.", "kN", "G_b"),
            Output("largest_level", "Largest level force on all supports together.", "kN", "H"),
            Output("level_case", "Load case that gives it.", "1", "i_3"),
            Output("needed_friction", "Largest level force over the vertical force of the same case.", "1", "μ"),
            Output("friction_case", "Load case that gives it.", "1", "i_4"),
        ),
        formulas=(
            "ΔR_i = γ_i·[|M_a|/(2·a) + |M_b|/(2·b)]",
            "R_1 = max(γ_i·V_i/4 + ΔR_i), R_2 = min(γ_i·V_i/4 − ΔR_i)",
            "H = max[γ_i·√(H_a² + H_b²)], μ = max[√(H_a² + H_b²)/V_i]",
            "G_b = 4·max(0, −R_2)",
        ),
        assumptions=(
            "Four equal supports stand at the corners of a rectangle, and base and ground are stiff.",
            "The factor of a case applies to all its forces and moments.",
        ),
        limitations=(
            "Take factors and combinations from the code for the building or the crane. This page does not set them.",
            "Codes often use a smaller factor on weight that holds the crane down. Enter such a case as its own row, with forces that already include their factors.",
            "Once a corner lifts, the other three take over and get more than the page shows.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-7001", "mechanical/K-5001", "mechanical/K-6001", "mechanical/K-7208"),
        formula=_formula,
    )
)
