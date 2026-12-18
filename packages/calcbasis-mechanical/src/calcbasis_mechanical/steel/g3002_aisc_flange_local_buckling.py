"""mechanical/G-3002 — compression flange local buckling of I shapes with compact webs, AISC 360 section F3."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3002"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_F3 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter F, section F3 (doubly symmetric "
    "I-shaped members with compact webs and noncompact or slender flanges bent about their major axis)",
    publisher="AISC",
    license_status="method_cited",
    note="Compression flange local buckling: M_n = M_p − (M_p − 0.7·F_y·S_x)·(λ − λ_pf)/(λ_rf − λ_pf) for "
    "noncompact flanges and M_n = 0.9·E·k_c·S_x/λ² for slender flanges, with k_c = 4/√(h/t_w) between 0.35 and "
    "0.76, λ_pf = 0.38·√(E/F_y), and λ_rf = 1.0·√(E/F_y) for rolled shapes or 0.95·√(k_c·E/(0.7·F_y)) for "
    "built-up shapes. φ_b = 0.90, Ω_b = 1.67. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def _formula(v, ctx):
    fy, e, lam, sx = v["yield_strength"], v["elastic_modulus"], v["flange_slenderness"], v["section_modulus_x"]
    kc = min(max(4.0 / math.sqrt(v["web_slenderness"]), 0.35), 0.76)
    lam_p = 0.38 * math.sqrt(e / fy)
    lam_r = 1.0 * math.sqrt(e / fy) if v["fabrication"] == "rolled" else 0.95 * math.sqrt(kc * e / (0.7 * fy))
    plastic = fy * v["plastic_modulus_x"] / 1.0e6
    if lam <= lam_p:
        nominal = plastic
    elif lam <= lam_r:
        nominal = plastic - (plastic - 0.7 * fy * sx / 1.0e6) * (lam - lam_p) / (lam_r - lam_p)
        ctx.warn("noncompact_flange", f"b_f/2t_f = {lam:g} is above λ_pf = {lam_p:.2f}: flange local buckling governs.")
    else:
        nominal = 0.9 * e * kc * sx / lam**2 / 1.0e6
        ctx.warn(
            "slender_flange", f"b_f/2t_f = {lam:g} is above λ_rf = {lam_r:.2f}: elastic flange local buckling governs."
        )
    available = 0.90 * nominal if v["design_basis"] == "LRFD" else nominal / 1.67
    out = {
        "available_strength": available,
        "nominal_strength": nominal,
        "plastic_moment": plastic,
        "compact_limit": lam_p,
        "noncompact_limit": lam_r,
        "kc": kc,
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
        name="Flange local buckling of I-shaped beams (AISC 360 F3)",
        version="1.0.0",
        summary=(
            "Flexural strength of a doubly symmetric I-shaped member with a compact web for the limit state of "
            "compression flange local buckling, by AISC 360 section F3. Noncompact flanges give a linear "
            "transition from M_p to 0.7·F_y·S_x; slender flanges give M_n = 0.9·E·k_c·S_x/λ². Lateral-torsional "
            "buckling is checked separately by section F2 (G-3001), and the smaller strength governs."
        ),
        keywords=(
            "AISC 360",
            "F3",
            "flange local buckling",
            "noncompact flange",
            "slender flange",
            "beam flexural strength",
            "LRFD",
            "ASD",
            "美标",
            "翼缘局部屈曲",
            "非厚实翼缘",
            "受弯承载力",
        ),
        inputs=(
            Param(
                "fabrication",
                "rolled: rolled I shape (λ_rf = 1.0·√(E/F_y)). built_up: welded I shape (λ_rf from k_c).",
                kind="choice",
                choices=("rolled", "built_up"),
            ),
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
                "plastic_modulus_x", "Plastic section modulus about the major axis.", unit="mm**3", symbol="Z_x", **_POS
            ),
            Param(
                "section_modulus_x", "Elastic section modulus about the major axis.", unit="mm**3", symbol="S_x", **_POS
            ),
            Param(
                "flange_slenderness",
                "λ = b_f/(2·t_f): half the flange width over the flange thickness.",
                symbol="b_f/2t_f",
                **_POS,
            ),
            Param(
                "web_slenderness",
                "h/t_w: clear web depth over the web thickness. Used for k_c; the web must be compact.",
                symbol="h/t_w",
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
            Output("available_strength", "φ_b·M_n (LRFD) or M_n/Ω_b (ASD) for flange local buckling.", "kN*m", "M_c"),
            Output("nominal_strength", "Nominal flexural strength for flange local buckling.", "kN*m", "M_n"),
            Output("utilization", "required_strength / available strength (when the moment is given).", "1"),
            Output("plastic_moment", "M_p = F_y·Z_x.", "kN*m", "M_p", intermediate=True),
            Output("compact_limit", "λ_pf = 0.38·√(E/F_y).", "1", "λ_pf", intermediate=True),
            Output("noncompact_limit", "λ_rf.", "1", "λ_rf", intermediate=True),
            Output("kc", "k_c = 4/√(h/t_w), between 0.35 and 0.76.", "1", "k_c", intermediate=True),
        ),
        formulas=(
            "λ = b_f/(2·t_f),   λ_pf = 0.38·√(E/F_y),   k_c = 4/√(h/t_w) with 0.35 ≤ k_c ≤ 0.76",
            "rolled: λ_rf = 1.0·√(E/F_y);   built-up: λ_rf = 0.95·√(k_c·E/(0.7·F_y))",
            "λ ≤ λ_pf: M_n = M_p = F_y·Z_x",
            "λ_pf < λ ≤ λ_rf: M_n = M_p − (M_p − 0.7·F_y·S_x)·(λ − λ_pf)/(λ_rf − λ_pf)",
            "λ > λ_rf: M_n = 0.9·E·k_c·S_x/λ²",
            "φ_b = 0.90 (LRFD),   Ω_b = 1.67 (ASD)",
        ),
        assumptions=("Doubly symmetric I shape with a compact web, bent about its major axis.",),
        limitations=(
            "Lateral-torsional buckling (F2, G-3001) is a separate limit state; use the smaller strength.",
            "Noncompact and slender webs are in sections F4 and F5 and are not covered.",
        ),
        sources=(AISC_F3,),
        related=("mechanical/G-3001", "mechanical/G-1402", "mechanical/G-3005"),
        formula=_formula,
    )
)
