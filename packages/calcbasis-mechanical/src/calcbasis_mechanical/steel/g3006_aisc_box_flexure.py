"""mechanical/G-3006 — flexural strength of square and rectangular HSS and box sections, AISC 360 section F7."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3006"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_F7 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter F, section F7 (square and "
    "rectangular HSS and box sections)",
    publisher="AISC",
    license_status="method_cited",
    note="Yielding M_p = F_y·Z; flange local buckling of noncompact flanges, M_n = M_p − (M_p − F_y·S)·"
    "(3.57·(b/t_f)·√(F_y/E) − 4.0) ≤ M_p; web local buckling of noncompact webs, M_n = M_p − (M_p − F_y·S)·"
    "(0.305·(h/t_w)·√(F_y/E) − 0.738) ≤ M_p. Limits: flanges 1.12 and 1.40 times √(E/F_y), webs 2.42 and 5.70 "
    "times √(E/F_y). φ_b = 0.90, Ω_b = 1.67. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def _formula(v, ctx):
    fy, e = v["yield_strength"], v["elastic_modulus"]
    root = math.sqrt(e / fy)
    flange, web = v["flange_slenderness"], v["web_slenderness"]
    if flange > 1.40 * root:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: b/t_f = {flange:g} is above 1.40·√(E/F_y) = "
            f"{1.40 * root:.1f}, so the flange is slender and needs an effective section modulus. No result is "
            "returned.",
            hint="Slender flanges are not covered; use a thicker wall.",
        )
    if web > 5.70 * root:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: h/t_w = {web:g} is above 5.70·√(E/F_y) = "
            f"{5.70 * root:.1f}, so the web is slender. No result is returned.",
            hint="Slender webs are not covered; use a thicker wall.",
        )
    plastic = fy * v["plastic_modulus"] / 1.0e6
    yield_moment = fy * v["section_modulus"] / 1.0e6
    flange_moment = web_moment = plastic
    if flange > 1.12 * root:
        flange_moment = min(plastic, plastic - (plastic - yield_moment) * (3.57 * flange / root - 4.0))
        ctx.warn("noncompact_flange", f"b/t_f = {flange:g} is above 1.12·√(E/F_y) = {1.12 * root:.1f}.")
    if web > 2.42 * root:
        web_moment = min(plastic, plastic - (plastic - yield_moment) * (0.305 * web / root - 0.738))
        ctx.warn("noncompact_web", f"h/t_w = {web:g} is above 2.42·√(E/F_y) = {2.42 * root:.1f}.")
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
        version="1.0.0",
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
            "b/t_f ≤ 1.12·√(E/F_y): flange compact, M_n = M_p",
            "1.12·√(E/F_y) < b/t_f ≤ 1.40·√(E/F_y): M_n = M_p − (M_p − F_y·S)·(3.57·(b/t_f)·√(F_y/E) − 4.0) ≤ M_p",
            "h/t_w ≤ 2.42·√(E/F_y): web compact, M_n = M_p",
            "2.42·√(E/F_y) < h/t_w ≤ 5.70·√(E/F_y): M_n = M_p − (M_p − F_y·S)·(0.305·(h/t_w)·√(F_y/E) − 0.738) ≤ M_p",
            "φ_b = 0.90 (LRFD),   Ω_b = 1.67 (ASD)",
        ),
        assumptions=("Doubly symmetric closed section bent about one principal axis.",),
        limitations=(
            "Slender flanges (effective width) and slender webs are refused.",
            "Lateral-torsional buckling, which the 2016 edition added for very long rectangular members bent "
            "about the major axis, is not checked; it rarely governs before deflection does.",
        ),
        sources=(AISC_F7,),
        related=("mechanical/G-1202", "mechanical/G-3404", "mechanical/G-3007", "mechanical/G-4001"),
        formula=_formula,
    )
)
