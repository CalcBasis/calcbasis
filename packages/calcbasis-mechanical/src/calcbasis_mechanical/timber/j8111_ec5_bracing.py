"""mechanical/J-8111 — bracing of timber members, beams and trusses (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, en1995, missing

CALC_ID = "mechanical/J-8111"


def _formula(v, ctx):
    force = v["compression"]
    if force is None:
        if v["moment"] is None or v["depth"] is None or v["instability_factor"] is None:
            raise missing(
                CALC_ID,
                "give compression, or moment, depth and instability_factor of a beam.",
                "A strut or chord has a compression, a beam has a moment.",
            )
        force = (1.0 - v["instability_factor"]) * v["moment"] / (v["depth"] / 1000.0)
        if force == 0.0:
            ctx.warn("stable_beam", "The beam is stable on its own, so this rule gives no force.")
    solid = v["member"] == "solid"
    divisor = v["force_factor"] or (50.0 if solid else 80.0)
    load = limit = 0.0
    if v["bracing_span"] is not None:
        span = v["bracing_span"]
        load = min(1.0, math.sqrt(15.0 / span)) * v["members"] * force / (v["system_factor"] * span)
        limit = 1000.0 * span / 500.0
    return {
        "support_force": force / divisor,
        "support_stiffness": v["stiffness_factor"] * force / v["support_spacing"],
        "axial_force": force,
        "bracing_load": load,
        "deflection_limit": limit,
        "straightness_limit": 1000.0 * v["support_spacing"] / (300.0 if solid else 500.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bracing of timber members, beams and trusses (Eurocode 5)",
        version="1.0.0",
        summary="Stabilizing force and spring stiffness of the supports of a compressed timber member or beam edge, and the load on the bracing of a row of beams or trusses.",
        keywords=(
            "bracing",
            "stabilizing force",
            "lateral support",
            "truss bracing",
            "spring stiffness",
            "支撑力",
            "支撑刚度",
            "侧向支撑",
            "桁架支撑",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            Param("member", "solid timber, or glulam (also LVL).", kind="choice", choices=("solid", "glulam")),
            Param(
                "compression",
                "Mean design compression in one member. Leave out for a beam and give its moment.",
                unit="kN",
                symbol="N_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment",
                "Largest design moment of a rectangular beam.",
                unit="kN*m",
                symbol="M_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth of the beam.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "instability_factor",
                "Factor k_crit of the beam without the supports, from mechanical/J-6407.",
                symbol="k_crit",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "support_spacing",
                "Distance between the supports.",
                unit="m",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "members",
                "Members side by side that lean on one bracing system.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one member",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "bracing_span",
                "Span of the bracing system. Brings its load.",
                unit="m",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stiffness_factor",
                "Factor for the stiffness.",
                symbol="k_s",
                hard_min=1.0,
                hard_max=4.0,
                required=False,
                default=4.0,
                default_reason="recommended",
            ),
            Param(
                "force_factor",
                "Divisor for the force at a support. Without it 50 for solid timber and 80 for glulam.",
                symbol="k_f1",
                hard_min=50.0,
                hard_max=100.0,
                required=False,
            ),
            Param(
                "system_factor",
                "Divisor for the load on the bracing.",
                symbol="k_f3",
                hard_min=30.0,
                hard_max=80.0,
                required=False,
                default=30.0,
                default_reason="recommended",
            ),
        ),
        outputs=(
            Output("support_force", "Design stabilizing force at each support.", "kN", "F_d"),
            Output("support_stiffness", "Least spring stiffness of each support.", "kN/m", "C"),
            Output("axial_force", "Compression in one member that was used.", "kN", "N"),
            Output("bracing_load", "Load per length on the bracing system, 0 without its span.", "kN/m", "q_d"),
            Output(
                "deflection_limit",
                "Largest deflection of the bracing with all loads on it, 0 without its span.",
                "mm",
                "u_lim",
            ),
            Output("straightness_limit", "Largest deviation from a straight line between supports.", "mm", "e_lim"),
        ),
        formulas=(
            "F_d = N_d/k_f1, k_f1 = 50 (solid), 80 (glulam, LVL)",
            "C = k_s·N_d/a",
            "beam: N_d = (1 - k_crit)·M_d/h",
            "q_d = k_l·n·N_d/(k_f3·l), k_l = min(1, √(15 m/l))",
            "u_lim = l/500, e_lim = a/300 (solid), a/500 (glulam, LVL)",
        ),
        assumptions=(
            "The supports stand at even distances.",
            "The members of a row carry the same compression and all lean the same way.",
        ),
        limitations=(
            EC5_SCOPE,
            "Wind and other loads on the bracing come on top of the load from here.",
            "The forces need a path to the ground: check the purlins, their joints and the anchorage of the bracing.",
        ),
        sources=(en1995("9.2.5.2, 9.2.5.3, Table 9.2", "Equations 9.34 to 9.38 and the recommended factors."),),
        related=(
            "mechanical/J-6407",
            "mechanical/J-6406",
            "mechanical/J-7213",
        ),
        formula=_formula,
    )
)
