"""mechanical/G-7733 — square or rectangular stainless steel tube in bending, AISC 370-25 section F7."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

MODULUS = {"austenitic": 193000.0, "duplex": 200000.0}


def _effective(width, thickness, modulus, fy, k, stress=None):
    elastic = stress if stress is not None else k * pi**2 * modulus / (12.0 * 0.91) * (thickness / width) ** 2
    part = sqrt(elastic / fy)
    if part >= 1.6:
        return width
    return min(0.772 * width * (1.0 - 0.10 * part) * part, width)


CALC_ID = "mechanical/G-7733"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    modulus, fy = MODULUS[v["alloy_family"]], v["yield_strength"]
    high, wide, tw, tf = v["height"], v["width"], v["web_thickness"], v["flange_thickness"] or v["web_thickness"]
    if v["shape"] == "cold_formed_tube":
        if tf != tw:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a cold-formed tube has one wall thickness. No result is returned.",
                hint="Leave out flange_thickness, or choose welded_box.",
            )
        edge = 1.5 * tw if v["outer_radius"] is None else v["outer_radius"]
        if v["outer_radius"] is not None and edge < tw:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the outer corner radius is below the wall thickness. No result is returned.",
                hint="Check the corner radius.",
            )
    else:
        edge = 0.0
    if v["shape"] == "cold_formed_tube":
        flat_b, flat_h = wide - 2.0 * edge, high - 2.0 * edge
    else:
        flat_b, flat_h = wide - 2.0 * tw, high - 2.0 * tf
    if min(flat_b, flat_h) <= 0.0 or min(wide - 2.0 * tw, high - 2.0 * tf) <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the walls fill the section. No result is returned.",
            hint="Check the outside dimensions and the wall thickness.",
        )
    if flat_h / flat_b > 3.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: h/b is above 3, the limit of section F7. No result is returned.",
            hint="Use a wider section, or check lateral-torsional buckling by another method.",
        )
    elastic, plastic, area = v["section_modulus"] * 1e3, v["plastic_modulus"] * 1e3, v["area"] * 1e2
    if plastic < elastic:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the plastic modulus is below the elastic one. No result is returned.",
            hint="Exchange the two values.",
        )
    root = sqrt(modulus / fy)
    lam_f, lam_w = flat_b / tf, flat_h / tw
    full, first = fy * plastic, fy * elastic
    flange = web = full
    effective, used = flat_b, elastic
    if lam_f > 1.24 * root:
        effective = _effective(flat_b, tf, modulus, fy, 4.0, v["buckling_stress"])
        lost, arm = (flat_b - effective) * tf, (high - tf) / 2.0
        shift = lost * arm / (area - lost)
        inertia = elastic * high / 2.0 - lost * arm**2 - (area - lost) * shift**2
        used = inertia / (high / 2.0 + shift)
        flange = fy * used
        ctx.warn("slender_flange", "The compression flange is slender. Its effective width is used.")
    elif lam_f > 1.17 * root:
        flange = min(full - (full - first) * (lam_f / root - 1.17) / 0.07, full)
    factor = 1.0
    if lam_w > 3.01 * root:
        ratio = min(2.0 * flat_h * tw / (flat_b * tf), 10.0)
        factor = min(1.0 - ratio / (1200.0 + 300.0 * ratio) * (lam_w - 3.01 * root), 1.0)
        web = factor * min(first, fy * used)
        ctx.warn("slender_web", "The webs are slender. The strength is reduced by the factor R_pg.")
    elif lam_w > 2.54 * root:
        web = min(full - (full - first) * (lam_w / root - 2.54) / 0.47, full)
    nominal = min(full, flange, web) / 1e6
    out = {
        "nominal_strength": nominal,
        "plastic_moment": full / 1e6,
        "flange_strength": flange / 1e6,
        "web_strength": web / 1e6,
        "flange_slenderness": lam_f,
        "flange_plastic_limit": 1.17 * root,
        "flange_limit": 1.24 * root,
        "web_slenderness": lam_w,
        "web_plastic_limit": 2.54 * root,
        "web_limit": 3.01 * root,
        "effective_width": effective,
        "effective_modulus": used / 1e3,
        "web_factor": factor,
    }

    out["design_strength"], out["allowable_strength"] = 0.90 * nominal, nominal / 1.67
    if v["moment"] is not None:
        out["use"] = v["moment"] / out["design_strength"]
        if out["use"] > 1.0:
            ctx.warn("strength_exceeded", "The factored moment is above the design strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stainless steel square and rectangular tube in bending (AISC 370-25)",
        version="1.0.0",
        summary="Flexural strength of a square or rectangular stainless steel tube or welded box, with local buckling of the compression flange and of the webs, ANSI/AISC 370-25 section F7.",
        keywords=(
            "AISC 370",
            "stainless steel member",
            "不锈钢结构 美标",
            "stainless HSS bending",
            "stainless rectangular tube beam",
            "stainless box section flexural strength",
            "AISC 370 F7",
            "stainless flange local buckling",
            "stainless effective width bending",
            "不锈钢方管 受弯",
            "不锈钢矩形管 梁",
            "不锈钢箱形梁 局部屈曲",
        ),
        inputs=(
            Param(
                "alloy_family",
                "Family of the stainless steel. It sets the modulus of elasticity: 193,000 MPa for austenitic and 200,000 MPa for duplex steel.",
                kind="choice",
                choices=("austenitic", "duplex"),
            ),
            Param(
                "yield_strength",
                "Specified minimum yield stress. For a cold-formed tube the average yield stress of section B4.3 is also permitted.",
                unit="MPa",
                symbol="F_y",
                **_POS,
            ),
            Param(
                "shape",
                "cold_formed_tube: rounded corners. welded_box: sharp corners.",
                kind="choice",
                choices=("cold_formed_tube", "welded_box"),
                default="cold_formed_tube",
                default_reason="Most common product.",
            ),
            Param("height", "Outside height, in the plane of bending.", unit="mm", symbol="H", **_POS),
            Param("width", "Outside width.", unit="mm", symbol="B", **_POS),
            Param(
                "web_thickness",
                "Design thickness of the webs. Use the design thickness: 0.95 times the nominal one for hollow sections and for parts up to 5 mm, unless the product standard keeps the tolerance within 5 %.",
                unit="mm",
                symbol="t_w",
                **_POS,
            ),
            Param(
                "flange_thickness",
                "Design thickness of the flanges of a welded box, if it is different.",
                unit="mm",
                symbol="t_f",
                required=False,
                **_POS,
            ),
            Param(
                "outer_radius",
                "Outside corner radius of a cold-formed tube. Leave out if it is not known: the flat widths are then the outside dimensions minus 3 t.",
                unit="mm",
                symbol="r_o",
                required=False,
                **_POS,
            ),
            Param("area", "Area of the section with the design thickness.", unit="cm^2", symbol="A", **_POS),
            Param(
                "section_modulus", "Elastic section modulus with the design thickness.", unit="cm^3", symbol="S", **_POS
            ),
            Param(
                "plastic_modulus", "Plastic section modulus with the design thickness.", unit="cm^3", symbol="Z", **_POS
            ),
            Param(
                "buckling_stress",
                "Elastic local buckling stress of the full section, if you have calculated it. Leave out to take the flange as a plate of its own, which is safe.",
                unit="MPa",
                symbol="F_el",
                required=False,
                **_POS,
            ),
            Param("moment", "Factored moment (LRFD).", unit="kN*m", symbol="M_u", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("design_strength", "Design flexural strength, LRFD.", "kN*m", "φ·M_n"),
            Output("allowable_strength", "Allowable flexural strength, ASD.", "kN*m", "M_n/Ω"),
            Output("use", "Moment over design strength.", "1", "U"),
            Output("nominal_strength", "Nominal strength.", "kN*m", "M_n"),
            Output("plastic_moment", "Plastic moment.", "kN*m", "M_p"),
            Output("flange_strength", "Nominal strength for local buckling of the flange.", "kN*m", "M_f"),
            Output("web_strength", "Nominal strength for local buckling of the webs.", "kN*m", "M_w"),
            Output("flange_slenderness", "Flat width over thickness of the flange.", "1", "λ_f"),
            Output("flange_plastic_limit", "Limit of a compact flange.", "1", "λ_pf"),
            Output("flange_limit", "Limit of a noncompact flange.", "1", "λ_rf"),
            Output("web_slenderness", "Flat height over thickness of the web.", "1", "λ_w"),
            Output("web_plastic_limit", "Limit of a compact web.", "1", "λ_pw"),
            Output("web_limit", "Limit of a noncompact web.", "1", "λ_rw"),
            Output(
                "effective_width", "Effective flat width of the compression flange.", "mm", "b_e", intermediate=True
            ),
            Output("effective_modulus", "Section modulus with the effective width.", "cm^3", "S_e", intermediate=True),
            Output("web_factor", "Reduction factor for slender webs.", "1", "R_pg", intermediate=True),
        ),
        formulas=(
            "M_p = F_y·Z",
            "λ_f = b/t_f, λ_w = h/t_w; b, h: flat widths",
            "q = √(E/F_y), λ_pf = 1.17·q, λ_rf = 1.24·q, λ_pw = 2.54·q, λ_rw = 3.01·q",
            "λ_pf < λ_f ≤ λ_rf: M_f = M_p − (M_p − F_y·S)·(λ_f − λ_pf)/(λ_rf − λ_pf)",
            "λ_f > λ_rf: M_f = F_y·S_e",
            "b_e = 0.772·b·(1 − 0.10·√(F_el/F_y))·√(F_el/F_y) ≤ b",
            "F_el = 4·π²·E/(12·(1 − 0.3²)·λ_f²)",
            "λ_pw < λ_w ≤ λ_rw: M_w = M_p − (M_p − F_y·S)·(λ_w − λ_pw)/(λ_rw − λ_pw)",
            "λ_w > λ_rw: M_w = R_pg·F_y·min(S, S_e)",
            "R_pg = 1 − a_w·(λ_w − λ_rw)/(1200 + 300·a_w) ≤ 1, a_w = 2·h·t_w/(b·t_f) ≤ 10",
            "M_n = min(M_p, M_f, M_w), φ = 0.90, Ω = 1.67",
        ),
        assumptions=(
            "S_e is found for the section without the part b − b_e of the compression flange, with the shift of the neutral axis.",
            "Lateral-torsional buckling does not govern for h/b up to 3.",
        ),
        limitations=(
            "Shear, torsion and concentrated loads need their own checks. Shear and torsion are in mechanical/G-7738.",
            "Deflection often governs. Stainless steel deflects more than carbon steel at high stress, see mechanical/G-7404.",
            "A second effective width formula, only for cold-formed tubes, is not used.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-25, Specification for Structural Stainless Steel Buildings, December 8, 2025",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section F7, equations F7-1 to F7-7, F3-3, F3-4 and F5-4; Table B4.1b, cases 5 and 7; section B4.1b; section E7 for k = 4",
                note="Yielding, local buckling and effective width. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Section modulus of the section without the ineffective part of the flange.",
            ),
        ),
        related=(
            "mechanical/G-7738",
            "mechanical/G-7737",
            "mechanical/G-7734",
            "mechanical/G-7404",
        ),
        formula=_formula,
    )
)
