"""mechanical/A-3101 — bending resistance of aluminium sections (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import (
    EN_NOTE,
    EPS,
    GAMMA_1,
    GAMMA_2,
    PROOF,
    ULTIMATE,
    WELDS,
    bad,
    check_strengths,
    choice,
    en1999,
    load,
    need,
    passes,
    positive,
)

CALC_ID = "mechanical/A-3101"


def _formula(v, ctx):
    check_strengths(v)
    welded, elastic, plastic = v["welds"] == "yes", v["elastic_modulus"], v["plastic_modulus"]
    if plastic is not None and plastic < elastic * (1.0 - EPS):
        raise bad("The plastic modulus is below the elastic one.", "Check the two section moduli.")
    kind = v["section_class"]
    if kind == "4":
        shape = need(v, "effective_modulus", "Class 4", "Work it out with the thicknesses of A-1605.") / elastic
    elif kind == "3":
        base = need(v, "elastic_modulus_haz", "A welded section of class 3") / elastic if welded else 1.0
        shape = base
        parts = (v["slenderness_parameter"], v["limit_2"], v["limit_3"])
        if None not in parts:
            beta, second, third = parts
            if not second * (1.0 - EPS) <= beta <= third * (1.0 + EPS) or second >= third:
                raise bad("The part is not in class 3.", "Class 3 has β_2 < β ≤ β_3 (A-1503).")
            full = "plastic_modulus_haz" if welded else "plastic_modulus"
            top = need(v, full, "The better value for class 3") / elastic
            shape = base + (third - beta) / (third - second) * (top - base)
        elif any(p is not None for p in parts):
            raise bad("Only some of slenderness_parameter, limit_2 and limit_3 are given.", "Enter all three or none.")
    else:
        name = "plastic_modulus_haz" if welded else "plastic_modulus"
        shape = need(v, name, "Class 1 or 2") / elastic
    if plastic is not None and shape > plastic / elastic * (1.0 + EPS):
        raise bad("The reduced section modulus is above the plastic one.", "Check the section moduli.")
    yielding = shape * elastic * v["proof_strength"] / v["gamma_m1"] / 1.0e6
    out, lowest = {"yield_resistance": yielding}, yielding
    if v["net_modulus"] is not None:
        out["net_resistance"] = v["net_modulus"] * v["ultimate_strength"] / v["gamma_m2"] / 1.0e6
        lowest = min(lowest, out["net_resistance"])
    use = v["moment"] / lowest
    passes(ctx, use, "The section")
    return {"utilization": use, "resistance": lowest, "shape_factor": shape, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Bending resistance of aluminium sections (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Shape factor and bending resistance of an aluminium section of class 1 to 4 by Eurocode 9, with welds "
            "along the member and with holes."
        ),
        keywords=(
            "aluminium beam bending resistance Eurocode 9",
            "shape factor alpha aluminum section class",
            "M Rd aluminium extrusion EN 1999",
            "欧标铝合金 受弯承载力",
            "EN 1999 铝梁 形状系数",
        ),
        inputs=(
            load("moment", "Design bending moment.", "kN*m", "M_Ed"),
            choice("section_class", "Class of the section (A-1503).", "1", "2", "3", "4"),
            WELDS,
            positive("elastic_modulus", "Elastic section modulus of the gross section.", "mm**3", "W_el"),
            positive(
                "plastic_modulus", "Plastic section modulus of the gross section.", "mm**3", "W_pl", required=False
            ),
            positive(
                "elastic_modulus_haz",
                "Elastic section modulus with soft zones counted with ρ_o, class 3.",
                "mm**3",
                "W_el,h",
                required=False,
            ),
            positive(
                "plastic_modulus_haz",
                "Plastic section modulus with soft zones counted with ρ_o.",
                "mm**3",
                "W_pl,h",
                required=False,
            ),
            positive(
                "effective_modulus",
                "Class 4: elastic modulus with the smaller thicknesses for local buckling and soft zones.",
                "mm**3",
                "W_eff",
                required=False,
            ),
            positive("slenderness_parameter", "Class 3: parameter of the critical part.", "1", "β", required=False),
            positive("limit_2", "Class 3: limit β_2 of the same part.", "1", "β_2", required=False),
            positive("limit_3", "Class 3: limit β_3 of the same part.", "1", "β_3", required=False),
            positive(
                "net_modulus",
                "Elastic modulus of the net section at holes; soft metal counts with ρ_u.",
                "mm**3",
                "W_net",
                required=False,
            ),
            PROOF,
            ULTIMATE,
            GAMMA_1,
            GAMMA_2,
        ),
        outputs=(
            Output("utilization", "Utilization.", "1", "U"),
            Output("resistance", "Bending resistance.", "kN*m", "M_Rd"),
            Output("shape_factor", "Shape factor on the elastic modulus.", "1", "α"),
            Output("yield_resistance", "Resistance to yielding or local buckling.", "kN*m", "M_o,Rd"),
            Output("net_resistance", "Resistance to fracture at holes.", "kN*m", "M_u,Rd"),
        ),
        formulas=(
            "class 1, 2: α = W_pl/W_el, welded W_pl,h/W_el",
            "class 3: α = α_e + r·(α_p − α_e), r = (β_3 − β)/(β_3 − β_2), or r = 0 without β",
            "α_e = 1, α_p = W_pl/W_el; welded α_e = W_el,h/W_el, α_p = W_pl,h/W_el",
            "class 4: α = W_eff/W_el",
            "M_o,Rd = α·W_el·f_o/γ_M1, M_u,Rd = W_net·f_u/γ_M2",
            "M_Rd = min(M_o,Rd, M_u,Rd), U = M_Ed/M_Rd",
        ),
        assumptions=("The critical part of a class 3 section is the one with the lowest β_2/β.",),
        limitations=(
            EN_NOTE,
            "Bending about one main axis. The beam can also buckle sideways: use A-3102.",
            "Large shear lowers the resistance: use A-3403.",
        ),
        sources=(en1999("6.2.5 and table 6.4", "Shape factors and bending resistance."),),
        related=("mechanical/A-1503", "mechanical/A-3102", "mechanical/A-3403"),
        formula=_formula,
    )
)
