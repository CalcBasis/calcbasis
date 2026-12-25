"""mechanical/G-7735 — stainless steel I-shape or channel bent about the minor axis, AISC 370-25 section F6."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

MODULUS = {"austenitic": 193000.0, "duplex": 200000.0}


CALC_ID = "mechanical/G-7735"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    modulus, fy = MODULUS[v["alloy_family"]], v["yield_strength"]
    plastic, elastic = v["plastic_modulus"] * 1e3, v["section_modulus"] * 1e3
    if plastic < elastic:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the plastic modulus is below the elastic one. No result is returned.",
            hint="Exchange the two values.",
        )
    root, full, first = sqrt(modulus / fy), fy * plastic, fy * elastic
    out = {}
    if v["shape"] == "channel_tips_in_tension":
        if v["web_depth"] is None or v["web_thickness"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the web of the channel is in compression, and its size is missing. No result is returned.",
                hint="Enter web_depth and web_thickness.",
            )
        slender, compact, limit = v["web_depth"] / v["web_thickness"], 1.17 * root, 1.24 * root
        if slender > 1.5 * limit:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the web of the channel is too slender, h/t_w = {slender:.0f}. No result is returned.",
                hint=f"Section F6 ends at 1.5 times the limit, here {1.5 * limit:.0f}. Use a thicker web.",
            )
        local = full if slender <= compact else first
    else:
        width = v["flange_width"] / 2.0 if v["shape"] == "i_shape" else v["flange_width"]
        slender, compact, limit = width / v["flange_thickness"], 0.33 * root, 0.41 * root
        local = full
        if slender > limit:
            part = sqrt(0.425 * pi**2 * modulus / (12.0 * 0.91) / slender**2 / fy)
            effective = min(0.772 * width * (1.0 - 0.10 * part) * part, width)
            out["effective_width"] = effective
            if v["effective_modulus"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the flanges are slender. Their effective width is {effective:.1f} mm of {width:.1f} mm on the compression side. No result is returned.",
                    hint="Calculate the section modulus with this width for the parts in compression and enter it as effective_modulus.",
                )
            if v["effective_modulus"] * 1e3 > elastic:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the effective section modulus is above the full one. No result is returned.",
                    hint="Check the two values.",
                )
            local = fy * v["effective_modulus"] * 1e3
    if compact < slender <= limit:
        local = full - (full - first) * (slender - compact) / (limit - compact)
    nominal = min(full, local) / 1e6
    out |= {
        "nominal_strength": nominal,
        "plastic_moment": full / 1e6,
        "buckling_strength": local / 1e6,
        "slenderness": slender,
        "compact_limit": compact,
        "slender_limit": limit,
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
        name="Stainless steel I-shape or channel bent about the weak axis (AISC 370-25)",
        version="1.0.0",
        summary="Flexural strength of a stainless steel I-shape or channel about its minor axis, with local buckling of the flanges or of the web of a channel, ANSI/AISC 370-25 section F6.",
        keywords=(
            "AISC 370",
            "stainless steel member",
            "不锈钢结构 美标",
            "stainless weak axis bending",
            "stainless minor axis flexure",
            "stainless channel weak axis",
            "AISC 370 F6",
            "stainless flange local buckling minor axis",
            "不锈钢 弱轴受弯",
            "不锈钢工字钢 绕弱轴",
            "不锈钢槽钢 绕弱轴",
        ),
        inputs=(
            Param(
                "alloy_family",
                "Family of the stainless steel. It sets the modulus of elasticity: 193,000 MPa for austenitic and 200,000 MPa for duplex steel.",
                kind="choice",
                choices=("austenitic", "duplex"),
            ),
            Param("yield_strength", "Specified minimum yield stress.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "shape",
                "i_shape: I-shape. channel_tips_in_compression: channel with the flange tips in compression. channel_tips_in_tension: channel with its web in compression.",
                kind="choice",
                choices=("i_shape", "channel_tips_in_compression", "channel_tips_in_tension"),
            ),
            Param("flange_width", "Full width of the flange.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Design thickness of the flange.", unit="mm", symbol="t_f", **_POS),
            Param(
                "web_depth",
                "Clear depth of the web. For a channel with its web in compression.",
                unit="mm",
                symbol="h",
                required=False,
                **_POS,
            ),
            Param("web_thickness", "Design thickness of the web.", unit="mm", symbol="t_w", required=False, **_POS),
            Param(
                "plastic_modulus", "Plastic section modulus about the minor axis.", unit="cm^3", symbol="Z_y", **_POS
            ),
            Param(
                "section_modulus",
                "Elastic section modulus about the minor axis: for the flange tips. This is the edge in compression for tips in compression, the edge in tension for tips in tension.",
                unit="cm^3",
                symbol="S_y",
                **_POS,
            ),
            Param(
                "effective_modulus",
                "Section modulus with the effective width of slender flanges. Only for slender flanges.",
                unit="cm^3",
                symbol="S_ye",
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
            Output(
                "buckling_strength",
                "Nominal strength for local buckling. Equal to M_p for a compact part.",
                "kN*m",
                "M_b",
            ),
            Output("slenderness", "Width over thickness of the part in compression.", "1", "λ"),
            Output("compact_limit", "Limit of a compact part.", "1", "λ_p"),
            Output("slender_limit", "Limit of a noncompact part.", "1", "λ_r"),
            Output("effective_width", "Effective width of a slender flange part.", "mm", "b_e", intermediate=True),
        ),
        formulas=(
            "M_p = F_y·Z_y",
            "flanges: λ = b/t_f, b = b_f/2 (I-shape), b_f (channel)",
            "flanges: λ_p = 0.33·√(E/F_y), λ_r = 0.41·√(E/F_y)",
            "channel web: λ = h/t_w, λ_p = 1.17·√(E/F_y), λ_r = 1.24·√(E/F_y)",
            "λ_p < λ ≤ λ_r: M_b = M_p − (M_p − F_y·S_y)·(λ − λ_p)/(λ_r − λ_p)",
            "slender flanges: M_b = F_y·S_ye",
            "b_e = 0.772·b·(1 − 0.10·√(F_el/F_y))·√(F_el/F_y) ≤ b",
            "F_el = 0.425·π²·E/(12·(1 − 0.3²)·λ²)",
            "slender channel web, λ ≤ 1.5·λ_r: M_b = F_y·S_y",
            "M_n = min(M_p, M_b), φ = 0.90, Ω = 1.67",
        ),
        assumptions=(
            "Lateral-torsional buckling does not occur about the minor axis.",
            "There is no cap of 1.6 times the yield moment, unlike AISC 360.",
        ),
        limitations=(
            "A channel loaded away from its shear centre also twists.",
            "Shear and deflection need their own checks.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-25, Specification for Structural Stainless Steel Buildings, December 8, 2025",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section F6, equations F6-1 to F6-5, F3-3 and F3-4; Table B4.1b, cases 4 and 7",
                note="Yielding and local buckling of flanges and of a channel web. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7721",
            "mechanical/G-7737",
            "mechanical/G-7404",
        ),
        formula=_formula,
    )
)
