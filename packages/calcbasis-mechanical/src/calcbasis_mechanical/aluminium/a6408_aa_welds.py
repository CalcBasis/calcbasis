"""mechanical/A-6408 — fillet and butt welds (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, STRUCTURE, aa1967, compare, factor
from ._en1999 import choice, load, need, positive

CALC_ID = "mechanical/A-6408"


def _formula(v, ctx):
    n_u, n_y = factor("ultimate", v["structure"]), factor("yield", v["structure"])
    if v["weld"] == "fillet":
        filler = need(v, "filler_shear", "A fillet weld") / (1.2 * n_u)
        parent = need(v, "parent_shear", "A fillet weld") * sqrt(2.0) / (1.2 * n_u)
        throat = v["size"] / sqrt(2.0)
        out = {"stress_filler": filler, "stress_parent": parent}
        stress = min(filler, parent)
    else:
        fracture = 0.9 * need(v, "welded_ultimate", "A butt weld") / n_u
        yielding = need(v, "welded_tensile_yield", "A butt weld") / n_y
        throat = v["size"]
        out = {"stress_fracture": fracture, "stress_yield": yielding}
        stress = min(fracture, yielding)
    out |= {
        "allowable_stress": stress,
        "throat": throat,
        "force_per_length": stress * throat,
        "allowable_force": stress * throat * v["length"] / 1.0e3,
    }
    if v["force"] is not None:
        compare(ctx, out, v["force"], out["allowable_force"], "force")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fillet and butt welds in aluminium (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Allowable stress and force of aluminium fillet welds in shear and butt welds in tension, by "
            "the 1967 US specification."
        ),
        keywords=(
            "aluminum fillet weld allowable shear 4043 5356",
            "aluminum butt weld allowable tension 1967",
            "aluminum weld strength filler alloy ksi",
            "铝合金 美标 角焊缝 许用应力",
            "铝合金 对接焊缝 美标 焊丝 4043",
        ),
        inputs=(
            choice("weld", "Fillet weld in shear, or butt weld with full penetration in tension.", "fillet", "butt"),
            positive("size", "Leg of the fillet weld, or thickness of the plates at a butt weld.", "mm", "a"),
            positive("length", "Length of the weld; for two welds the sum.", "mm", "L"),
            positive(
                "filler_shear",
                (
                    "Fillet: shear strength of the filler, such as 79 MPa (11.5 ksi) for 4043 or 117 MPa (17 ksi) "
                    "for 5356."
                ),
                "MPa",
                "F_sf",
                required=False,
            ),
            positive(
                "parent_shear",
                "Fillet: shear strength of the parent metal next to the weld.",
                "MPa",
                "F_suw",
                required=False,
            ),
            positive(
                "welded_ultimate",
                "Butt: tensile strength across the weld from the qualification test.",
                "MPa",
                "F_tuw",
                required=False,
            ),
            positive(
                "welded_tensile_yield", "Butt: tensile yield strength across the weld.", "MPa", "F_tyw", required=False
            ),
            STRUCTURE,
            load("force", "Force on the weld.", "kN", "P", required=False),
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress.", "MPa", "F"),
            Output("allowable_force", "Allowable force.", "kN", "P_a"),
            Output("force_per_length", "Allowable force per length.", "N/mm", "q_a"),
            Output("utilization", "Force over allowable force; at most 1.", "1", "U"),
            Output("throat", "Throat that carries the force.", "mm", "h_e"),
            Output("stress_filler", "Fillet: value of the filler.", "MPa", "F_1"),
            Output("stress_parent", "Fillet: value of the parent metal, on the throat.", "MPa", "F_2"),
            Output("stress_fracture", "Butt: value from fracture.", "MPa", "F_3"),
            Output("stress_yield", "Butt: value from yielding.", "MPa", "F_4"),
        ),
        formulas=(
            "fillet: F_1 = F_sf/(1.2·n_u), F_2 = √2·F_suw/(1.2·n_u), F = min(F_1, F_2), h_e = a/√2",
            "butt: F_3 = 0.9·F_tuw/n_u, F_4 = F_tyw/n_y, F = min(F_3, F_4), h_e = a",
            "q_a = F·h_e, P_a = F·h_e·L",
            "U = P/P_a",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            ("Fillet welds have equal legs. Their stress is the load over the throat, whatever its direction."),
        ),
        limitations=(
            AA_NOTE,
            (
                "The specification prints only the results where the parent metal governs. The formula for F_2 "
                "was found from them: shear on the leg of the weld with the same factor. It gives the printed "
                "values."
            ),
            "The plates next to the weld are softer: see A-1205.",
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Section 7.1, tables 7.1.3.2 and 3.3.3", "Welded construction."),),
        related=(
            "mechanical/A-1205",
            "mechanical/A-2305",
            "mechanical/A-6401",
            "mechanical/A-6406",
        ),
        formula=_formula,
    )
)
