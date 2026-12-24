"""mechanical/C-7203 — Prestressed rock anchor of a tower (GB 50135)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._gb import gb50135, not_negative, positive

CALC_ID = "mechanical/C-7203"
SCOPE = "Follows GB 50135-2019. The loads come from the analysis of the tower."


def _formula(v, ctx):
    steel, end = v["anchor_strength"], v["end_strength"]
    by_steel, by_end = 0.63 * steel, 0.5 * end
    force = min(by_steel, by_end)
    capacity = 0.8 * force
    result = {
        "prestress": force,
        "capacity": capacity,
        "governing": 1.0 if by_steel <= by_end else 2.0,
        "balanced_end_strength": 1.26 * steel,
    }
    if v["pull"] is not None:
        result["utilization"] = 100.0 * v["pull"] / capacity
        result["force_left"] = force - v["pull"]
        if v["pull"] > capacity * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The pull is {result['utilization']:.4g} % of the usable strength.")
    if v["total_pull"] is not None:
        result["anchors_needed"] = float(max(math.ceil(v["total_pull"] / capacity * (1.0 - 1e-9)), 1))
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Prestressed rock anchor of a tower (GB 50135)",
        version="1.0.0",
        summary="Prestress and usable pull of a prestressed rock anchor below a tall structure, and the number of anchors, to GB 50135-2019, 7.3.18 to 7.3.22.",
        keywords=(
            "锚杆张拉",
            "风机岩石锚杆",
            "tighten rock anchors",
            "prestressed anchor",
            "rock anchor",
            "tower foundation",
            "wind turbine",
            "fatigue",
            "post-tensioned",
            "预应力锚杆",
            "预应力岩石锚杆",
            "高耸结构",
            "锚杆预拉力",
            "抗拔承载力",
            "疲劳",
            "GB 50135",
        ),
        inputs=(
            positive("anchor_strength", "Characteristic strength of one anchor in tension.", "kN", "R_tk"),
            positive(
                "end_strength",
                "Characteristic strength of the anchored end in the rock, best from tests.",
                "kN",
                "R_tkl",
            ),
            not_negative("pull", "Characteristic pull in the most loaded anchor (C-7202).", "kN", "N_t", False),
            not_negative("total_pull", "Pull that a group of equally loaded anchors must hold.", "kN", "T", False),
        ),
        outputs=(
            Output("utilization", "Pull over the usable strength.", "percent", "η"),
            Output("prestress", "Prestress of the anchor.", "kN", "P"),
            Output("capacity", "Usable strength of one anchor.", "kN", "R_t"),
            Output("governing", "1: the anchor itself sets the prestress, 2: the anchored end.", "1", "k_g"),
            Output(
                "balanced_end_strength",
                "Strength of the anchored end from which the anchor itself governs.",
                "kN",
                "R_b",
            ),
            Output(
                "force_left", "Force that still presses the foundation on the rock, prestress less pull.", "kN", "P_r"
            ),
            Output("anchors_needed", "Number of anchors for the total pull.", "1", "n"),
        ),
        formulas=(
            "P = min(0.63·R_tk, 0.5·R_tkl)",
            "R_t = 0.8·P",
            "η = N_t/R_t, P_r = P − N_t",
            "R_b = 0.63·R_tk/0.5",
            "n = T/R_t, rounded up",
        ),
        assumptions=("The prestress is the force after all losses.",),
        limitations=(
            SCOPE,
            "Needs moderately weathered or fresher hard rock near the surface (7.3.18).",
            "Bars, prestress and tightening follow the rules for high strength bolts (7.3.21).",
            "Fatigue loads ask for self-locking or under-reamed anchors (7.3.22). The fatigue of the bar needs its own check.",
            "The anchor must pass through the foundation in a sleeve and stay accessible at the top (7.3.20).",
            "The equation for the force left takes the rock and the foundation as much stiffer than the anchor.",
        ),
        sources=(gb50135("7.3.18 to 7.3.22", "Prestress and strength of prestressed rock anchors."),),
        related=(
            "mechanical/C-7202",
            "mechanical/C-7201",
            "mechanical/C-7208",
        ),
        formula=_formula,
    )
)
