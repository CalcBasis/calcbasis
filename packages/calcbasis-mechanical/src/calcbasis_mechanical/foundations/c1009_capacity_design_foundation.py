"""mechanical/C-1009 — Design forces of a foundation in an earthquake (Eurocode 8)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import en1998_1, not_negative, positive, zero

CALC_ID = "mechanical/C-1009"
SCOPE = "Follows Eurocode 8 with its recommended values. The National Annex may set others."


def _formula(v, ctx):
    kind, q = v["structure"], v["behaviour_factor"]
    rows = v["zones"]
    if kind == "low_dissipative":
        omega = gamma = 1.0
        if q > 1.5 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a behaviour factor above 1.5 is not a low-dissipative design.",
                hint="Choose the structure type. The capacity rule then applies.",
            )
    elif kind == "common_simple":
        omega, gamma = 1.0, 1.4
    else:
        if rows is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: this structure needs zones, the resistances and earthquake effects of the parts that yield.",
                hint="For a foundation under several columns or walls, structure common_simple needs no zones.",
            )
        if any(r["effect"] <= 0.0 for r in rows):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: every zone needs an earthquake effect above zero.",
                hint="Leave out zones that the earthquake does not load.",
            )
        gamma = 1.0 if q <= 3.0 * (1.0 + 1e-9) else 1.2
        ratio = min(r["resistance"] / r["effect"] for r in rows)
        if ratio < 1.0 - 1e-9:
            ctx.warn(
                "weak_zone",
                f"A yielding part has only {100.0 * ratio:.4g} % of the resistance it needs. Strengthen it first.",
            )
        omega = min(ratio, q)
        if ratio > q:
            ctx.warn(
                "ratio_limited",
                f"The ratio of resistance to effect is {ratio:.4g}; the code limits it to the behaviour factor {q:g}.",
            )
    factor = gamma * omega
    push = factor * v["seismic_axial"]
    low = v["gravity_axial"] - push
    if low < 0.0:
        ctx.warn("uplift", f"The earthquake lifts the foundation with {-low:.4g} kN.")
    return {
        "amplification": factor,
        "overstrength_ratio": omega,
        "overstrength_factor": gamma,
        "axial_max": v["gravity_axial"] + push,
        "axial_min": low,
        "design_moment": v["gravity_moment"] + factor * v["seismic_moment"],
        "design_shear": v["gravity_shear"] + factor * v["seismic_shear"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design forces of a foundation in an earthquake (Eurocode 8)",
        version="1.0.0",
        summary="Raises the earthquake forces on a foundation so that the structure above yields first, by the capacity design rule of EN 1998-1, 4.4.2.6.",
        keywords=(
            "capacity design",
            "foundation overstrength",
            "overstrength factor",
            "seismic design of foundations",
            "action effects on foundation",
            "behaviour factor",
            "能力设计",
            "超强系数",
            "基础抗震内力",
            "基础内力放大",
            "地震作用效应组合",
            "Eurocode 8",
        ),
        inputs=(
            Param(
                "structure",
                "What stands on the foundation: wall_or_frame_column takes moments in zones, braced_frame the tension of the diagonals, eccentric_braced the forces of the links, common_simple is one foundation below several columns or walls with the simple rule, low_dissipative a structure designed with q up to 1.5.",
                kind="choice",
                choices=(
                    "wall_or_frame_column",
                    "braced_frame",
                    "eccentric_braced",
                    "common_simple",
                    "low_dissipative",
                ),
            ),
            Param(
                "behaviour_factor",
                "Behaviour factor q of the structure (L-7107).",
                symbol="q",
                hard_min=1.0,
                hard_max=8.0,
            ),
            Param(
                "zones",
                "Parts that yield: the wall or column foot in both main directions, or all tension diagonals or links. Use one unit for resistance and effect.",
                kind="table",
                min_rows=1,
                max_rows=60,
                required=False,
                fields=(
                    positive(
                        "resistance", "Design resistance of this part: moment, or axial or shear force.", "1", "R_d"
                    ),
                    not_negative(
                        "effect", "Effect of the design earthquake on this part, in the same unit.", "1", "E_d"
                    ),
                ),
            ),
            not_negative(
                "gravity_axial",
                "Axial force of the loads that act together with the earthquake, compression.",
                "kN",
                "N_G",
            ),
            not_negative("seismic_axial", "Axial force of the design earthquake, without its sign.", "kN", "N_E"),
            zero(
                "gravity_moment",
                "Moment of the loads that act together with the earthquake.",
                "kN*m",
                "M_G",
                "no moment from these loads",
            ),
            zero("seismic_moment", "Moment of the design earthquake.", "kN*m", "M_E", "no moment"),
            zero(
                "gravity_shear",
                "Shear force of the loads that act together with the earthquake.",
                "kN",
                "V_G",
                "no shear from these loads",
            ),
            zero("seismic_shear", "Shear force of the design earthquake.", "kN", "V_E", "no shear"),
        ),
        outputs=(
            Output("amplification", "Factor on the earthquake effects.", "1", "γ_Ω"),
            Output("overstrength_ratio", "Smallest ratio of resistance to effect, at most q.", "1", "Ω"),
            Output("overstrength_factor", "Overstrength factor.", "1", "γ_Rd"),
            Output("axial_max", "Largest design axial force.", "kN", "N_max"),
            Output("axial_min", "Smallest design axial force; negative means uplift.", "kN", "N_min"),
            Output("design_moment", "Design moment.", "kN*m", "M_Fd"),
            Output("design_shear", "Design shear force.", "kN", "V_Fd"),
        ),
        formulas=(
            "Ω = min(R_di/E_di) ≤ q",
            "γ_Rd = 1.0 for q ≤ 3, else 1.2",
            "γ_Ω = γ_Rd·Ω; common foundation: 1.4",
            "N_max = N_G + γ_Ω·N_E, N_min = N_G − γ_Ω·N_E",
            "M_Fd = M_G + γ_Ω·M_E, V_Fd = V_G + γ_Ω·V_E",
        ),
        assumptions=(
            "The moment and the shear force of the loads and of the earthquake act in the same direction.",
            "The axial force of the earthquake can press or lift.",
        ),
        limitations=(
            SCOPE,
            "The forces need not be larger than those of an elastic response with q = 1. The calculation does not use this limit.",
            "For a common foundation the zones of the wall or column with the largest shear force may be used in place of the simple rule.",
            "The check of the soil and of the concrete follows EN 1998-5 and EN 1998-1, 5.8.",
        ),
        sources=(
            en1998_1("4.4.2.6, equation 4.30", "Capacity design rule, factors and the rule for common foundations."),
        ),
        related=(
            "mechanical/L-7107",
            "mechanical/C-2509",
            "mechanical/C-2510",
        ),
        formula=_formula,
    )
)
