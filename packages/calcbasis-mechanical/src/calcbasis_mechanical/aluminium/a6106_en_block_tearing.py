"""mechanical/A-6106 — block tearing at bolted aluminium ends (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import (
    EN_NOTE,
    GAMMA_1,
    GAMMA_2,
    PROOF,
    ULTIMATE,
    bad,
    check_strengths,
    choice,
    en1999,
    load,
    passes,
    positive,
)

CALC_ID = "mechanical/A-6106"


def _formula(v, ctx):
    check_strengths(v)
    hole, plate = v["hole_diameter"], v["plate_thickness"]
    if v["shear_length"] <= 0.0:
        raise bad("The shear length must be above zero.", "Check shear_length.")
    # each shear face ends in the half hole at the corner; the tension face holds the rest
    sheared = (v["shear_length"] - (v["bolts_in_line"] - 0.5) * hole) * plate * v["shear_faces"]
    torn = (v["tension_length"] - v["tension_holes"] * hole) * plate
    if sheared <= 0.0 or torn <= 0.0:
        raise bad("The holes take the whole failure line.", "Check the lengths and the number of holes.")
    share = 1.0 if v["loading"] == "concentric" else 0.5
    tension = share * v["ultimate_strength"] * torn / v["gamma_m2"] / 1.0e3
    shear = v["proof_strength"] * sheared / sqrt(3.0) / v["gamma_m1"] / 1.0e3
    use = v["force"] / (tension + shear)
    passes(ctx, use, "The block")
    return {
        "resistance": tension + shear,
        "utilization": use,
        "tension_part": tension,
        "shear_part": shear,
        "net_tension_area": torn,
        "net_shear_area": sheared,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Block tearing of bolted aluminium ends (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Force that tears a block of metal out of a bolted aluminium end by Eurocode 9, for centred and off-centre "
            "bolt groups."
        ),
        keywords=(
            "block tearing aluminium Eurocode 9",
            "block shear aluminum bolted end",
            "Veff,1,Rd Veff,2,Rd EN 1999",
            "欧标铝合金 块状撕裂",
            "EN 1999 铝板 螺栓群 撕裂破坏",
        ),
        inputs=(
            load("force", "Design force on the bolt group.", "kN", "V_Ed"),
            choice(
                "loading",
                "concentric: symmetrical bolt group under a centred force; eccentric: any other.",
                "concentric",
                "eccentric",
            ),
            positive(
                "shear_length",
                "Length of one shear face, from the free end to the centre of the last hole.",
                "mm",
                "L_v",
            ),
            positive("bolts_in_line", "Number of holes along one shear face.", "1", "n_1", whole=True),
            positive(
                "shear_faces",
                "Number of shear faces: 2 for a block in the middle of a plate, 1 for a block at an edge.",
                "1",
                "m",
                whole=True,
                hard_max=2,
            ),
            positive(
                "tension_length",
                "Length of the tension face: between the outer hole centres, or from the edge to the hole centre.",
                "mm",
                "L_t",
            ),
            positive(
                "tension_holes",
                "Holes to take off the tension face; a half hole at each end counts 0.5. Two lines and a block in the "
                "middle: 1.",
                "1",
                "n_t",
            ),
            positive("hole_diameter", "Hole diameter.", "mm", "d_0"),
            positive("plate_thickness", "Plate thickness.", "mm", "t"),
            PROOF,
            ULTIMATE,
            GAMMA_1,
            GAMMA_2,
        ),
        outputs=(
            Output("resistance", "Block tearing resistance.", "kN", "V_eff,Rd"),
            Output("utilization", "Force over resistance.", "1", "U"),
            Output("tension_part", "Share of the tension face.", "kN", "V_t", intermediate=True),
            Output("shear_part", "Share of the shear faces.", "kN", "V_v", intermediate=True),
            Output("net_tension_area", "Net area in tension.", "mm**2", "A_nt"),
            Output("net_shear_area", "Net area in shear.", "mm**2", "A_nv"),
        ),
        formulas=(
            "A_nt = (L_t − n_t·d_0)·t, A_nv = m·(L_v − (n_1 − 0.5)·d_0)·t",
            "V_t = k·f_u·A_nt/γ_M2, k = 1 (concentric), 0.5 (eccentric)",
            "V_v = f_o·A_nv/(√3·γ_M1)",
            "V_eff,Rd = V_t + V_v, U = V_Ed/V_eff,Rd",
        ),
        assumptions=("Holes of one size in straight lines, along and across the force.",),
        limitations=(
            EN_NOTE,
            "Also check the net section (A-2002) and the bolts (A-6101).",
            "Softening by welds near the bolts is not included.",
        ),
        sources=(en1999("8.5.2.2", "Block tearing resistance, formulas (8.1) and (8.2)."),),
        related=("mechanical/A-6101", "mechanical/A-6103", "mechanical/A-2002"),
        formula=_formula,
    )
)
