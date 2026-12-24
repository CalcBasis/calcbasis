"""mechanical/A-2003 — allowable tension (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._aa1967 import (
    AA_NOTE,
    STRUCTURE,
    TENSILE_ULTIMATE,
    TENSILE_YIELD,
    TENSION_FACTOR,
    aa1967,
    compare,
    factor,
)
from ._en1999 import EPS, bad, load, positive

CALC_ID = "mechanical/A-2003"


def _formula(v, ctx):
    if v["tensile_ultimate"] < v["tensile_yield"] * (1.0 - EPS):
        raise bad("The tensile strength is below the yield strength.", "Check the two strengths.")
    by_yield = v["tensile_yield"] / factor("yield", v["structure"])
    by_fracture = v["tensile_ultimate"] / (v["tension_factor"] * factor("ultimate", v["structure"]))
    stress = min(by_yield, by_fracture)
    out = {"allowable_stress": stress, "stress_yield": by_yield, "stress_fracture": by_fracture}
    if v["net_area"] is not None:
        out["allowable_force"] = stress * v["net_area"] / 1.0e3
        if v["force"] is not None:
            compare(ctx, out, v["force"], out["allowable_force"], "force")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Allowable tension in aluminium members (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Allowable tensile stress and force of an aluminium member on its net section, by the 1967 US "
            "specification."
        ),
        keywords=(
            "aluminum tension member allowable stress",
            "aluminum net section tension 1967",
            "6061-T6 allowable tensile stress 19 ksi",
            "铝合金 美标 受拉 许用应力",
            "铝合金 拉杆 美标 kt 系数",
        ),
        inputs=(
            TENSILE_YIELD,
            TENSILE_ULTIMATE,
            TENSION_FACTOR,
            STRUCTURE,
            positive("net_area", "Net area of the member (A-6202).", "mm**2", "A_n", required=False),
            load("force", "Tensile force, with net_area.", "kN", "P", required=False),
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress.", "MPa", "F"),
            Output("stress_yield", "Value from yielding.", "MPa", "F_1"),
            Output("stress_fracture", "Value from fracture.", "MPa", "F_2"),
            Output("allowable_force", "Allowable force.", "kN", "P_a"),
            Output("utilization", "Force over allowable force; at most 1.", "1", "U"),
        ),
        formulas=(
            "F_1 = F_ty/n_y",
            "F_2 = F_tu/(k_t·n_u)",
            "F = min(F_1, F_2)",
            "P_a = F·A_n",
            "U = P/P_a",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            AA_NOTE,
            (
                "For metal within 1 inch of a weld use the strengths across the weld, with 90 % of the tensile "
                "strength (A-6408, A-1205)."
            ),
            "Fatigue is not covered above 100 000 cycles, or 20 000 cycles with welds.",
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Section 3.4.1", "Axial tension on the net section."),),
        related=(
            "mechanical/A-1006",
            "mechanical/A-1205",
            "mechanical/A-6202",
            "mechanical/A-2001",
        ),
        formula=_formula,
    )
)
