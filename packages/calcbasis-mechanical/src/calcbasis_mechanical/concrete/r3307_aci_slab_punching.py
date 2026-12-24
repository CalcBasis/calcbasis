"""mechanical/R-3307 — Punching of a slab with moment transfer and shear steel (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._aci import (
    FC,
    FY_TIE,
    PSI,
    SCOPE_CODES,
    SHEAR,
    aci318,
    check_depth,
    check_range,
    root_stress,
    tie_yield,
)
from ._beam import (
    need_together,
)

CALC_ID = "mechanical/R-3307"
SPREAD = {"inner": 40.0, "edge": 30.0, "corner": 20.0}


def _formula(v, ctx):
    f, d, h, where = v["concrete_strength"], v["effective_depth"], v["height"], v["column_place"]
    check_range("aci318_95", f, None, CALC_ID)
    check_depth(d, h, CALC_ID)
    c1, c2 = v["column_along"], v["column_across"]
    b1 = c1 + (d if where == "inner" else d / 2.0)
    b2 = c2 + (d / 2.0 if where == "corner" else d)
    twin = 1.0 if where == "corner" else 2.0  # sides along the moment
    fronts = 2.0 if where == "inner" else 1.0  # sides across it
    around = twin * b1 + fronts * b2
    near = b1 / 2.0 if where == "inner" else twin * b1**2 / 2.0 / around
    polar = twin * (d * b1**3 / 12.0 + b1 * d**3 / 12.0 + b1 * d * (b1 / 2.0 - near) ** 2)
    polar += b2 * d * near**2 + (fronts - 1.0) * b2 * d * (b1 - near) ** 2
    root = root_stress(f)
    long_side = max(c1, c2) / min(c1, c2)
    parts = (2.0 + 4.0 / long_side, SPREAD[where] * d / around + 2.0, 4.0)
    factor = min(parts)
    stress = factor * root
    pressure = v["mean_prestress"]
    if pressure is not None:
        if where != "inner":
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the prestress counts only at inner columns, at least 4·h away from an edge.",
                hint="Leave mean_prestress out (11.12.2.2).",
            )
        if not 125.0 * PSI * (1.0 - 1e-3) <= pressure <= 500.0 * PSI * (1.0 + 1e-3):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the mean prestress must be 125 to 500 psi (0.862 to 3.447 MPa) in each direction.",
                hint="Leave mean_prestress out below this range (11.12.2.2).",
            )
        factor = min(3.5, 40.0 * d / around + 1.5)
        stress = factor * root_stress(min(f, 5000.0 * PSI)) + 0.3 * pressure + v["tendon_shear"] * 1000.0 / (around * d)
    elif v["tendon_shear"] > 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: tendon_shear needs mean_prestress.",
            hint="Give the mean prestress in the concrete too.",
        )
    plain = stress
    force = v["shear_force"] * 1000.0
    basic = 1.0 / (1.0 + 2.0 / 3.0 * math.sqrt(b1 / b2))
    bent = basic
    use_plain = force / (SHEAR * plain * around * d)
    if v["raise_transfer"] == "yes":
        if pressure is not None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the share of bending must not be raised in prestressed slabs (13.5.3.3).",
                hint="Choose raise_transfer no.",
            )
        most = {"inner": 0.4, "edge": 0.75, "corner": 0.5}[where]
        if use_plain > most * (1.0 + 1e-9):
            ctx.warn(
                "share_not_raised",
                f"The shear force is above {most:g} of the design strength of the concrete, so the share of bending stays as it is.",
            )
        else:
            bent = min(1.25 * basic, 1.0) if where == "inner" else 1.0
            ctx.warn(
                "limit_slab_steel",
                "This share needs a steel ratio of at most 0.375 of the balanced one within the width b_f (13.5.3.3).",
            )
    moment = v["moment"] * 1e6
    direct = force / (around * d)
    front = direct + (1.0 - bent) * moment * near / polar
    back = direct - (1.0 - bent) * moment * (b1 - near) / polar
    largest = max(front, abs(back))
    area, spacing = v["stirrup_area"], v["stirrup_spacing"]
    result = {}
    if need_together(
        CALC_ID,
        "Give stirrup_area and stirrup_spacing together, or leave both out.",
        stirrup_area=area,
        stirrup_spacing=spacing,
    ):
        steel = area * tie_yield(v["tie_strength"]) / (around * spacing)
        stress = min(min(plain, 2.0 * root) + steel, 6.0 * root)
        result["outer_perimeter"] = force / (SHEAR * 2.0 * root * d)
        if spacing > d / 2.0 * (1.0 + 1e-9):
            ctx.warn("spacing_too_large", "The stirrups should be at most d/2 apart (11.5.4).")
        if stress <= plain * (1.0 + 1e-9):
            ctx.warn(
                "stirrups_do_not_help", "With stirrups the concrete counts only half, so these stirrups give no gain."
            )
            stress = max(stress, plain)
    use = 100.0 * largest / (SHEAR * stress)
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("shear_too_high", f"The shear stress uses {use:.4g} % of the design strength.")
    return {
        "utilization": use,
        "shear_stress": largest,
        "design_strength": SHEAR * stress,
        "direct_stress": direct,
        "far_stress": back,
        "concrete_strength_stress": SHEAR * plain,
        "strength_factor": factor,
        "perimeter": around,
        "polar_property": polar,
        "face_distance": near,
        "bending_share": bent,
        "bending_moment": bent * v["moment"],
        "bending_width": c2 + 3.0 * h if where == "inner" else c2 + (1.5 if where == "corner" else 3.0) * h,
        **result,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Punching of a slab with moment transfer and shear steel (ACI 318-95)",
        version="1.0.0",
        summary="Two-way shear of a slab at an inner, edge or corner column with a moment that passes into the column, without or with stirrups, also for prestressed slabs, to ACI 318-95, 11.12 and 13.5.3.",
        keywords=(
            "punching shear",
            "two-way shear",
            "slab column connection",
            "unbalanced moment",
            "moment transfer",
            "edge column",
            "stirrups in slab",
            "prestressed slab",
            "flat plate",
            "ACI 318",
            "冲切",
            "板柱节点",
            "不平衡弯矩",
            "美标冲切",
            "冲切箍筋",
            "边柱",
            "预应力板冲切",
        ),
        inputs=(
            Param(
                "column_place",
                "Place of the column. An edge column has the free edge across the moment, behind the column.",
                kind="choice",
                choices=("inner", "edge", "corner"),
            ),
            positive("shear_force", "Factored shear force that passes into the column.", "kN", "V_u"),
            zero(
                "moment",
                "Factored moment that passes into the column, about the centroid of the critical section.",
                "kN*m",
                "M_u",
                "no moment",
            ),
            positive(
                "column_along", "Side of the column in the direction of the span whose moment is given.", "mm", "c_1"
            ),
            positive("column_across", "The other side of the column.", "mm", "c_2"),
            positive("height", "Thickness of the slab.", "mm", "h"),
            positive("effective_depth", "Mean effective depth of the two layers.", "mm", "d"),
            FC,
            positive("stirrup_area", "Area of all stirrup legs on one line around the column.", "mm**2", "A_v", False),
            positive("stirrup_spacing", "Distance between these lines.", "mm", "s", False),
            FY_TIE,
            positive(
                "mean_prestress",
                "Mean compression from the prestress after all losses, the mean of both directions.",
                "MPa",
                "f_pc",
                False,
            ),
            zero(
                "tendon_shear",
                "Vertical part of the prestress forces that cross the critical section.",
                "kN",
                "V_p",
                "flat tendons",
            ),
            Param(
                "raise_transfer",
                "Whether to let more of the moment pass by bending, where the shear is small enough (13.5.3.3).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the basic share",
            ),
        ),
        outputs=(
            Output("utilization", "Largest shear stress over the design strength.", "percent", "η"),
            Output("shear_stress", "Largest shear stress.", "MPa", "v_u"),
            Output("design_strength", "Design shear strength with φ = 0.85.", "MPa", "φv_n"),
            Output("direct_stress", "Shear stress from the force alone.", "MPa", "v_0"),
            Output("far_stress", "Shear stress at the far side of the critical section.", "MPa", "v_b"),
            Output("concrete_strength_stress", "Design strength without stirrups.", "MPa", "φv_c"),
            Output("strength_factor", "Factor of √f_ck that governs.", "1", "k"),
            Output("perimeter", "Length of the critical section, d/2 around the column.", "mm", "b_o"),
            Output(
                "polar_property", "Property of the critical section like a polar moment of inertia.", "mm**4", "J_c"
            ),
            Output("face_distance", "From the centroid to the front of the critical section.", "mm", "c_AB"),
            Output("bending_share", "Share of the moment that passes by bending.", "1", "γ_f"),
            Output("bending_moment", "Moment for the slab steel near the column.", "kN*m", "M_f"),
            Output("bending_width", "Width of the slab where this steel must lie.", "mm", "b_f"),
            Output(
                "outer_perimeter",
                "With stirrups: least length of the critical section outside them, for the force alone.",
                "mm",
                "b_x",
            ),
        ),
        formulas=(
            "v_u = V_u/(b_o·d) + γ_v·M_u·c_AB/J_c, γ_v = 1 − γ_f",
            "γ_f = 1/(1 + (2/3)·√(b_1/b_2)), b_1 and b_2 are the sides of the critical section",
            "φv_c = 0.85·k·√f_ck in psi",
            "k = min(2 + 4·min(c_1, c_2)/max(c_1, c_2), α_s·d/b_o + 2, 4), α_s = 40, 30, 20 inside, at an edge, at a corner",
            "with prestress: φv_c = 0.85·[k·√f_ck + 0.3·f_pc + V_p/(b_o·d)], k = min(3.5, 40·d/b_o + 1.5), f_ck ≤ 5000 psi",
            "with stirrups: φv_n = 0.85·(2·√f_ck + A_v·f_yv/(b_o·s)) ≤ 0.85·6·√f_ck",
            "b_x = V_u/(0.85·2·√f_ck·d)",
            "M_f = γ_f·M_u, b_f = c_2 + 3·h, at a corner c_2 + 1.5·h",
        ),
        assumptions=(
            "The shear stress from the moment changes in a straight line along the critical section.",
            "At an edge and a corner the slab ends flush with the column.",
        ),
        limitations=(
            SCOPE_CODES,
            "No openings or free edges near the column. Column heads and drop panels need a second critical section.",
            "For moments in both directions at a raft see C-5301.",
            "The stress outside the stirrups must also stay below 0.85·2·√f_ck with the moment (11.12.6.2). Only the force is checked here.",
        ),
        sources=(
            aci318("11.12", "Shear in slabs."),
            aci318("11.12.6", "Moment transfer."),
            aci318("13.5.3", "Share of bending and width."),
        ),
        related=(
            "mechanical/C-5301",
            "mechanical/R-3206",
            "mechanical/R-3304",
            "mechanical/R-3308",
        ),
        formula=_formula,
    )
)
