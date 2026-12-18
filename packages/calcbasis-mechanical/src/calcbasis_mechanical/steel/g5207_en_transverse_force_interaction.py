"""mechanical/G-5207 — EN 1993-1-5 interaction between transverse force, bending moment and axial force."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5207"

EN_1993_1_5 = Source(
    title="EN 1993-1-5, Eurocode 3: Design of steel structures — Plated structural elements",
    publisher="CEN",
    license_status="method_cited",
    section="7.2(1), with 4.6(1) and 6.6(1) (2006 edition with corrigendum AC:2009)",
    note="η2 + 0.8·η1 ≤ 1.4 for a concentrated transverse force on the compression flange together with bending "
    "and axial force, in addition to η1 ≤ 1.0 (expression 4.14) and η2 ≤ 1.0 (expression 6.14). Method cited; "
    "text not reproduced. Checked against the text of EN 1993-1-5:2006 (BS EN copy with the corrigendum) on "
    "2026-12-18.",
)


def _formula(v, ctx):
    eta1, eta2 = v["eta_1"], v["design_force"] / v["force_resistance"]
    value = eta2 + 0.8 * eta1
    if eta1 > 1.0:
        ctx.warn("bending_exceeded", f"η1 = {eta1:.2f} exceeds 1.0: the check of clause 4.6 is not met.")
    if eta2 > 1.0:
        ctx.warn("transverse_force_exceeded", f"η2 = {eta2:.2f} exceeds 1.0: the check of clause 6.6 is not met.")
    if value > 1.4:
        ctx.warn("interaction_exceeded", f"η2 + 0.8·η1 = {value:.2f} exceeds 1.4.")
    return {
        "interaction": value,
        "utilization": max(value / 1.4, eta1, eta2),
        "eta_2": eta2,
        "allowable_eta_1": min(1.0, max(0.0, (1.4 - eta2) / 0.8)),
        "allowable_force": v["force_resistance"] * min(1.0, 1.4 - 0.8 * eta1) if eta1 <= 1.0 else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="EN 1993-1-5 interaction of transverse force with bending and axial force",
        version="1.0.0",
        summary=(
            "Interaction check for a girder that carries a concentrated transverse force on its compression "
            "flange together with bending moment and axial force, EN 1993-1-5 clause 7.2: η2 + 0.8·η1 ≤ 1.4. "
            "Returns the interaction value, the governing utilization of the three checks, and the "
            "transverse force and η1 that the interaction still allows."
        ),
        keywords=(
            "patch loading bending interaction",
            "transverse force bending interaction",
            "EN 1993-1-5 clause 7.2",
            "eta 2 plus 0.8 eta 1",
            "launching girder web check",
            "横向力与弯矩相互作用",
            "局部承压与弯矩相关",
            "欧标集中力弯矩相关",
        ),
        inputs=(
            Param("design_force", "Design transverse force.", unit="kN", symbol="F_Ed", hard_min=0.0),
            Param(
                "force_resistance",
                "Resistance of the web to the transverse force, from G-5206.",
                unit="kN",
                symbol="F_Rd",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eta_1",
                "Utilization in bending and axial force with the effective section, expression (4.14): "
                "N_Ed/(f_y·A_eff/γ_M0) + (M_Ed + N_Ed·e_N)/(f_y·W_eff/γ_M0).",
                symbol="η_1",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("interaction", "η_2 + 0.8·η_1; it should not exceed 1.4.", "1", "η_2 + 0.8·η_1"),
            Output("utilization", "Largest of the interaction value over 1.4, η_1 and η_2.", "1", "η"),
            Output("eta_2", "Design transverse force divided by its resistance.", "1", "η_2"),
            Output("allowable_eta_1", "Largest η_1 that the interaction allows at this force.", "1", "η_1,max"),
            Output(
                "allowable_force", "Largest transverse force that the interaction allows at this η_1.", "kN", "F_max"
            ),
        ),
        formulas=(
            "η_2 + 0.8·η_1 ≤ 1.4",
            "η_2 = F_Ed/F_Rd",
            "η_1,max = (1.4 − η_2)/0.8 ≤ 1.0",
            "F_max = F_Rd·(1.4 − 0.8·η_1) ≤ F_Rd",
        ),
        assumptions=(
            "The transverse force acts on the compression flange. η_1 ≤ 1.0 and η_2 ≤ 1.0 have to be met as "
            "well, so the interaction only governs when η_1 is above 0.5 and η_2 above 0.6.",
        ),
        limitations=(
            "With the force on the tension flange the web is checked by section 6 alone, together with the "
            "yield criterion of EN 1993-1-1 clause 6.2.1(5) (G-4111).",
            "η_1 has to be worked out with the effective section beforehand; it is an input here.",
        ),
        sources=(EN_1993_1_5,),
        related=("mechanical/G-5206", "mechanical/G-5103", "mechanical/G-4111"),
        formula=_formula,
    )
)
