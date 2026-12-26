"""mechanical/J-7503 — screw or nail in shear and withdrawal together (NDS)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NDS_JOINT_SCOPE, nds2024

CALC_ID = "mechanical/J-7503"


def _formula(v, ctx):
    load = math.hypot(v["lateral_force"], v["pull_force"])
    angle = math.atan2(v["pull_force"], v["lateral_force"])
    power = 2 if v["fastener"] == "screw" else 1
    along, across = max(math.cos(angle), 0.0) ** power, math.sin(angle) ** power
    held, lateral = v["withdrawal_value"], v["lateral_value"]
    allowed = held * lateral / (held * along + lateral * across)
    if load > allowed * (1.0 + 1e-9):
        ctx.warn("overloaded", "The load is larger than the design value at this angle.")
    return {
        "utilization": load / allowed,
        "load_angle": math.degrees(angle),
        "load": load,
        "design_value": allowed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Screw or nail in shear and withdrawal together (NDS)",
        version="1.0.0",
        summary="Design value of a lag screw, wood screw or nail under a load at an angle to the wood surface, from its lateral and withdrawal values.",
        keywords=(
            "combined lateral and withdrawal",
            "interaction",
            "Hankinson",
            "angle to the wood surface",
            "lag screw",
            "wood screw",
            "nail",
            "拔剪共同作用",
            "剪拔复合",
            "螺钉",
            "钉",
            "NDS",
            "NDS 2024",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            Param(
                "fastener", "screw: lag or wood screw. nail: nail or spike.", kind="choice", choices=("screw", "nail")
            ),
            Param(
                "lateral_value",
                "Adjusted lateral design value Z' of one fastener.",
                unit="kN",
                symbol="Z'",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "withdrawal_value",
                "Adjusted withdrawal design value W'·p of one fastener.",
                unit="kN",
                symbol="W'",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lateral_force",
                "Part of the load along the wood surface, for one fastener.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
            ),
            Param(
                "pull_force",
                "Part of the load away from the surface, for one fastener.",
                unit="kN",
                symbol="P_w",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("load_angle", "Angle between the load and the wood surface.", "deg", "α"),
            Output("load", "Resultant load on the fastener.", "kN", "P"),
            Output("design_value", "Adjusted design value at this angle.", "kN", "Z_α'"),
        ),
        formulas=(
            "screws: Z_α' = W'·Z'/(W'·cos² α + Z'·sin² α)",
            "nails: Z_α' = W'·Z'/(W'·cos α + Z'·sin α)",
            "tan α = P_w/V, P = √(V² + P_w²)",
        ),
        assumptions=("The fastener stands at right angles to the grain.",),
        limitations=(
            NDS_JOINT_SCOPE,
            "The rule for nails is a straight line between the two values, the one for screws the Hankinson formula.",
            "Bolts are not covered: their pull goes into washers.",
        ),
        sources=(nds2024("12.4, Appendix J", "Combined lateral and withdrawal loads."),),
        related=(
            "mechanical/J-7501",
            "mechanical/J-7502",
            "mechanical/J-7504",
        ),
        formula=_formula,
    )
)
