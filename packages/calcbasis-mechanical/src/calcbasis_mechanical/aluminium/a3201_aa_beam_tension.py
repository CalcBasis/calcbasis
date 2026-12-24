"""mechanical/A-3201 — tension side of beams (Specifications for Aluminum Structures, 1967)."""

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
from ._en1999 import EPS, bad, choice, load, positive

CALC_ID = "mechanical/A-3201"
SHAPES = {"structural": (1.0, 1.0), "round_tube": (1.17, 1.24), "solid": (1.30, 1.42)}


def _formula(v, ctx):
    if v["tensile_ultimate"] < v["tensile_yield"] * (1.0 - EPS):
        raise bad("The tensile strength is below the yield strength.", "Check the two strengths.")
    a, b = SHAPES[v["shape"]]
    by_yield = a * v["tensile_yield"] / factor("yield", v["structure"])
    by_fracture = b * v["tensile_ultimate"] / (v["tension_factor"] * factor("ultimate", v["structure"]))
    stress = min(by_yield, by_fracture)
    out = {"allowable_stress": stress, "stress_yield": by_yield, "stress_fracture": by_fracture}
    if v["section_modulus"] is not None:
        out["allowable_moment"] = stress * v["section_modulus"] / 1.0e6
        if v["moment"] is not None:
            compare(ctx, out, v["moment"], out["allowable_moment"], "moment")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Allowable bending tension in aluminium beams (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Allowable stress on the tension side of aluminium beams for structural shapes, round tubes and "
            "solid bars, by the 1967 US specification."
        ),
        keywords=(
            "aluminum beam tension allowable stress",
            "aluminum tube bending 1.17 1.24",
            "aluminum bar weak axis bending 1.30 1.42",
            "铝合金 美标 梁 受拉边 许用应力",
            "铝合金 圆管 受弯 受拉 美标",
        ),
        inputs=(
            choice(
                "shape",
                (
                    "structural for shapes and rectangular tubes about the strong axis, round_tube also for oval "
                    "tubes, solid for bars, plates and shapes about the weak axis."
                ),
                "structural",
                "round_tube",
                "solid",
            ),
            TENSILE_YIELD,
            TENSILE_ULTIMATE,
            TENSION_FACTOR,
            STRUCTURE,
            positive("section_modulus", "Section modulus of the side that is checked.", "mm**3", "S", required=False),
            load("moment", "Bending moment, with section_modulus.", "kN*m", "M", required=False),
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress.", "MPa", "F"),
            Output("stress_yield", "Value from yielding.", "MPa", "F_1"),
            Output("stress_fracture", "Value from fracture.", "MPa", "F_2"),
            Output("allowable_moment", "Allowable moment.", "kN*m", "M_a"),
            Output("utilization", "Moment over allowable moment; at most 1.", "1", "U"),
        ),
        formulas=(
            "F_1 = a·F_ty/n_y, a = 1 (structural), 1.17 (round tube), 1.30 (solid)",
            "F_2 = b·F_tu/(k_t·n_u), b = 1, 1.24, 1.42",
            "F = min(F_1, F_2)",
            "M_a = F·S",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "Tubes and solid bars carry more than M/S suggests, because inner fibres yield later.",
        ),
        limitations=(
            AA_NOTE,
            "The compression side usually needs a separate check (A-3202 to A-3204).",
            "Use the net section where holes reduce the tension side.",
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Sections 3.4.2 to 3.4.4", "Tension in extreme fibres of beams."),),
        related=(
            "mechanical/A-2003",
            "mechanical/A-3202",
            "mechanical/A-3204",
        ),
        formula=_formula,
    )
)
