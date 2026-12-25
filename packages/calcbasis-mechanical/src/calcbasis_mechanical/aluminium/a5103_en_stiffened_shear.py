"""mechanical/A-5103 — stiffened plating in shear (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, GAMMA_1, PROOF, YOUNG, bad, en1999, load, passes, positive

CALC_ID = "mechanical/A-5103"


def _formula(v, ctx):
    length, width, thickness, proof = v["length"], v["width"], v["thickness"], v["proof_strength"]
    if v["pitch"] > width * (1.0 + EPS):
        raise bad(
            "The stiffener spacing is larger than the plate.", "pitch is the distance between neighbouring stiffeners."
        )
    strength = proof / sqrt(3.0) / v["gamma_m1"]
    gross = width * thickness
    counted = v["net_area"] or gross
    if counted > gross * (1.0 + EPS):
        raise bad("The net area is above the gross area.", "Check net_area.")
    critical = v["critical_stress"]
    if critical is None:
        soft, stiff = YOUNG * thickness**3 / 10.9, YOUNG * v["inertia"] / width
        critical = 32.4 / (thickness * length**2) * (soft * stiff**3) ** 0.25
    local = 0.35 * v["pitch"] / thickness * sqrt(proof / YOUNG)
    overall = sqrt(proof / (sqrt(3.0) * critical))
    factors = min(1.0, 1.15 / (0.9 + local)), min(1.0, 1.5 / (0.5 + overall**2))
    out = {
        "yield_resistance": counted * strength / 1.0e3,
        "buckling_resistance": min(factors) * gross * strength / 1.0e3,
    }
    lowest = min(out.values())
    use = v["shear"] / lowest
    passes(ctx, use, "The plating")
    return {
        "utilization": use,
        "resistance": lowest,
        **out,
        "local_factor": factors[0],
        "overall_factor": factors[1],
        "critical_shear_stress": critical,
        "local_slenderness": local,
        "overall_slenderness": overall,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium plating with many stiffeners in shear (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Shear resistance of an aluminium plate with three or more parallel stiffeners by Eurocode 9: "
            "yielding, buckling between the stiffeners and buckling of the whole field."
        ),
        keywords=(
            "multi-stiffened plating shear aluminium Eurocode 9",
            "stiffened panel shear buckling aluminum",
            "EN 1999 6.6.5 stiffened plate shear",
            "铝合金 多道加劲板 受剪",
            "多道加劲肋 铝板 抗剪 承载力",
        ),
        inputs=(
            load("shear", "Design shear force across the width b, at the end of the stiffeners.", "kN", "V_Ed"),
            positive("length", "Length of the stiffeners between cross supports.", "mm", "L"),
            positive("width", "Width across the stiffeners between held edges.", "mm", "b"),
            positive("thickness", "Thickness of the plate.", "mm", "t"),
            positive("pitch", "Distance between neighbouring stiffeners.", "mm", "p"),
            positive(
                "inertia",
                (
                    "Second moment of area of the plate and all stiffeners over the width b, for bending out of the "
                    "plane."
                ),
                "mm**4",
                "I_y",
            ),
            positive(
                "net_area",
                ("Net area b·t less holes, with ρ_o in soft zones. Holes below 20 % of the area may be ignored."),
                "mm**2",
                "A_net",
                required=False,
            ),
            positive(
                "critical_stress",
                (
                    "Your own elastic shear buckling stress of the whole field, for example from A-5104. It helps "
                    "if L is much larger than b."
                ),
                "MPa",
                "τ_cr,own",
                required=False,
            ),
            PROOF,
            GAMMA_1,
        ),
        outputs=(
            Output("utilization", "Load over resistance; at most 1.", "1", "U"),
            Output("resistance", "Lowest resistance.", "kN", "V_Rd"),
            Output("yield_resistance", "Resistance to yielding.", "kN", "V_y,Rd"),
            Output("buckling_resistance", "Resistance to shear buckling.", "kN", "V_b,Rd"),
            Output("local_factor", "Factor for buckling between stiffeners.", "1", "ρ_l"),
            Output("overall_factor", "Factor for buckling of the whole field.", "1", "ρ_g"),
            Output("critical_shear_stress", "Elastic shear buckling stress of the whole field.", "MPa", "τ_cr"),
            Output("local_slenderness", "Slenderness of the plate between stiffeners.", "1", "λ_l"),
            Output("overall_slenderness", "Slenderness of the whole field.", "1", "λ_g"),
        ),
        formulas=(
            "V_y,Rd = A_net·f_o/(√3·γ_M1)",
            "B_y = E·t³/10.9, B_x = E·I_y/b",
            "τ_cr = 32.4/(t·L²)·(B_y·B_x³)^0.25",
            "λ_l = 0.35·p/t·√(f_o/E), ρ_l = 1.15/(0.9 + λ_l) ≤ 1",
            "λ_g = √(f_o/(√3·τ_cr)), ρ_g = 1.5/(0.5 + λ_g²) ≤ 1",
            "V_b,Rd = min(ρ_l; ρ_g)·b·t·f_o/(√3·γ_M1)",
            "U = V_Ed/min(V_y,Rd; V_b,Rd)",
        ),
        assumptions=(
            "The stiffeners and the plate are joined to the framing at both ends.",
            "The stiffeners run through at any cross stiffener.",
            ("The shear flow is the same along all edges, so the force along the length is L/b times as large."),
        ),
        limitations=(
            EN_NOTE,
            "With L much larger than b the formula for τ_cr is on the safe side.",
            "For corrugated or hollow panels take τ_cr from A-5104.",
            "With compression or bending at the same time, a combined check is needed.",
        ),
        sources=(en1999("6.6.5, 6.5.5(2) and 6.8.2", "Multi-stiffened plating in shear."),),
        related=(
            "mechanical/A-5104",
            "mechanical/A-5101",
            "mechanical/A-5003",
        ),
        formula=_formula,
    )
)
