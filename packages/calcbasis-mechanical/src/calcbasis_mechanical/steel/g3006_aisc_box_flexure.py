"""mechanical/G-3006 — flexural strength of square and rectangular HSS and box sections, AISC 360 section F7."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3006"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
# λ_rf/√(E/F_y), table B4.1b cases 17 and 21
FLANGE_LIMIT = {"hss": 1.40, "box": 1.49}

AISC_F7 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter F, section F7 (square and "
    "rectangular HSS and box sections), and table B4.1b",
    publisher="AISC",
    license_status="method_cited",
    note="Yielding M_p = F_y·Z; flange local buckling of noncompact flanges, M_n = M_p − (M_p − F_y·S)·(λ − "
    "λ_pf)/(λ_rf − λ_pf) ≤ M_p (F7-2); web local buckling of noncompact webs, M_n = M_p − (M_p − "
    "F_y·S)·(λ − λ_pw)/(λ_rw − λ_pw) ≤ M_p (F7-6). Limits of table B4.1b times √(E/F_y): flanges 1.12 "
    "and 1.40 (rectangular HSS, case 17) or 1.49 (box sections, case 21), webs 2.42 and 5.70 (case 19). "
    "φ_b = 0.90, Ω_b = 1.67. Method cited; text not reproduced. Checked against the text of ANSI/AISC "
    "360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
)


def _formula(v, ctx):
    fy, e = v["yield_strength"], v["elastic_modulus"]
    root = math.sqrt(e / fy)
    flange, web = v["flange_slenderness"], v["web_slenderness"]
    limit_pf, limit_pw, limit_rw = 1.12 * root, 2.42 * root, 5.70 * root
    limit_rf = FLANGE_LIMIT[v["section_type"]] * root
    if flange > limit_rf:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: b/t_f = {flange:g} is above λ_rf = "
            f"{limit_rf:.1f}, so the flange is slender and needs an effective section modulus. No result is "
            "returned.",
            hint="Slender flanges are not covered; use a thicker wall.",
        )
    if web > limit_rw:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: h/t_w = {web:g} is above 5.70·√(E/F_y) = "
            f"{limit_rw:.1f}, so the web is slender. No result is returned.",
            hint="Slender webs are not covered; use a thicker wall.",
        )
    plastic = fy * v["plastic_modulus"] / 1.0e6
    yield_moment = fy * v["section_modulus"] / 1.0e6
    flange_moment = web_moment = plastic
    if flange > limit_pf:
        flange_moment = min(plastic, plastic - (plastic - yield_moment) * (flange - limit_pf) / (limit_rf - limit_pf))
        ctx.warn("noncompact_flange", f"b/t_f = {flange:g} is above 1.12·√(E/F_y) = {limit_pf:.1f}.")
    if web > limit_pw:
        web_moment = min(plastic, plastic - (plastic - yield_moment) * (web - limit_pw) / (limit_rw - limit_pw))
        ctx.warn("noncompact_web", f"h/t_w = {web:g} is above 2.42·√(E/F_y) = {limit_pw:.1f}.")
    nominal = min(plastic, flange_moment, web_moment)
    available = 0.90 * nominal if v["design_basis"] == "LRFD" else nominal / 1.67
    out = {
        "available_strength": available,
        "nominal_strength": nominal,
        "plastic_moment": plastic,
        "flange_buckling_moment": flange_moment,
        "web_buckling_moment": web_moment,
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
        name="Flexural strength of rectangular HSS and box sections (AISC 360 F7)",
        version="2.0.0",
        summary=(
            "Flexural strength of a square or rectangular HSS or doubly symmetric box section by AISC 360 "
            "section F7, for compact and noncompact walls. The strength is the smallest of yielding (M_p = F_y·Z), "
            "flange local buckling and web local buckling; the two buckling states reduce M_p linearly toward "
            "F_y·S as the wall slenderness passes the compact limit."
        ),
        keywords=(
            "AISC 360",
            "F7",
            "rectangular HSS",
            "square HSS",
            "box section",
            "flexural strength",
            "local buckling",
            "LRFD",
            "ASD",
            "美标",
            "矩形管受弯",
            "方管受弯",
            "箱形截面受弯",
            "抗弯承载力",
        ),
        inputs=(
            Param(
                "yield_strength",
                "Specified minimum yield stress, for example 50 ksi (345 MPa) for ASTM A500 grade C. No default: "
                "it depends on the steel.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param(
                "plastic_modulus",
                "Plastic section modulus about the axis of bending.",
                unit="mm**3",
                symbol="Z",
                **_POS,
            ),
            Param(
                "section_modulus",
                "Elastic section modulus about the axis of bending.",
                unit="mm**3",
                symbol="S",
                **_POS,
            ),
            Param(
                "flange_slenderness",
                "b/t_f of the compression flange: clear width between the webs less the corner radii, over the "
                "design wall thickness (the Manual tabulates it as b/t).",
                symbol="b/t_f",
                **_POS,
            ),
            Param(
                "web_slenderness",
                "h/t_w of the webs: clear depth between the flanges less the corner radii, over the design wall "
                "thickness (tabulated as h/t).",
                symbol="h/t_w",
                **_POS,
            ),
            Param(
                "section_type",
                "hss: square or rectangular HSS (λ_rf = 1.40·√(E/F_y)). box: welded box section (λ_rf = 1.49·√(E/F_y)).",
                kind="choice",
                choices=("hss", "box"),
                default="hss",
                default_reason="the lower limit for a noncompact flange, which gives the lower strength",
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
            Output("plastic_moment", "M_p = F_y·Z.", "kN*m", "M_p", intermediate=True),
            Output("flange_buckling_moment", "Strength for flange local buckling.", "kN*m", intermediate=True),
            Output("web_buckling_moment", "Strength for web local buckling.", "kN*m", intermediate=True),
        ),
        formulas=(
            "M_p = F_y·Z;   M_n is the smallest of the values below",
            "λ_pf = 1.12·√(E/F_y),   λ_rf = 1.40·√(E/F_y) (HSS) or 1.49·√(E/F_y) (box);   λ_pw = "
            "2.42·√(E/F_y),   λ_rw = 5.70·√(E/F_y)",
            "λ_pf < b/t_f ≤ λ_rf: M_n = M_p − (M_p − F_y·S)·(b/t_f − λ_pf)/(λ_rf − λ_pf) ≤ M_p",
            "b/t_f ≤ λ_pf and h/t_w ≤ λ_pw: compact, M_n = M_p",
            "λ_pw < h/t_w ≤ λ_rw: M_n = M_p − (M_p − F_y·S)·(h/t_w − λ_pw)/(λ_rw − λ_pw) ≤ M_p",
            "φ_b = 0.90 (LRFD),   Ω_b = 1.67 (ASD)",
        ),
        assumptions=("Doubly symmetric closed section bent about one principal axis.",),
        limitations=(
            "Slender flanges (effective width) and slender webs are refused.",
            "Lateral-torsional buckling of long members bent about the major axis (section F7.4) is not checked.",
        ),
        sources=(AISC_F7,),
        related=("mechanical/G-1202", "mechanical/G-3404", "mechanical/G-3007", "mechanical/G-4001"),
        formula=_formula,
    )
)
