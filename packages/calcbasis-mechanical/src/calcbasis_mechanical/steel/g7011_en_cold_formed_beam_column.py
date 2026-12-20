"""mechanical/G-7011 — bending and axial compression of cold-formed members, EN 1993-1-3 6.2.5(2)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7011"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_3 = Source(
    title="EN 1993-1-3, Eurocode 3: Design of steel structures — Part 1-3: Supplementary rules for cold-formed "
    "members and sheeting",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.5(2), expression (6.36), and 6.3 (2006 edition with AC:2009)",
    note="As an alternative to a second-order analysis (6.2.5(1)): (N_Ed/N_b,Rd)^0.8 + (M_Ed/M_b,Rd)^0.8 ≤ 1.0, "
    "with N_b,Rd the buckling resistance by 6.2.2 (flexural, torsional or torsional-flexural) and M_b,Rd the "
    "bending resistance by 6.2.4; M_Ed includes the effect of the shift of the neutral axis where relevant. "
    "6.3 applies the same equations to bending and axial tension. Method cited; text not reproduced. Checked "
    "against a public copy of EN 1993-1-3:2006 (PDF pages 61 and 62) on 2026-12-20.",
)


def _formula(v, ctx):
    n = v["design_axial_force"] / v["buckling_resistance"]
    m = abs(v["design_moment"]) / v["moment_resistance"]
    value = n**0.8 + m**0.8
    out = {"interaction_value": value, "axial_term": n**0.8, "moment_term": m**0.8, "axial_ratio": n,
           "moment_ratio": m}  # fmt: skip
    if value > 1.0 + 1e-9:
        ctx.warn("interaction_fails", f"(6.36) gives {value:.3f} > 1.0.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending and axial compression of cold-formed members (EN 1993-1-3 6.2.5)",
        version="1.0.0",
        summary=(
            "Simplified member check of a cold-formed member under axial compression and bending by "
            "expression (6.36) of EN 1993-1-3: (N_Ed/N_b,Rd)^0.8 + (M_Ed/M_b,Rd)^0.8 ≤ 1, with the buckling "
            "resistances from 6.2.2 and 6.2.4 (G-7010)."
        ),
        keywords=(
            "EN 1993-1-3",
            "cold-formed",
            "beam-column",
            "bending and axial compression",
            "interaction",
            "6.36",
            "Eurocode 3",
            "欧标",
            "冷弯型钢",
            "冷弯薄壁",
            "压弯构件",
            "相互作用",
        ),
        inputs=(
            Param("design_axial_force", "Design axial compression N_Ed.", unit="kN", symbol="N_Ed", hard_min=0.0),
            Param(
                "buckling_resistance",
                "Buckling resistance N_b,Rd by 6.2.2 (G-7010).",
                unit="kN",
                symbol="N_b,Rd",
                **_POS,
            ),
            Param(
                "design_moment",
                "Design moment M_Ed, including the shift of the neutral axis N_Ed·e_N.",
                unit="kN*m",
                symbol="M_Ed",
            ),
            Param(
                "moment_resistance",
                "Bending resistance M_b,Rd by 6.2.4 (G-7010).",
                unit="kN*m",
                symbol="M_b,Rd",
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("interaction_value", "(N_Ed/N_b,Rd)^0.8 + (M_Ed/M_b,Rd)^0.8.", "1"),
            Output("axial_term", "(N_Ed/N_b,Rd)^0.8.", "1", intermediate=True),
            Output("moment_term", "(M_Ed/M_b,Rd)^0.8.", "1", intermediate=True),
            Output("axial_ratio", "N_Ed/N_b,Rd.", "1", intermediate=True),
            Output("moment_ratio", "M_Ed/M_b,Rd.", "1", intermediate=True),
        ),  # fmt: skip
        formulas=("(N_Ed/N_b,Rd)^0.8 + (M_Ed/M_b,Rd)^0.8 ≤ 1.0   (6.36)",),
        assumptions=("Bending about one axis; the magnitude of M_Ed is used.",),
        limitations=(
            "This is the alternative of 6.2.5(2); a second-order analysis by EN 1993-1-1 (6.2.5(1)) may give a "
            "less conservative result.",
        ),
        sources=(EN_1993_1_3,),
        related=("mechanical/G-7010", "mechanical/G-4101"),
        formula=_formula,
    )
)
