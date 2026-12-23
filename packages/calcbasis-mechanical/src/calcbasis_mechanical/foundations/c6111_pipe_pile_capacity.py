"""mechanical/C-6111 — Capacity of a prestressed concrete pipe pile (JGJ/T 406)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb55003, jgj406, positive
from ._piles import SAFETY, SOIL_VALUES, TESTS, inner_diameter, layers, plug_factor, side_sum

CALC_ID = "mechanical/C-6111"
SCOPE = "Follows JGJ/T 406-2017, with GB 55003-2021 where it sets rules. Regional codes may set other values."
_WAYS = {"hammered_or_clamped": 0.70, "jacked_at_top": 0.80, "planted": 0.85}


def _formula(v, ctx):
    d = v["outer_diameter"]
    bore = inner_diameter(d, v["wall_thickness"], CALC_ID)
    ring, hole = math.pi * (d**2 - bore**2) / 4.0, math.pi * bore**2 / 4.0
    if v["tip"] == "closed":
        plug = 1.0
    elif v.get("embedment") is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: an open tip needs embedment.",
            hint="Give the depth of the tip in the bearing layer.",
        )
    else:
        plug = plug_factor(v["embedment"], d)
    side = math.pi * d * side_sum(v["layers"])
    tip = v["tip_resistance"] * (ring + plug * hole)
    total = side + tip
    capacity = total / v["safety_factor"]
    result = {}
    uses = []
    if v.get("load") is not None:
        uses.append(100.0 * v["load"] / capacity)
        result["soil_utilization"] = uses[-1]
    strength = v.get("concrete_strength")
    if strength is not None:
        shaft = _WAYS[v["process"]] * strength * 1000.0 * ring
        result["shaft_strength"] = shaft
        if v.get("design_load") is not None:
            uses.append(100.0 * v["design_load"] / shaft)
            result["shaft_utilization"] = uses[-1]
    elif v.get("design_load") is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: concrete_strength is needed to check the design load.",
            hint="C-1401 gives the design strength of a concrete grade.",
        )
    if uses:
        result["utilization"] = max(uses)
        if max(uses) > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The governing check reaches {max(uses):.4g} %.")
    return {
        "capacity": capacity,
        "ultimate_capacity": total,
        **result,
        "side_part": side,
        "tip_part": tip,
        "plug_factor": plug,
        "ring_area": ring,
        "hole_area": hole,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Capacity of a prestressed concrete pipe pile (JGJ/T 406)",
        version="1.0.0",
        summary="Axial capacity of a prestressed concrete pipe pile from soil resistances with the plug in an open tip, and the strength of its shaft, to JGJ/T 406-2017, 5.2.5 and 5.2.6.",
        keywords=(
            "PHC pile",
            "prestressed pipe pile",
            "spun pile",
            "soil plug",
            "pile shaft strength",
            "预应力管桩",
            "管桩承载力",
            "PHC 桩",
            "桩身强度",
            "成桩工艺系数",
            "土塞效应",
            "JGJ/T 406",
        ),
        inputs=(
            positive("outer_diameter", "Outer diameter of the pile.", "m", "d"),
            positive("wall_thickness", "Thickness of the wall.", "m", "t"),
            Param(
                "tip",
                "Tip of the pile: open, or closed by a shoe.",
                kind="choice",
                choices=("open", "closed"),
                default="open",
                default_reason="an open tip carries less",
            ),
            positive("embedment", "Depth of the tip in the bearing layer. Needed for an open tip.", "m", "h_b", False),
            layers("Ultimate side resistance of this layer."),
            positive("tip_resistance", "Ultimate tip resistance.", "kPa", "q_p"),
            SAFETY,
            positive("load", "Characteristic load on the pile, for the check of the soil.", "kN", "N_k", False),
            positive(
                "concrete_strength", "Design compressive strength of the concrete of the pile.", "MPa", "f_c", False
            ),
            Param(
                "process",
                "How the pile is placed: hammered or jacked with clamps on the shaft, jacked at the top, or planted into a drilled hole.",
                kind="choice",
                choices=("hammered_or_clamped", "jacked_at_top", "planted"),
                default="hammered_or_clamped",
                default_reason="it gives the lowest strength",
            ),
            positive("design_load", "Design load on the pile, for the check of the shaft.", "kN", "N", False),
        ),
        outputs=(
            Output("capacity", "Characteristic capacity from the soil.", "kN", "R_a"),
            Output("ultimate_capacity", "Ultimate capacity from the soil.", "kN", "Q_uk"),
            Output("utilization", "Governing check.", "percent", "η"),
            Output("soil_utilization", "Characteristic load over the capacity.", "percent", "η_g"),
            Output("shaft_strength", "Design strength of the shaft in compression.", "kN", "N_R"),
            Output("shaft_utilization", "Design load over the strength of the shaft.", "percent", "η_c"),
            Output("side_part", "Part of the shaft friction.", "kN", "Q_sk"),
            Output("tip_part", "Part of the tip.", "kN", "Q_pk"),
            Output("plug_factor", "Share of the tip resistance that the plug gives.", "1", "λ_p"),
            Output("ring_area", "Area of the concrete.", "m**2", "A"),
            Output("hole_area", "Area of the hole.", "m**2", "A_p1"),
        ),
        formulas=(
            "Q_uk = Q_sk + Q_pk, R_a = Q_uk/K",
            "Q_sk = π·d·Σ q_si·l_i, Q_pk = q_p·(A + λ_p·A_p1)",
            "open tip: λ_p = min(0.16·h_b/d, 0.8); closed tip: λ_p = 1",
            "d_1 = d − 2·t, A = π·(d² − d_1²)/4, A_p1 = π·d_1²/4",
            "N ≤ N_R = ψ_c·f_c·A",
            "hammered or clamped: ψ_c = 0.70; jacked at the top: 0.80; planted: 0.85",
            "η_g = N_k/R_a, η_c = N/N_R, η = max(η_g, η_c)",
        ),
        assumptions=(
            "The pile is a round pipe with an even wall.",
            "The pile does not buckle, because soil holds it over its whole length.",
        ),
        limitations=(
            SCOPE,
            SOIL_VALUES,
            TESTS,
            "JGJ 94-2008, 5.3.8, divides h_b by the inner diameter, which gives a larger plug. C-6104 follows it.",
            "Bending, shear, tension and the joints of the pile are separate checks.",
        ),
        sources=(
            jgj406("5.2.4 to 5.2.6", "Capacity from the soil, plug factor and strength of the shaft."),
            gb55003("5.2.4, 5.2.5", "Characteristic capacity; load tests."),
        ),
        related=(
            "mechanical/C-6104",
            "mechanical/C-6101",
            "mechanical/C-6002",
            "mechanical/C-1401",
        ),
        formula=_formula,
    )
)
