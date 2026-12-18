"""mechanical/G-5103 — EN 1993-1-5 interaction between shear and bending in a girder web."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5103"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_5 = Source(
    title="EN 1993-1-5, Eurocode 3: Design of steel structures — Plated structural elements",
    publisher="CEN",
    license_status="method_cited",
    section="7.1(1) to (3) (2006 edition with corrigendum AC:2009)",
    note="With η3 = V_Ed/V_bw,Rd above 0.5: η1 + (1 − M_f,Rd/M_pl,Rd)·(2·η3 − 1)² ≤ 1.0 for η1 = M_Ed/M_pl,Rd ≥ "
    "M_f,Rd/M_pl,Rd. Method cited; text not reproduced. Checked against the text of EN 1993-1-5:2006 (BS EN copy "
    "with the corrigendum) on 2026-12-18.",
)


def interaction_value(eta1: float, eta3: float, flange_share: float) -> float:
    """Left-hand side of expression (7.1)."""
    return eta1 + (1.0 - flange_share) * (2.0 * eta3 - 1.0) ** 2


def _formula(v, ctx):
    m_pl, m_f = v["plastic_moment_resistance"], v["flange_moment_resistance"]
    if m_f > m_pl:
        raise CalcError(
            "invalid_value",
            f"The moment resistance of the flanges alone ({m_f:g} kN·m) cannot exceed the plastic resistance "
            f"of the whole section ({m_pl:g} kN·m).",
            hint="Check the two moment resistances; M_pl,Rd includes the web.",
        )
    eta1 = v["design_moment"] / m_pl
    eta3 = v["design_shear"] / v["web_shear_resistance"]
    share = m_f / m_pl
    out = {"eta_1": eta1, "eta_3": eta3, "flange_share": share}
    if eta3 <= 0.5:
        out["interaction"] = eta1
        out["moment_resistance_with_shear"] = m_pl
        ctx.warn(
            "low_shear",
            f"η3 = {eta3:.2f} does not exceed 0.5, so the resistance to bending is not reduced for shear.",
        )
    else:
        reduced = max(m_f, m_pl * (1.0 - (1.0 - share) * (2.0 * eta3 - 1.0) ** 2))
        out["moment_resistance_with_shear"] = reduced
        if eta1 < share:
            out["interaction"] = eta1 / share
            ctx.warn(
                "flanges_carry_moment",
                "The design moment is below the moment resistance of the flanges alone, so expression (7.1) "
                "does not apply: the flanges carry the moment and the web is checked for shear by clause 5 "
                "(G-5101, G-5102). The interaction value returned is M_Ed/M_f,Rd.",
            )
        else:
            out["interaction"] = interaction_value(eta1, eta3, share)
    if eta3 > 1.0:
        ctx.warn(
            "web_shear_exceeded",
            f"The design shear is {eta3:.2f} times the web contribution V_bw,Rd; the shear check of "
            "clause 5.5 has to pass with the flange contribution before this interaction means anything.",
        )
    if out["interaction"] > 1.0:
        ctx.warn("resistance_exceeded", f"The interaction value is {out['interaction']:.2f}, above 1.0.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="EN 1993-1-5 interaction of shear and bending in a girder web",
        version="1.0.0",
        summary=(
            "Interaction between shear force and bending moment in the web of an I or box girder whose "
            "shear resistance is governed by buckling, EN 1993-1-5 clause 7.1: η1 + (1 − M_f,Rd/M_pl,Rd)·"
            "(2·η3 − 1)² ≤ 1 when η3 = V_Ed/V_bw,Rd exceeds 0.5. Returns η1, η3, the interaction value and the "
            "bending resistance left at this shear."
        ),
        keywords=(
            "shear bending interaction plate girder",
            "EN 1993-1-5 clause 7.1",
            "eta 1 eta 3 interaction",
            "moment shear interaction web buckling",
            "M-V interaction",
            "弯剪相互作用",
            "欧标板梁弯剪",
            "腹板屈曲弯剪相关",
            "弯矩剪力相关公式",
        ),
        inputs=(
            Param("design_moment", "Design bending moment at the section.", unit="kN*m", symbol="M_Ed", hard_min=0.0),
            Param("design_shear", "Design shear force at the section.", unit="kN", symbol="V_Ed", hard_min=0.0),
            Param(
                "plastic_moment_resistance",
                "Design plastic resistance of the section made of the effective flanges and the fully "
                "effective web, whatever the class of the web.",
                unit="kN*m",
                symbol="M_pl,Rd",
                **_POS,
            ),
            Param(
                "flange_moment_resistance",
                "Design plastic moment resistance of the section made of the effective flanges only.",
                unit="kN*m",
                symbol="M_f,Rd",
                **_POS,
            ),
            Param(
                "web_shear_resistance",
                "Contribution of the web to the shear buckling resistance, from G-5101.",
                unit="kN",
                symbol="V_bw,Rd",
                **_POS,
            ),
        ),
        outputs=(
            Output("interaction", "Value of the interaction expression; it should not exceed 1.0.", "1", "η_MV"),
            Output("eta_1", "Design moment divided by M_pl,Rd.", "1", "η_1"),
            Output("eta_3", "Design shear divided by V_bw,Rd.", "1", "η_3"),
            Output(
                "moment_resistance_with_shear",
                "Largest moment that satisfies the interaction at this shear.",
                "kN*m",
                "M_V,Rd",
            ),
            Output("flange_share", "M_f,Rd divided by M_pl,Rd.", "1", "M_f,Rd/M_pl,Rd", intermediate=True),
        ),
        formulas=(
            "η_MV = η_1 + (1 − M_f,Rd/M_pl,Rd)·(2·η_3 − 1)²",
            "η_1 = M_Ed/M_pl,Rd",
            "η_3 = V_Ed/V_bw,Rd",
            "M_V,Rd = M_pl,Rd·(1 − (1 − M_f,Rd/M_pl,Rd)·(2·η_3 − 1)²)",
        ),
        assumptions=(
            "When η_3 ≤ 0.5 the bending resistance is not reduced and the value returned is η_1.",
            "The interaction expression applies when η_1 ≥ M_f,Rd/M_pl,Rd. Below that the flanges alone carry "
            "the moment; the value returned is then M_Ed/M_f,Rd and the shear is checked by clause 5.",
            "M_V,Rd is not taken below M_f,Rd.",
        ),
        limitations=(
            "The checks of clause 4.6 (bending with the effective section) and clause 5.5 (shear) have to be "
            "met as well; this interaction does not replace them.",
            "An axial force, which reduces M_pl,Rd and M_f,Rd (clause 7.1(4)), flanges of box girders "
            "(clause 7.1(5)) and the interaction "
            "with a transverse force (clause 7.2) are not covered. The check need not be made closer than "
            "h_w/2 to a support with vertical stiffeners.",
        ),
        sources=(EN_1993_1_5,),
        related=("mechanical/G-5101", "mechanical/G-5102", "mechanical/G-3103"),
        formula=_formula,
    )
)
