"""mechanical/G-6502 — classification of beam-to-column joints by strength, EN 1993-1-8 5.2.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6502"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-8:2005, Eurocode 3: Design of steel structures, part 1-8: Design of joints",
    publisher="CEN",
    license_status="method_cited",
    section="5.2.3.1 to 5.2.3.4, figure 5.5; 6.4.1(3)",
    note="Full-strength if M_j,Rd ≥ M_b,pl,Rd or M_j,Rd ≥ M_c,pl,Rd at the top of a column, M_j,Rd ≥ M_b,pl,Rd or "
    "M_j,Rd ≥ 2M_c,pl,Rd within the column height (figure 5.5). Nominally pinned if M_j,Rd ≤ 0.25 times the moment "
    "resistance required for a full-strength joint and the joint has sufficient rotation capacity. Otherwise "
    "partial-strength. Method cited; text not reproduced. Checked against the text of EN 1993-1-8:2005 (BS EN copy "
    "with the corrigenda) on 2026-12-19; clause numbers differ in the 2024 edition.",
)


def _formula(v, ctx):
    mj, mb, mc = v["joint_moment"], v["beam_plastic_moment"], v["column_plastic_moment"]
    column_side = mc if v["location"] == "top_of_column" else 2.0 * mc
    full = min(mb, column_side)
    ratio = mj / full
    if mj >= full:
        cls = 1
    elif mj <= 0.25 * full:
        cls = 3
        ctx.warn(
            "check_rotation",
            "Nominally pinned only if the joint can also accept the rotations under the design loads (5.2.3.2).",
        )
    else:
        cls = 2
    return {
        "strength_class": cls,
        "full_strength_moment": full,
        "pinned_limit": 0.25 * full,
        "strength_ratio": ratio,
        "beam_ratio": mj / mb,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Classification of beam-to-column joints by strength: full-strength, partial-strength, nominally pinned (EN 1993-1-8 5.2.3)",
        version="1.0.0",
        summary=(
            "Classifies a joint by comparing its design moment resistance M_j,Rd with the plastic moment resistances "
            "of the connected beam and column, to EN 1993-1-8 5.2.3 and figure 5.5: full-strength, partial-strength "
            "or nominally pinned (M_j,Rd ≤ 0.25 of the full-strength resistance)."
        ),
        keywords=(
            "EN 1993-1-8 5.2.3",
            "joint classification by strength",
            "full-strength joint",
            "partial-strength joint",
            "nominally pinned joint",
            "Mj,Rd",
            "欧标",
            "节点强度分类",
            "全强度节点",
            "部分强度节点",
            "名义铰接节点",
        ),
        inputs=(
            Param(
                "location",
                "top_of_column (figure 5.5 a) or within_column_height (b).",
                kind="choice",
                choices=("top_of_column", "within_column_height"),
            ),
            Param(
                "joint_moment", "Design moment resistance M_j,Rd of the joint.", unit="kN*m", symbol="M_j,Rd", **_POS
            ),
            Param(
                "beam_plastic_moment",
                "Plastic moment resistance M_b,pl,Rd of the beam next to the joint.",
                unit="kN*m",
                symbol="M_b,pl,Rd",
                **_POS,
            ),
            Param(
                "column_plastic_moment",
                "Plastic moment resistance M_c,pl,Rd of the column next to the joint.",
                unit="kN*m",
                symbol="M_c,pl,Rd",
                **_POS,
            ),
        ),
        outputs=(
            Output("strength_class", "1 = full-strength, 2 = partial-strength, 3 = nominally pinned.", "1"),
            Output(
                "full_strength_moment",
                "Least M_j,Rd for a full-strength joint: min(M_b,pl,Rd, M_c,pl,Rd) or min(M_b,pl,Rd, 2M_c,pl,Rd).",
                "kN*m",
                "M_full",
            ),
            Output("pinned_limit", "0.25 times the full-strength moment.", "kN*m", "M_pin"),
            Output("strength_ratio", "M_j,Rd over the full-strength moment.", "1"),
            Output("beam_ratio", "M_j,Rd/M_b,pl,Rd.", "1", intermediate=True),
        ),
        formulas=(
            "top of column: M_full = min(M_b,pl,Rd, M_c,pl,Rd)",
            "within column height: M_full = min(M_b,pl,Rd, 2M_c,pl,Rd)",
            "full-strength: M_j,Rd ≥ M_full",
            "nominally pinned: M_j,Rd ≤ 0.25M_full",
        ),
        assumptions=(
            "M_b,pl,Rd and M_c,pl,Rd are those of the members next to the joint (5.2.3.1); for a joint within the column "
            "height the column continues above and below.",
            "The rotation capacity needed for a nominally pinned joint is not checked here (see G-6504).",
        ),
        limitations=(
            "Classification by stiffness (5.2.2) is not covered.",
            "A full-strength joint at a plastic hinge also needs rotation capacity unless M_j,Rd ≥ 1.2M_pl,Rd (6.4.1(3)); "
            "see G-6504.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-6504", "mechanical/G-6505", "mechanical/G-6506"),
        formula=_formula,
    )
)
