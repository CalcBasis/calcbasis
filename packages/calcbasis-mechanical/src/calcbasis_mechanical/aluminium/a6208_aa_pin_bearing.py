"""mechanical/A-6208 — bearing on flat surfaces and pins (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, STRUCTURE, aa1967, compare, factor
from ._en1999 import load, positive

CALC_ID = "mechanical/A-6208"


def _formula(v, ctx):
    n_u, n_y = factor("ultimate", v["structure"]), factor("yield", v["structure"])
    by_yield = v["bearing_yield"] / (1.5 * n_y)
    by_fracture = v["bearing_ultimate"] / (1.8 * n_u)
    stress = min(by_yield, by_fracture)
    out = {"allowable_stress": stress, "stress_yield": by_yield, "stress_fracture": by_fracture}
    if v["area"] is not None:
        out["allowable_load"] = stress * v["area"] / 1.0e3
        if v["load"] is not None:
            compare(ctx, out, v["load"], out["allowable_load"], "load")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bearing on aluminium surfaces and pins (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Allowable bearing stress and load on flat aluminium surfaces and at pins, by the 1967 US specification."
        ),
        keywords=(
            "aluminum bearing stress flat surface pin",
            "aluminum pin bearing allowable 1967",
            "aluminum bearing plate allowable stress",
            "铝合金 美标 销轴 承压 许用应力",
            "铝合金 平面承压 美标",
        ),
        inputs=(
            positive("bearing_yield", "Bearing yield strength.", "MPa", "F_by"),
            positive("bearing_ultimate", "Bearing strength.", "MPa", "F_bu"),
            STRUCTURE,
            positive(
                "area", "Contact area; for a pin its diameter times the bearing length.", "mm**2", "A_b", required=False
            ),
            load("load", "Bearing load, with area.", "kN", "P", required=False),
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress.", "MPa", "F"),
            Output("stress_yield", "Value from yielding.", "MPa", "F_1"),
            Output("stress_fracture", "Value from fracture.", "MPa", "F_2"),
            Output("allowable_load", "Allowable load.", "kN", "P_a"),
            Output("utilization", "Load over allowable load; at most 1.", "1", "U"),
        ),
        formulas=(
            "F_1 = F_by/(1.5·n_y)",
            "F_2 = F_bu/(1.8·n_u)",
            "F = min(F_1, F_2)",
            "P_a = F·A_b",
            "U = P/P_a",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            AA_NOTE,
            "This is two thirds of the value for rivets and bolts (A-6201).",
            "The pin itself needs a check in shear and bending.",
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Section 3.4.6", "Bearing on flat surfaces and pins."),),
        related=(
            "mechanical/A-6201",
            "mechanical/A-5302",
            "mechanical/A-6106",
        ),
        formula=_formula,
    )
)
