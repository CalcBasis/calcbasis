"""mechanical/A-5003 — flat aluminium plates in shear (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, GAMMA_1, PROOF, bad, en1999, load, passes, positive, shear_coefficient

CALC_ID = "mechanical/A-5003"


def _formula(v, ctx):
    length, width, thickness, strength = v["length"], v["width"], v["thickness"], v["proof_strength"]
    if width > length * (1.0 + EPS):
        raise bad("The width must be the shorter side.", "Swap length and width.")
    beta, eps = width / thickness, sqrt(250.0 / strength)
    shear = strength / sqrt(3.0) / v["gamma_m1"] / 1.0e3
    gross = width * thickness
    counted = v["net_area"] or gross
    if counted > gross * (1.0 + EPS):
        raise bad("The net area is above the gross area.", "Check net_area.")
    out = {"yield_resistance": counted * shear}
    factor = shear_coefficient(length, width)
    if beta > 39.0 * eps * (1.0 + EPS):
        share = min(17.0 * eps * sqrt(factor) / beta, factor * 430.0 * eps**2 / beta**2, 1.0)
        out["buckling_resistance"] = share * gross * shear
        out["buckling_factor"] = share
    lowest = min(out["yield_resistance"], out.get("buckling_resistance", out["yield_resistance"]))
    use = v["shear"] / lowest
    passes(ctx, use, "The plate")
    return {
        "utilization": use,
        "resistance": lowest,
        **out,
        "shear_coefficient": factor,
        "slenderness_parameter": beta,
        "slenderness_limit": 39.0 * eps,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Flat aluminium plates in shear (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Shear resistance of an unstiffened rectangular aluminium plate held along all four edges, by "
            "Eurocode 9, for yielding and shear buckling."
        ),
        keywords=(
            "unstiffened plate shear aluminium Eurocode 9",
            "shear buckling flat plate aluminum v1 k tau",
            "EN 1999 6.5.5 plate in shear",
            "铝合金 无加劲板 受剪",
            "欧标 铝板 剪切屈曲",
        ),
        inputs=(
            load("shear", "Design shear force along the shorter side.", "kN", "V_Ed"),
            positive("length", "Longer side.", "mm", "a"),
            positive("width", "Shorter side.", "mm", "b"),
            positive("thickness", "Thickness.", "mm", "t"),
            positive(
                "net_area",
                ("Net area b·t less holes, with ρ_o in soft zones. Holes below 20 % of the area may be ignored."),
                "mm**2",
                "A_net",
                required=False,
            ),
            PROOF,
            GAMMA_1,
        ),
        outputs=(
            Output("utilization", "Load over resistance; at most 1.", "1", "U"),
            Output("resistance", "Lowest resistance.", "kN", "V_Rd"),
            Output("yield_resistance", "Resistance to yielding.", "kN", "V_y,Rd"),
            Output("buckling_resistance", "Resistance to shear buckling, for slender plates.", "kN", "V_b,Rd"),
            Output("buckling_factor", "Factor for shear buckling.", "1", "v_1"),
            Output("shear_coefficient", "Shear buckling coefficient.", "1", "k_τ"),
            Output("slenderness_parameter", "Shorter side over thickness.", "1", "β"),
            Output("slenderness_limit", "Limit above which the plate is slender.", "1", "39·ε"),
        ),
        formulas=(
            "β = b/t, ε = √(250 MPa/f_o), slender if β > 39·ε",
            "V_y,Rd = A_net·f_o/(√3·γ_M1)",
            "k_τ = 5.34 + 4.00·(b/a)²",
            "v_1 = 17·t·ε·√k_τ/b, at most k_τ·430·t²·ε²/b² and 1",
            "V_b,Rd = v_1·b·t·f_o/(√3·γ_M1)",
            "U = V_Ed/min(V_y,Rd; V_b,Rd)",
        ),
        assumptions=(
            ("The shear flow is the same along all four edges, so the force on the longer side is a/b times as large."),
        ),
        limitations=(
            EN_NOTE,
            "Tension field action is left out. With stiff edge members use A-5203.",
            "With compression or bending use A-5004.",
        ),
        sources=(en1999("6.5.5", "Unstiffened plates under shear."),),
        related=(
            "mechanical/A-5001",
            "mechanical/A-5004",
            "mechanical/A-5203",
        ),
        formula=_formula,
    )
)
