"""mechanical/A-1006 — factors of safety (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, STRESS, STRUCTURE, aa1967, compare
from ._en1999 import choice, positive

CALC_ID = "mechanical/A-1006"
CHECKS = {  # building, bridge
    "tension_ultimate": (1.95, 2.20),
    "tension_yield": (1.65, 1.85),
    "column_buckling": (1.95, 2.20),
    "column_yield": (1.65, 1.85),
    "beam_yield": (1.65, 1.85),
    "beam_buckling": (1.65, 1.85),
    "web_shear_buckling": (1.20, 1.35),
    "bearing_ultimate": (2.34, 2.64),
    "bearing_yield": (1.65, 1.85),
    "fastener_shear": (2.34, 2.64),
    "fillet_weld_shear": (2.34, 2.64),
    "butt_weld_ultimate": (1.95, 2.20),
    "butt_weld_yield": (1.65, 1.85),
}


def _formula(v, ctx):
    building, bridge = CHECKS[v["check"]]
    out = {
        "safety_factor": building if v["structure"] == "building" else bridge,
        "factor_building": building,
        "factor_bridge": bridge,
    }
    if v["strength"] is not None:
        out["allowable_stress"] = v["strength"] / out["safety_factor"]
    compare(ctx, out, v["stress"] if v["strength"] is not None else None, out.get("allowable_stress"))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Factors of safety for aluminium structures (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Factor of safety of the 1967 US specification for each way an aluminium part or joint can "
            "fail, for buildings and for bridges, with the allowable stress."
        ),
        keywords=(
            "aluminum factor of safety 1.95 1.65",
            "allowable stress design aluminum 1967",
            "aluminum building bridge safety factor",
            "铝合金 美标 安全系数",
            "铝合金 许用应力 1967",
        ),
        inputs=(
            choice(
                "check",
                "What fails: yielding, fracture, buckling, or a joint.",
                "tension_ultimate",
                "tension_yield",
                "column_buckling",
                "column_yield",
                "beam_yield",
                "beam_buckling",
                "web_shear_buckling",
                "bearing_ultimate",
                "bearing_yield",
                "fastener_shear",
                "fillet_weld_shear",
                "butt_weld_ultimate",
                "butt_weld_yield",
            ),
            STRUCTURE,
            positive("strength", "Strength that belongs to the check.", "MPa", "F_n", required=False),
            STRESS,
        ),
        outputs=(
            Output("safety_factor", "Factor of safety for the chosen structure.", "1", "n"),
            Output("factor_building", "Factor for buildings and similar structures.", "1", "n_b"),
            Output("factor_bridge", "Factor for bridges and similar structures.", "1", "n_br"),
            Output("allowable_stress", "Allowable stress.", "MPa", "F"),
            Output("utilization", "Stress over allowable stress; at most 1.", "1", "U"),
        ),
        formulas=(
            "F = F_n/n",
            "fracture and column buckling: n = 1.95 (building), 2.20 (bridge)",
            "yielding and beam buckling: n = 1.65, 1.85; shear buckling of webs: n = 1.20, 1.35",
            "bearing strength, fasteners and fillet welds: n = 1.2·1.95 = 2.34, 1.2·2.20 = 2.64",
            "U = f/F",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            AA_NOTE,
            "Alloy 2014-T6 needs a further factor of 1.25 on the tensile strength (A-2003).",
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Table 3.3.3", "Factors of safety."),),
        related=(
            "mechanical/A-2003",
            "mechanical/A-2301",
            "mechanical/A-1001",
        ),
        formula=_formula,
    )
)
