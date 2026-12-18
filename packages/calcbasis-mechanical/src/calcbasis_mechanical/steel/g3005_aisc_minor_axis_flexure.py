"""mechanical/G-3005 — I-shaped members and channels bent about the minor axis, AISC 360 section F6."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3005"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_F6 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter F, section F6 "
    "(I-shaped members and channels bent about their minor axis)",
    publisher="AISC",
    license_status="method_cited",
    note="Yielding, M_p = F_y·Z_y ≤ 1.6·F_y·S_y, and flange local buckling: a linear transition to 0.7·F_y·S_y "
    "for noncompact flanges and F_cr = 0.69·E/(b/t_f)² for slender flanges, with λ_pf = 0.38·√(E/F_y) and "
    "λ_rf = 1.0·√(E/F_y). φ_b = 0.90, Ω_b = 1.67. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def _formula(v, ctx):
    fy, e, lam = v["yield_strength"], v["elastic_modulus"], v["flange_slenderness"]
    sy = v["section_modulus_y"]
    plastic = min(fy * v["plastic_modulus_y"], 1.6 * fy * sy) / 1.0e6
    lam_p, lam_r = 0.38 * math.sqrt(e / fy), 1.0 * math.sqrt(e / fy)
    if lam <= lam_p:
        nominal = plastic
    elif lam <= lam_r:
        nominal = plastic - (plastic - 0.7 * fy * sy / 1.0e6) * (lam - lam_p) / (lam_r - lam_p)
        ctx.warn("noncompact_flange", f"b/t_f = {lam:g} is above λ_pf = {lam_p:.2f}: flange local buckling governs.")
    else:
        nominal = 0.69 * e / lam**2 * sy / 1.0e6
        ctx.warn(
            "slender_flange", f"b/t_f = {lam:g} is above λ_rf = {lam_r:.2f}: elastic flange local buckling governs."
        )
    available = 0.90 * nominal if v["design_basis"] == "LRFD" else nominal / 1.67
    out = {
        "available_strength": available,
        "nominal_strength": nominal,
        "plastic_moment": plastic,
        "compact_limit": lam_p,
        "noncompact_limit": lam_r,
    }
    if v["required_strength"] is not None:
        out["utilization"] = v["required_strength"] / available
        if out["utilization"] > 1.0:
            ctx.warn(
                "strength_exceeded",
                f"The required moment is {out['utilization']:.2f} times the available flexural strength.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Minor-axis flexural strength of I shapes and channels (AISC 360 F6)",
        version="1.0.0",
        summary=(
            "Flexural strength of an I-shaped member or channel bent about its minor axis by AISC 360 section F6. "
            "Yielding gives M_p = F_y·Z_y, not more than 1.6·F_y·S_y. Flange local buckling lowers it linearly "
            "toward 0.7·F_y·S_y for noncompact flanges and to 0.69·E·S_y/(b/t_f)² for slender flanges. There is no "
            "lateral-torsional buckling about the minor axis."
        ),
        keywords=(
            "AISC 360",
            "F6",
            "minor axis bending",
            "weak axis flexure",
            "flange local buckling",
            "LRFD",
            "ASD",
            "美标",
            "绕弱轴受弯",
            "弱轴受弯承载力",
            "翼缘局部屈曲",
        ),
        inputs=(
            Param(
                "yield_strength",
                "Specified minimum yield stress, for example 50 ksi (345 MPa) for ASTM A992. No default: it "
                "depends on the steel.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param(
                "plastic_modulus_y", "Plastic section modulus about the minor axis.", unit="mm**3", symbol="Z_y", **_POS
            ),
            Param(
                "section_modulus_y",
                "Elastic section modulus about the minor axis; for a channel, the smallest one.",
                unit="mm**3",
                symbol="S_y",
                **_POS,
            ),
            Param(
                "flange_slenderness",
                "b/t_f: half the full flange width of an I shape, or the full nominal flange width of a channel, "
                "over the flange thickness.",
                symbol="b/t_f",
                **_POS,
            ),
            Param(
                "design_basis",
                "LRFD: φ_b·M_n, to compare with factored loads. ASD: M_n/Ω_b, to compare with service loads. No "
                "default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                **_POS,
            ),
            Param(
                "required_strength",
                "Required flexural strength on the same basis (M_u for LRFD, M_a for ASD). Optional.",
                unit="kN*m",
                symbol="M_r",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_strength", "φ_b·M_n (LRFD) or M_n/Ω_b (ASD).", "kN*m", "M_c"),
            Output("nominal_strength", "Nominal flexural strength.", "kN*m", "M_n"),
            Output("utilization", "required_strength / available strength (when the moment is given).", "1"),
            Output("plastic_moment", "M_p = F_y·Z_y ≤ 1.6·F_y·S_y.", "kN*m", "M_p", intermediate=True),
            Output("compact_limit", "λ_pf = 0.38·√(E/F_y).", "1", "λ_pf", intermediate=True),
            Output("noncompact_limit", "λ_rf = 1.0·√(E/F_y).", "1", "λ_rf", intermediate=True),
        ),
        formulas=(
            "M_p = F_y·Z_y ≤ 1.6·F_y·S_y;   λ_pf = 0.38·√(E/F_y),   λ_rf = 1.0·√(E/F_y)",
            "b/t_f ≤ λ_pf: M_n = M_p",
            "λ_pf < b/t_f ≤ λ_rf: M_n = M_p − (M_p − 0.7·F_y·S_y)·(b/t_f − λ_pf)/(λ_rf − λ_pf)",
            "b/t_f > λ_rf: M_n = F_cr·S_y,   F_cr = 0.69·E/(b/t_f)²",
            "φ_b = 0.90 (LRFD),   Ω_b = 1.67 (ASD)",
        ),
        assumptions=("Bending about the minor axis only, through the shear centre.",),
        limitations=(
            "Major-axis bending is in sections F2 to F5 (G-3001); combined bending and axial force in H1 (G-4001).",
        ),
        sources=(AISC_F6,),
        related=("mechanical/G-3001", "mechanical/G-1402", "mechanical/G-4001"),
        formula=_formula,
    )
)
