"""mechanical/A-1505 — section class and local buckling of round aluminium tubes (EN 1999-1-1)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import CLASS, EN_NOTE, LIMITS, PROOF, WELDS, bad, choice, en1999, local_factor, positive
from .a1503_en_section_class import section_class

CALC_ID = "mechanical/A-1505"


def _formula(v, ctx):
    wall = v["thickness"]
    if 2.0 * wall >= v["outer_diameter"]:
        raise bad("The wall is thicker than the radius.", "Check outer_diameter and thickness.")
    middle = v["outer_diameter"] - wall
    beta, eps = 3.0 * sqrt(middle / wall), sqrt(250.0 / v["proof_strength"])
    key = ("internal", v["buckling_class"], v["welds"])
    limits = [eps * most for most in LIMITS[key]]
    found = section_class(beta, limits, v["member"] == "strut")
    share = local_factor(*key, beta / eps)
    if found == 4:
        ctx.warn("class_4", f"The wall buckles locally: {100.0 * share:.0f} % of its thickness counts.")
    return {
        "section_class": float(found),
        "effective_share": share,
        "effective_thickness": share * wall,
        "effective_area": share * pi * middle * wall,
        "slenderness_parameter": beta,
        "largest_ratio": (limits[2] / 3.0) ** 2,
        "limit_3": limits[2],
        "diameter_ratio": middle / wall,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Section class and local buckling of round aluminium tubes (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Class of a round aluminium tube in compression or bending by Eurocode 9, and the share of its wall "
            "thickness that counts if it is slender."
        ),
        keywords=(
            "aluminium round tube classification Eurocode 9",
            "aluminum pipe D/t limit local buckling",
            "circular hollow section aluminium class",
            "欧标铝合金 圆管 截面分类",
            "EN 1999 圆管 径厚比 局部屈曲",
        ),
        inputs=(
            choice("member", "beam for bending, strut for an axial force.", "beam", "strut"),
            positive("outer_diameter", "Outer diameter.", "mm", "D_o"),
            positive("thickness", "Wall thickness.", "mm", "t"),
            CLASS,
            WELDS,
            PROOF,
        ),
        outputs=(
            Output("section_class", "Class of the tube; 2 stands for 1 or 2 in struts.", "1", "class"),
            Output("effective_share", "Share of the thickness that counts.", "1", "ρ_c"),
            Output("effective_thickness", "Thickness that counts.", "mm", "t_eff"),
            Output("effective_area", "Effective area in even compression.", "mm**2", "A_eff"),
            Output("largest_ratio", "Largest D/t that does not buckle locally.", "1", "(D/t)_3"),
            Output("slenderness_parameter", "Slenderness parameter.", "1", "β", intermediate=True),
            Output("limit_3", "Largest parameter of class 3.", "1", "β_3", intermediate=True),
            Output(
                "diameter_ratio", "Diameter to the middle of the wall over thickness.", "1", "D/t", intermediate=True
            ),
        ),
        formulas=(
            "D = D_o − t, β = 3·√(D/t), ε = √(250 MPa/f_o)",
            "class from β/ε with the limits of internal parts (A-1503)",
            "ρ_c = 1 for β ≤ β_3, otherwise C_1/(β/ε) − C_2/(β/ε)²",
            "C_1, C_2 = 32, 220 (A); 29, 198 (A welded, B); 25, 150 (B welded)",
            "t_eff = ρ_c·t, A_eff = π·D·t_eff, (D/t)_3 = (β_3/3)²",
        ),
        assumptions=("The tube is thin: its area is taken as π·D·t.",),
        limitations=(
            EN_NOTE,
            "Dents, holes and point loads on the wall need checks of their own.",
        ),
        sources=(
            en1999("6.1.4.3(5), 6.1.4.4 and 6.1.5", "Slenderness of round tubes, class limits and local buckling."),
        ),
        related=("mechanical/A-1503", "mechanical/A-1605", "mechanical/A-1502"),
        formula=_formula,
    )
)
