"""mechanical/A-1503 — cross-section class of aluminium plate parts (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import CLASS, EN_NOTE, EPS, LIMITS, PART, PROOF, WELDS, choice, en1999, positive

CALC_ID = "mechanical/A-1503"


def section_class(beta, limits, strut):
    """Class 1 to 4; for struts class 1 is reported as 2, since the code does not tell them apart."""
    found = next((k for k, most in enumerate(limits, 1) if beta <= most * (1.0 + EPS)), 4)
    return max(found, 2) if strut else found


def _formula(v, ctx):
    eps = sqrt(250.0 / v["proof_strength"] * v["distance_ratio"])
    limits = [eps * most for most in LIMITS[v["part"], v["buckling_class"], v["welds"]]]
    beta = v["slenderness_parameter"]
    found = section_class(beta, limits, v["member"] == "strut")
    if found == 4:
        ctx.warn("class_4", "The part buckles locally before it yields: use its effective thickness (A-1605).")
    return {
        "section_class": float(found),
        "limit_1": limits[0],
        "limit_2": limits[1],
        "limit_3": limits[2],
        "utilization": beta / limits[2],
        "strength_parameter": eps,
        "relative_slenderness": beta / eps,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cross-section class of aluminium plate parts (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Class 1 to 4 of a part of an aluminium section by Eurocode 9 for beams and struts, for buckling classes A "
            "and B, with and without welds."
        ),
        keywords=(
            "cross-section classification aluminium Eurocode 9",
            "aluminum section class 1 2 3 4",
            "beta1 beta2 beta3 limits aluminium",
            "欧标铝合金 截面分类",
            "EN 1999 截面等级 宽厚比限值",
        ),
        inputs=(
            choice("member", "beam if the part is compressed by bending, strut by an axial force.", "beam", "strut"),
            PART,
            CLASS,
            WELDS,
            positive("slenderness_parameter", "Slenderness parameter of the part (A-1504).", "1", "β"),
            PROOF,
            positive(
                "distance_ratio",
                "Distance from the neutral axis to the most stressed fibre over the distance to this part.",
                "1",
                "z_1/z_2",
                hard_min=1.0,
                hard_min_exclusive=False,
                default=1.0,
                default_reason="The part is taken as the most stressed one, on the safe side.",
            ),
        ),
        outputs=(
            Output("section_class", "Class of the part; 2 stands for 1 or 2 in struts.", "1", "class"),
            Output("limit_1", "Largest parameter of class 1.", "1", "β_1"),
            Output("limit_2", "Largest parameter of class 2.", "1", "β_2"),
            Output("limit_3", "Largest parameter of class 3.", "1", "β_3"),
            Output("utilization", "Parameter over the limit of class 3.", "1", "β/β_3"),
            Output("strength_parameter", "Strength parameter.", "1", "ε", intermediate=True),
            Output("relative_slenderness", "Slenderness over strength parameter.", "1", "β/ε", intermediate=True),
        ),
        formulas=(
            "ε = √(250 MPa/f_o·z_1/z_2)",
            "β ≤ β_1: class 1, β ≤ β_2: class 2, β ≤ β_3: class 3, otherwise class 4",
            "internal, β_1, β_2, β_3 over ε: A 11, 16, 22; A welded 9, 13, 18",
            "internal: B 13, 16.5, 18; B welded 10, 13.5, 15",
            "outstand: A 3, 4.5, 6; A welded 2.5, 4, 5; B 3.5, 4.5, 5; B welded 3, 3.5, 4",
        ),
        assumptions=("A weld across the member at a point held sideways does not count as a weld of the part.",),
        limitations=(
            EN_NOTE,
            "The section takes the highest class of all its parts in compression.",
            "z_1/z_2 above 1 needs the effective section, found in at least two rounds.",
        ),
        sources=(en1999("6.1.4.4 and table 6.2", "Limits of the section classes."),),
        related=("mechanical/A-1504", "mechanical/A-1605", "mechanical/A-3101"),
        formula=_formula,
    )
)
