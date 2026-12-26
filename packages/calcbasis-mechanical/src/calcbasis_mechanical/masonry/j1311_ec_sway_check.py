"""mechanical/J-1311 — sway imperfection and second order check of a masonry building (EN 1996-1-1)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC_SCOPE, en1996

CALC_ID = "mechanical/J-1311"


def _formula(v, ctx):
    height, load = v["total_height"], v["vertical_load"]
    parameter = height * math.sqrt(load / v["stiffness"])
    limit = min(0.2 + 0.1 * v["storeys"], 0.6)
    if parameter > limit * (1.0 + 1e-9):
        ctx.warn(
            "sway_counts",
            "Sway must be added to the design. For a core, use mechanical/J-2413, or stiffen the building.",
        )
    lean = 1.0 / (100.0 * math.sqrt(height))
    return {
        "utilization": parameter / limit,
        "parameter": parameter,
        "limit": limit,
        "least_stiffness": load * (height / limit) ** 2,
        "lean": lean,
        "horizontal_force": lean * load,
        "top_offset": 1000.0 * lean * height,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Sway imperfection and second order check of a masonry building (EN 1996-1-1)",
        version="1.0.0",
        summary="Angle by which a masonry building is taken to lean, the horizontal force that stands for it, and whether the stiffening walls are stiff enough to leave out sway.",
        keywords=(
            "imperfection",
            "sway",
            "second order effects",
            "stiffening walls",
            "lean of building",
            "初始倾斜",
            "二阶效应",
            "侧移",
            "稳定墙刚度",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "total_height",
                "Height of the structure from the top of the foundation.",
                unit="m",
                symbol="h_tot",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vertical_load",
                "Design vertical load of the whole building at its foot.",
                unit="kN",
                symbol="N_Ed",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stiffness",
                "Sum of the bending stiffness E·I of all vertical stiffening members in the direction that is checked.",
                unit="kN*m**2",
                symbol="EI_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("storeys", "Number of storeys.", symbol="n", hard_min=1.0, whole=True),
        ),
        outputs=(
            Output("utilization", "Sway parameter over its limit. Up to 1 sway can be left out.", "1", "u"),
            Output("parameter", "Sway parameter.", "1", "α_n"),
            Output("limit", "Limit of the sway parameter.", "1", "α_lim"),
            Output("least_stiffness", "Least stiffness that lets sway be left out.", "kN*m**2", "EI_min"),
            Output("lean", "Angle of lean from the vertical.", "rad", "ν"),
            Output("horizontal_force", "Horizontal force at the foot that the lean brings.", "kN", "H_ν"),
            Output("top_offset", "Lean at the top of the building.", "mm", "e_top"),
        ),
        formulas=(
            "ν = 1/(100·√h_tot), h_tot in m",
            "α_n = h_tot·√(N_Ed/EI_s)",
            "α_lim = 0.2 + 0.1·n ≤ 0.6",
            "H_ν = ν·N_Ed",
        ),
        assumptions=(
            "The stiffening walls run through from the foundation to the top and are stiff in shear.",
            "The lean acts at every floor. The force on one floor is the angle times the load that this floor brings.",
        ),
        limitations=(
            EC_SCOPE,
            "Openings make a wall softer than its gross section, so take them out of the stiffness.",
            "The building must have walls that stiffen it in both directions, and twisting needs its own check.",
        ),
        sources=(en1996("5.3, 5.4", "Lean of the structure, and the condition 5.1 that lets sway be left out."),),
        related=(
            "mechanical/J-2413",
            "mechanical/J-2403",
            "mechanical/J-1301",
        ),
        formula=_formula,
    )
)
