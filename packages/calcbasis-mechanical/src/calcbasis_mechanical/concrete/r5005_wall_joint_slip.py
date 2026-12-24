"""mechanical/R-5005 — Sliding along the construction joint of a concrete wall (JGJ 3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    STEEL,
    jgj3,
)
from ._wall import (
    EDGE_BARS,
    GAMMA,
    SCOPE_WALL,
)

CALC_ID = "mechanical/R-5005"


def _formula(v, ctx):
    fy = STEEL[v["steel"]][1]
    push = v["force"] * 1000.0 * (-1.0 if v["axial_kind"] == "tension" else 1.0)
    area = v["bars"] + v["extra_bars"]
    strength = (0.6 * fy * area + 0.8 * push) / GAMMA
    demand = v["shear"] * 1000.0
    needed = max((GAMMA * demand - 0.8 * push) / (0.6 * fy), 0.0)
    result = {
        "capacity": max(strength, 0.0) / 1000.0,
        "needed_steel": needed,
        "extra_needed": max(needed - v["bars"], 0.0),
        "steel_share": 0.6 * fy * area / GAMMA / 1000.0,
        "axial_share": 0.8 * push / GAMMA / 1000.0,
    }
    if strength > 0.0:
        result["utilization"] = 100.0 * demand / strength
    if demand > strength * (1.0 + 1e-9):
        ctx.warn("joint_slides", "The joint is too weak. Add dowel bars that are anchored on both sides of the joint.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Sliding along the construction joint of a concrete wall (JGJ 3)",
        version="1.0.0",
        summary="Resistance of a horizontal construction joint in a concrete shear wall of seismic grade one against sliding, from the vertical bars and the axial force, to JGJ 3, 7.2.12.",
        keywords=(
            "construction joint",
            "sliding shear",
            "shear friction",
            "dowel bars",
            "水平施工缝",
            "抗滑移",
            "一级剪力墙",
            "附加插筋",
            "JGJ 3",
        ),
        inputs=(
            positive("shear", "Design shear force at the joint, with the factors of mechanical/R-5004.", "kN", "V_wj"),
            positive(
                "bars",
                "All vertical bars that cross the joint, spread bars and those at the ends. Bars in flanges do not count.",
                "mm**2",
                "A_v",
            ),
            zero(
                "extra_bars",
                "Dowel bars added at the joint, with full anchorage on both sides.",
                "mm**2",
                "A_d",
                "no dowels",
            ),
            EDGE_BARS,
            not_negative(
                "force", "Design axial force at the joint for the combination with the earthquake.", "kN", "N"
            ),
            Param(
                "axial_kind",
                "Compression helps, tension hurts.",
                kind="choice",
                choices=("compression", "tension"),
                default="compression",
                default_reason="the usual case",
            ),
        ),
        outputs=(
            Output("capacity", "Resistance against sliding.", "kN", "V_u"),
            Output("utilization", "Shear force over resistance. Left out if nothing resists.", "percent", "η"),
            Output("needed_steel", "Bars that must cross the joint.", "mm**2", "A_n"),
            Output("extra_needed", "Dowel bars that are missing beside the bars of the wall.", "mm**2", "A_x"),
            Output("steel_share", "Share of the bars.", "kN", "V_s"),
            Output("axial_share", "Share of the axial force, negative for tension.", "kN", "V_N"),
        ),
        formulas=(
            "V_u = V_s + V_N, η = V_wj/V_u",
            "V_s = 0.6·f_y·(A_v + A_d)/γ_RE, γ_RE = 0.85",
            "V_N = 0.8·N/γ_RE, negative for tension",
            "A_n = (γ_RE·V_wj − 0.8·N)/(0.6·f_y), A_x = A_n − A_v",
        ),
        assumptions=("The joint is rough and clean, so its two sides interlock.",),
        limitations=(
            SCOPE_WALL,
            "JGJ 3 asks for this check for walls of grade one.",
        ),
        sources=(jgj3("7.2.12", "Sliding along a horizontal construction joint."),),
        related=(
            "mechanical/R-5003",
            "mechanical/R-5004",
        ),
        formula=_formula,
    )
)
