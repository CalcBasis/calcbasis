"""mechanical/A-1004 — partial factors and design strengths of aluminium (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, bad, choice, en1999, positive

CALC_ID = "mechanical/A-1004"

# clause 6.1.3 and table 8.1
FACTORS = {
    "section_yielding": 1.10,
    "member_buckling": 1.10,
    "section_fracture": 1.25,
    "bolt": 1.25,
    "rivet": 1.25,
    "plate_bearing": 1.25,
    "pin": 1.25,
    "pin_serviceability": 1.0,
    "weld": 1.25,
    "slip_serviceability": 1.1,
    "slip_ultimate": 1.25,
    "adhesive": 3.0,
}


def _formula(v, ctx):
    check, given = v["check"], v["national_factor"]
    factor = given or FACTORS[check]
    if check == "adhesive" and factor < 3.0 * (1.0 - EPS):
        raise bad("The factor for bonded joints is below 3.0.", "The code asks for at least 3.0.")
    design = v["characteristic_strength"] / factor
    return {
        "partial_factor": factor,
        "design_strength": design,
        "design_shear_strength": design / sqrt(3.0),
        "recommended_factor": FACTORS[check],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Partial factors and design strengths of aluminium (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Recommended partial factor of Eurocode 9 for each kind of check of an aluminium member or joint, and the "
            "design strength that follows from the characteristic strength."
        ),
        keywords=(
            "Eurocode 9 partial factor aluminium",
            "gamma M1 gamma M2 aluminum",
            "aluminium design strength EN 1999",
            "欧标铝合金 分项系数",
            "EN 1999 铝合金 设计强度",
        ),
        inputs=(
            choice("check", "Kind of check that the strength is for.", *FACTORS),
            positive(
                "characteristic_strength",
                "Characteristic strength for this check: the proof strength for yielding and buckling, the tensile "
                "strength for fracture, bolts and bearing, the weld metal strength for welds.",
                "MPa",
                "f_k",
            ),
            positive(
                "national_factor",
                "Partial factor of your national annex.",
                "1",
                "γ_NA",
                hard_min=1.0,
                hard_min_exclusive=False,
                hard_max=10.0,
                required=False,
            ),
        ),
        outputs=(
            Output("partial_factor", "Partial factor used.", "1", "γ_M"),
            Output("design_strength", "Design strength.", "MPa", "f_d"),
            Output("design_shear_strength", "Design strength in shear, von Mises.", "MPa", "f_vd"),
            Output("recommended_factor", "Recommended value of the code.", "1", "γ_rec", intermediate=True),
        ),
        formulas=(
            "γ_M = γ_NA if given, otherwise γ_rec",
            "γ_rec = 1.10 (yielding, buckling), 1.25 (fracture, bolts, rivets, bearing, pins, welds)",
            "γ_rec = 1.1 (slip, service) or 1.25 (slip, ultimate), 1.0 (pins, service), 3.0 (bonded)",
            "f_d = f_k/γ_M, f_vd = f_d/√3",
        ),
        assumptions=("Without a national value, the recommended value of the code applies.",),
        limitations=(
            EN_NOTE,
            "For slip and for bolts in shear the strength formula has factors of its own; only the partial factor "
            "carries over (A-6101).",
        ),
        sources=(en1999("6.1.3, table 6.1 and table 8.1", "Recommended partial factors for members and joints."),),
        related=("mechanical/A-2002", "mechanical/A-6101", "mechanical/A-6405"),
        formula=_formula,
    )
)
