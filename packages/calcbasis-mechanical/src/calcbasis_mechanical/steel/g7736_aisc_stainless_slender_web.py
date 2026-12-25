"""mechanical/G-7736 — stainless steel I-shaped beam with a slender web, AISC 370-25 section F5."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

MODULUS = {"austenitic": 193000.0, "duplex": 200000.0}


def _section(bc, tc, bt, tt, h, tw):
    # plates from the compression side: width, thickness, distance of the centre from the compression edge
    plates = ((bc, tc, tc / 2.0), (tw, h, tc + h / 2.0), (bt, tt, tc + h + tt / 2.0))
    area = sum(b * t for b, t, _ in plates)
    centre = sum(b * t * y for b, t, y in plates) / area
    inertia = sum(b * t**3 / 12.0 + b * t * (y - centre) ** 2 for b, t, y in plates)
    return centre, inertia


CALC_ID = "mechanical/G-7736"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    modulus, fy = MODULUS[v["alloy_family"]], v["yield_strength"]
    bc, tc, h, tw = v["compression_flange_width"], v["compression_flange_thickness"], v["web_depth"], v["web_thickness"]
    bt = bc if v["tension_flange_width"] is None else v["tension_flange_width"]
    tt = tc if v["tension_flange_thickness"] is None else v["tension_flange_thickness"]
    twin = bt == bc and tt == tc
    if tw >= min(bc, bt):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the web is thicker than a flange is wide. No result is returned.",
            hint="Check the plate sizes.",
        )
    cb = v["moment_factor"]
    if cb > 1.67:
        cb = 1.67
        ctx.warn("moment_factor_limited", "C_b was reduced to 1.67, the upper limit of AISC 370-25.")
    centre, inertia = _section(bc, tc, bt, tt, h, tw)
    s_c, s_t = inertia / centre, inertia / (tc + h + tt - centre)
    root = sqrt(modulus / fy)
    slender, limit = 2.0 * (centre - tc) / tw, 3.01 * root
    if centre <= tc:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the neutral axis is in the compression flange. No result is returned.",
            hint="Check the plate sizes.",
        )
    if slender <= limit:
        if twin and slender <= 2.54 * root:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the web is compact, h_c/t_w = {slender:.0f}. No result is returned.",
                hint="Use the calculation for compact stainless beams, mechanical/G-7721.",
            )
        ctx.warn("web_not_slender", "The web is not slender. The method is permitted but gives a safe, low strength.")
    ratio = min(2.0 * (centre - tc) * tw / (bc * tc), 10.0)
    factor = min(1.0 - ratio / (1200.0 + 300.0 * ratio) * (slender - limit), 1.0)
    if factor <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the web is so slender that no bending strength is left. No result is returned.",
            hint="Use a thicker web.",
        )
    full = factor * fy * s_c

    weak_c = tc * bc**3 / 12.0
    weak = weak_c + tt * bt**3 / 12.0 + h * tw**3 / 12.0
    apart = h + (tc + tt) / 2.0
    radius = sqrt(weak * apart / (2.0 * s_c)) if twin else bc / sqrt(12.0 * (1.0 + ratio / 6.0))
    torsion = (bc * tc**3 + bt * tt**3 + h * tw**3) / 3.0
    if not twin and weak_c / weak <= 0.23:
        torsion = 0.0
    part_j = torsion / (s_c * apart)

    def length_at(stress, reduction):
        part = stress / (v["beta_lt"] * modulus)
        return 1.95 * reduction * radius / part * sqrt(part_j + sqrt(part_j**2 + 6.76 * part**2))

    first, last, length = length_at(fy, v["beta_y"]), length_at(0.30 * fy, 1.0), v["unbraced_length"]
    if first >= last:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the limiting lengths are not in order. No result is returned.",
            hint="Check the two coefficients of Table F2.1.",
        )
    if length <= first:
        lateral = full
    elif length <= last:
        part = (length - first) / (last - first)
        lateral = min(cb * factor * fy * s_c * (1.0 - 0.70 * part ** (0.60 - 0.40 * part)), full)
    else:
        long = length / radius
        critical = cb * pi**2 * modulus / long**2 * sqrt(1.0 + 0.078 * part_j * long**2)
        lateral = min(v["beta_lt"] * factor * critical * s_c, full)

    lam_f = bc / (2.0 * tc)
    flange, effective = full, bc
    if lam_f > 0.41 * root:
        share = sqrt(0.425 * pi**2 * modulus / (12.0 * 0.91) / lam_f**2 / fy)
        effective = min(0.772 * (1.0 - 0.10 * share) * share, 1.0) * bc
        moved, less = _section(effective, tc, bt, tt, h, tw)
        flange = factor * fy * less / moved
        ctx.warn("slender_flange", "The compression flange is slender. Its effective width is used.")
    tension = fy * s_t if s_t < s_c else None
    nominal = min(x for x in (full, lateral, flange, tension) if x is not None) / 1e6
    out = {
        "nominal_strength": nominal,
        "yield_strength_moment": full / 1e6,
        "lateral_strength": lateral / 1e6,
        "flange_strength": flange / 1e6,
        "web_factor": factor,
        "web_slenderness": slender,
        "web_limit": limit,
        "yield_length": first / 1e3,
        "elastic_length": last / 1e3,
        "compression_modulus": s_c / 1e3,
        "tension_modulus": s_t / 1e3,
        "torsion_radius": radius,
        "effective_width": effective,
    }
    if tension is not None:
        out["tension_strength"] = tension / 1e6

    out["design_strength"], out["allowable_strength"] = 0.90 * nominal, nominal / 1.67
    if v["moment"] is not None:
        out["use"] = v["moment"] / out["design_strength"]
        if out["use"] > 1.0:
            ctx.warn("strength_exceeded", "The factored moment is above the design strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stainless steel plate girder with a slender web: bending (AISC 370-25)",
        version="1.0.0",
        summary="Flexural strength of a welded stainless steel I-section with a slender web, from its plate sizes: yielding, lateral-torsional buckling, buckling of the compression flange and yielding of the tension flange, ANSI/AISC 370-25 section F5.",
        keywords=(
            "AISC 370",
            "stainless steel member",
            "不锈钢结构 美标",
            "stainless plate girder",
            "stainless slender web beam",
            "stainless Rpg",
            "AISC 370 F5",
            "stainless welded I girder bending",
            "stainless singly symmetric beam",
            "不锈钢板梁 受弯",
            "不锈钢 细长腹板",
            "不锈钢焊接工字梁",
        ),
        inputs=(
            Param(
                "alloy_family",
                "Family of the stainless steel. It sets the modulus of elasticity: 193,000 MPa for austenitic and 200,000 MPa for duplex steel.",
                kind="choice",
                choices=("austenitic", "duplex"),
            ),
            Param("yield_strength", "Specified minimum yield stress.", unit="MPa", symbol="F_y", **_POS),
            Param("compression_flange_width", "Width of the compression flange.", unit="mm", symbol="b_fc", **_POS),
            Param(
                "compression_flange_thickness",
                "Design thickness of the compression flange.",
                unit="mm",
                symbol="t_fc",
                **_POS,
            ),
            Param(
                "tension_flange_width",
                "Width of the tension flange. Leave out if both flanges are the same.",
                unit="mm",
                symbol="b_ft",
                required=False,
                **_POS,
            ),
            Param(
                "tension_flange_thickness",
                "Design thickness of the tension flange. Leave out if both flanges are the same.",
                unit="mm",
                symbol="t_ft",
                required=False,
                **_POS,
            ),
            Param("web_depth", "Clear depth of the web between the flanges.", unit="mm", symbol="h", **_POS),
            Param("web_thickness", "Design thickness of the web.", unit="mm", symbol="t_w", **_POS),
            Param(
                "unbraced_length",
                "Distance between the points where the compression flange is braced.",
                unit="mm",
                symbol="L_b",
                **_POS,
            ),
            Param(
                "moment_factor",
                "Factor for a moment that changes along the unbraced length. Values above 1.67 are reduced to 1.67.",
                unit="1",
                symbol="C_b",
                default=1.0,
                default_reason="Uniform moment, safe.",
                hard_max=3.0,
                **_POS,
            ),
            Param(
                "beta_lt",
                "Coefficient β_LT from Table F2.1 of AISC 370 for the alloy family.",
                unit="1",
                symbol="β_LT",
                hard_max=1.0,
                **_POS,
            ),
            Param("beta_y", "Coefficient β_y,LT from the same row.", unit="1", symbol="β_y,LT", hard_max=1.0, **_POS),
            Param("moment", "Factored moment (LRFD).", unit="kN*m", symbol="M_u", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("design_strength", "Design flexural strength, LRFD.", "kN*m", "φ·M_n"),
            Output("allowable_strength", "Allowable flexural strength, ASD.", "kN*m", "M_n/Ω"),
            Output("use", "Moment over design strength.", "1", "U"),
            Output("nominal_strength", "Nominal strength.", "kN*m", "M_n"),
            Output("yield_strength_moment", "Nominal strength for yielding of the compression flange.", "kN*m", "M_yf"),
            Output("lateral_strength", "Nominal strength for lateral-torsional buckling.", "kN*m", "M_LT"),
            Output("flange_strength", "Nominal strength for local buckling of the compression flange.", "kN*m", "M_f"),
            Output(
                "tension_strength",
                "Nominal strength for yielding of the tension flange, where it is checked.",
                "kN*m",
                "M_t",
            ),
            Output("web_factor", "Reduction factor for the slender web.", "1", "R_pg"),
            Output("web_slenderness", "Slenderness of the web.", "1", "λ_w"),
            Output("web_limit", "Limit of a noncompact web.", "1", "λ_rw"),
            Output(
                "yield_length", "Unbraced length up to which lateral-torsional buckling does not count.", "m", "L_y"
            ),
            Output("elastic_length", "Unbraced length above which buckling is elastic.", "m", "L_r"),
            Output(
                "compression_modulus",
                "Elastic section modulus for the compression edge.",
                "cm^3",
                "S_xc",
                intermediate=True,
            ),
            Output(
                "tension_modulus", "Elastic section modulus for the tension edge.", "cm^3", "S_xt", intermediate=True
            ),
            Output(
                "torsion_radius", "Radius of gyration for lateral-torsional buckling.", "mm", "r_t", intermediate=True
            ),
            Output("effective_width", "Effective width of the compression flange.", "mm", "b_e", intermediate=True),
        ),
        formulas=(
            "M_yf = R_pg·F_y·S_xc",
            "λ_w = h_c/t_w, λ_rw = 3.01·√(E/F_y), a_w = h_c·t_w/(b_fc·t_fc) ≤ 10",
            "R_pg = 1 − a_w·(λ_w − λ_rw)/(1200 + 300·a_w) ≤ 1",
            "x = (L_b − L_y)/(L_r − L_y)",
            "L_y < L_b ≤ L_r: M_LT = C_b·M_yf·(1 − 0.70·x^(0.60 − 0.40·x)) ≤ M_yf",
            "L_b > L_r: M_LT = β_LT·R_pg·F_cr·S_xc ≤ M_yf",
            "j = J/(S_xc·h_o), F_cr = C_b·π²·E/(L_b/r_t)²·√(1 + 0.078·j·(L_b/r_t)²)",
            "p(F) = F/(β_LT·E), g(F) = 1.95·r_t/p·√(j + √(j² + 6.76·p²))",
            "L_y = β_y,LT·g(F_y), L_r = g(0.30·F_y)",
            "equal flanges: r_t = √(I_y·h_o/(2·S_xc)); other: r_t = b_fc/√(12·(1 + a_w/6))",
            "slender flange: M_f = R_pg·F_y·S_xe with b_e = 0.772·b_fc·(1 − 0.10·s)·s ≤ b_fc",
            "s = √(F_el/F_y), F_el = 0.425·π²·E/(12·(1 − 0.3²)·(b_fc/(2·t_fc))²)",
            "S_xt < S_xc: M_t = F_y·S_xt",
            "M_n = min(M_yf, M_LT, M_f, M_t), φ = 0.90, Ω = 1.67",
        ),
        assumptions=(
            "The section is built from three plates. Welds are left out.",
            "The web is in the middle of both flanges.",
            "J is taken as zero for unequal flanges when the compression flange has 23 % or less of I_y.",
        ),
        limitations=(
            "Shear, flange buckling into the web, web crippling and stiffeners need their own checks. The shear of the web is in mechanical/G-7722.",
            "A cover plate or channel cap on the flange is not covered.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-25, Specification for Structural Stainless Steel Buildings, December 8, 2025",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section F5, equations F5-1 to F5-6; equations F2-5 to F2-9, F3-3, F3-4, F4-6 to F4-13; Table B4.1b",
                note="Slender-web beams. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Section properties of three plates, and of the section with the effective flange.",
            ),
        ),
        related=(
            "mechanical/G-7721",
            "mechanical/G-7722",
            "mechanical/G-7737",
            "mechanical/G-7404",
        ),
        formula=_formula,
    )
)
