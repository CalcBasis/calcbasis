"""mechanical/A-4101 — bending and axial force on aluminium sections (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import (
    EN_NOTE,
    FORCES,
    LOCAL_FACTOR,
    RESISTANCES,
    SHAPES,
    between,
    choice,
    en1999,
    moment_ratios,
    open_exponents,
)

CALC_ID = "mechanical/A-4101"
CLOSED = {"hollow": 1.3, "solid": 2.0}


def _formula(v, ctx):
    local = v["local_weld_factor"]
    strong, weak = (m / local for m in moment_ratios(v))
    axial = v["force"] / v["axial_resistance"] / local
    out = {}
    if v["section"] == "open":
        eta, gamma, xi = open_exponents(v)
        out["interaction_strong"] = axial**xi + strong
        out["interaction"] = axial**eta + strong**gamma + weak**xi
        exponent = eta
    else:
        exponent = CLOSED[v["section"]]
        ay, az = v["shape_factor_y"], v["shape_factor_z"]
        if ay is not None and az is not None:
            exponent = between(ay * az, 1.0, exponent)
        out["interaction"] = axial**exponent + (strong**1.7 + weak**1.7) ** 0.6
    value = max(out.values())
    if value > 1.0 + 1.0e-9:
        ctx.warn("limit_exceeded", f"The section does not pass: interaction {value:.2f}.")
    return {
        "largest_interaction": value,
        **out,
        "axial_ratio": axial,
        "moment_ratio_y": strong,
        "moment_ratio_z": weak,
        "axial_exponent": exponent,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bending and axial force on aluminium sections (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Check of an aluminium section under axial force and bending about one or both axes by Eurocode 9, for "
            "open, hollow and solid sections."
        ),
        keywords=(
            "bending and axial force aluminium section Eurocode 9",
            "interaction exponent aluminum hollow open section",
            "biaxial bending aluminium EN 1999 6.2.9",
            "欧标铝合金 截面 弯矩轴力组合",
            "EN 1999 双向弯曲 截面校核 铝",
        ),
        inputs=(
            choice(
                "section", "Doubly symmetrical open section, hollow section or solid bar.", "open", "hollow", "solid"
            ),
            *FORCES,
            *RESISTANCES,
            *SHAPES,
            LOCAL_FACTOR,
        ),
        outputs=(
            Output("largest_interaction", "Largest interaction value; at most 1.", "1", "K"),
            Output("interaction", "Interaction with both moments.", "1", "K_yz"),
            Output("interaction_strong", "Open sections: axial force with the strong axis.", "1", "K_y"),
            Output("axial_ratio", "Axial force over its resistance.", "1", "n", intermediate=True),
            Output("moment_ratio_y", "Moment over resistance, y axis.", "1", "m_y", intermediate=True),
            Output("moment_ratio_z", "Moment over resistance, z axis.", "1", "m_z", intermediate=True),
            Output("axial_exponent", "Exponent on the axial force in K_yz.", "1", "e_N", intermediate=True),
        ),
        formulas=(
            "n = N_Ed/(ω_0·N_Rd), m_y = M_y/(ω_0·M_y,Rd), m_z = M_z/(ω_0·M_z,Rd)",
            "open: K_y = n^ξ_0 + m_y, K_yz = n^η_0 + m_y^γ_0 + m_z^ξ_0",
            "η_0 = 1 or α_y²·α_z² in 1..2; γ_0 = 1 or α_z² in 1..1.56; ξ_0 = 1 or α_y² in 1..1.56",
            "hollow, solid: K_yz = n^ψ + (m_y^1.7 + m_z^1.7)^0.6",
            "ψ = 1.3 (hollow), 2 (solid), or α_y·α_z between 1 and that value",
            "K = max(K_y, K_yz) ≤ 1; e_N = η_0 or ψ",
        ),
        assumptions=("The axes are the main axes of the section, with y the strong one.",),
        limitations=(
            EN_NOTE,
            "Sections with one axis of symmetry have other exponents (6.2.9.1(2)) and are not covered.",
            "Buckling of the member is a separate check: A-4103 and A-4104.",
            "Large shear lowers the resistances: use the reduced ones (A-3403).",
        ),
        sources=(en1999("6.2.9", "Interaction of axial force and bending in sections."),),
        related=("mechanical/A-2201", "mechanical/A-3101", "mechanical/A-4103"),
        formula=_formula,
    )
)
