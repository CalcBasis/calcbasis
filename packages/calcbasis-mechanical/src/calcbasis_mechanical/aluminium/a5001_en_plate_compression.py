"""mechanical/A-5001 — flat aluminium plates under compression in their plane (EN 1999-1-1)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import (
    CLASS,
    EN_NOTE,
    EPS,
    FLEXURAL,
    GAMMA_1,
    GAMMA_2,
    LIMITS,
    PROOF,
    RHO_O,
    ULTIMATE,
    WELDS,
    YOUNG,
    bad,
    check_strengths,
    choice,
    en1999,
    load,
    local_factor,
    need,
    optional,
    passes,
    positive,
    reduction,
)

CALC_ID = "mechanical/A-5001"


def _formula(v, ctx):
    check_strengths(v)
    width, thickness, strength = v["width"], v["thickness"], v["proof_strength"]
    beta, eps = width / thickness, sqrt(250.0 / strength)
    key = (v["part"], v["buckling_class"], v["welds"])
    _, second, third = LIMITS[key]
    found = 2.0 if beta <= second * eps * (1.0 + EPS) else 3.0 if beta <= third * eps * (1.0 + EPS) else 4.0
    plate = local_factor(*key, beta / eps)
    relative = 3.5 * v["length"] / thickness / pi * sqrt(strength / YOUNG)
    column = reduction(relative, *FLEXURAL[v["buckling_class"]])
    share = max(plate, column)
    soft = v["haz_width"]
    if soft > width * (1.0 + EPS):
        raise bad("The soft zone is wider than the plate.", "Check haz_width.")
    weak = 1.0 if soft == 0.0 else need(v, "haz_proof_factor", "A plate with a soft zone")
    counted = thickness * (share * (width - soft) + min(share, weak) * soft)
    out = {"yield_resistance": counted * strength / v["gamma_m1"] / 1.0e3}
    if v["net_area"] is not None:
        out["net_resistance"] = v["net_area"] * v["ultimate_strength"] / v["gamma_m2"] / 1.0e3
    lowest = min(out.values())
    use = v["force"] / lowest
    passes(ctx, use, "The plate")
    return {
        "utilization": use,
        "resistance": lowest,
        **out,
        "effective_area": counted,
        "buckling_factor": share,
        "plate_factor": plate,
        "column_reduction": column,
        "section_class": found,
        "slenderness_parameter": beta,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Flat aluminium plates in compression (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Resistance of an unstiffened rectangular aluminium plate that is pressed in its plane, by "
            "Eurocode 9. Short plates may use column buckling if that gives more."
        ),
        keywords=(
            "unstiffened plate compression aluminium Eurocode 9",
            "plate buckling aluminum b/t effective area",
            "EN 1999 6.5.2 plate uniform compression",
            "铝合金 无加劲板 均匀受压",
            "欧标 铝板 面内受压 屈曲",
        ),
        inputs=(
            load("force", "Design compression force on the plate.", "kN", "N_Ed"),
            positive("length", "Length in the direction of the force.", "mm", "a"),
            positive("width", "Width across the force.", "mm", "b"),
            positive("thickness", "Thickness.", "mm", "t"),
            choice("part", "internal if both long edges are held, outstand if one is free.", "internal", "outstand"),
            CLASS,
            WELDS,
            load(
                "haz_width",
                "Total width of the soft zones of lengthwise welds.",
                "mm",
                "b_haz",
                default=0.0,
                default_reason="No lengthwise welds.",
            ),
            optional(RHO_O),
            positive(
                "net_area", "Net area at holes and welds, with ρ_u in soft zones.", "mm**2", "A_net", required=False
            ),
            PROOF,
            ULTIMATE,
            GAMMA_1,
            GAMMA_2,
        ),
        outputs=(
            Output("utilization", "Load over resistance; at most 1.", "1", "U"),
            Output("resistance", "Lowest resistance.", "kN", "N_Rd"),
            Output("yield_resistance", "Resistance to yielding and buckling.", "kN", "N_o,Rd"),
            Output("net_resistance", "Resistance at holes and welds.", "kN", "N_u,Rd"),
            Output("effective_area", "Effective area.", "mm**2", "A_eff"),
            Output("buckling_factor", "Factor on the thickness.", "1", "ρ_c"),
            Output("plate_factor", "Factor for plate buckling.", "1", "ρ_p"),
            Output("column_reduction", "Reduction factor for column buckling.", "1", "χ"),
            Output("section_class", "Class of the plate; 2 stands for 1 or 2.", "1", "class"),
            Output("slenderness_parameter", "Width over thickness.", "1", "β", intermediate=True),
        ),
        formulas=(
            "β = b/t, ε = √(250 MPa/f_o), ρ_p from β/ε as in A-1605",
            "χ from the column curve with λ_rel = 3.5·a/(π·t)·√(f_o/E)",
            "ρ_c = max(ρ_p; χ)",
            "A_eff = t·(ρ_c·(b − b_haz) + min(ρ_c; ρ_o)·b_haz)",
            "N_o,Rd = A_eff·f_o/γ_M1, N_u,Rd = A_net·f_u/γ_M2",
            "U = N_Ed/min(N_o,Rd; N_u,Rd)",
        ),
        assumptions=("The loaded edges are hinged. The force is spread evenly over the width.",),
        limitations=(
            EN_NOTE,
            (
                "The code calls 3.5·a/t the slenderness parameter. It is the slenderness of a strip (√12·a/t), "
                "so it is made relative with f_o and E here."
            ),
            "Welds at the loaded edges count only in the net area.",
            "With bending or shear in the plane use A-5004.",
        ),
        sources=(en1999("6.5.2", "Unstiffened plates under uniform compression."),),
        related=(
            "mechanical/A-5002",
            "mechanical/A-5003",
            "mechanical/A-5004",
        ),
        formula=_formula,
    )
)
