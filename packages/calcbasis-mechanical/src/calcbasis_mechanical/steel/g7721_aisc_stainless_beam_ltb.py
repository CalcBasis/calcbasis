"""mechanical/G-7721 — stainless steel I-shaped beam or channel, AISC 370-25 section F2."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

MODULUS = {"austenitic": 193000.0, "duplex": 200000.0}


CALC_ID = "mechanical/G-7721"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    modulus, fy = MODULUS[v["alloy_family"]], v["yield_strength"]
    factor_b = v["moment_factor"]
    if factor_b > 1.67:
        factor_b = 1.67
        ctx.warn("moment_factor_limited", "C_b was reduced to 1.67, the upper limit of AISC 370-25.")
    sx, zx = v["section_modulus"] * 1e3, v["plastic_modulus"] * 1e3
    if zx < sx:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the plastic modulus is below the elastic one. No result is returned.",
            hint="Exchange the two values.",
        )
    iy, cw = v["weak_inertia"] * 1e4, v["warping_constant"] * 1e6
    depth, length = v["flange_distance"], v["unbraced_length"]
    radius = sqrt(sqrt(iy * cw) / sx)
    shape = 1.0 if v["shape"] == "i_shape" else depth / 2.0 * sqrt(iy / cw)
    torsion = v["torsion_constant"] * 1e4 * shape / (sx * depth)
    plastic, elastic = fy * zx, fy * sx

    def limit(stress, factor):
        part = stress / (v["beta_lt"] * modulus)
        return 1.95 * factor * radius / part * sqrt(torsion + sqrt(torsion**2 + 6.76 * part**2))

    first = v["beta_p"] * radius * sqrt(modulus / fy)
    second, third = limit(fy, v["beta_y"]), limit(0.30 * fy, 1.0)
    if not first < second < third:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the limiting lengths are not in order. No result is returned.",
            hint="Check the units of the section properties and the three coefficients of Table F2.1.",
        )
    if length <= first:
        moment = plastic
    elif length <= second:
        moment = factor_b * (plastic - (plastic - elastic) * (length - first) / (second - first))
    elif length <= third:
        part = (length - second) / (third - second)
        moment = factor_b * (elastic - 0.70 * elastic * part ** (0.60 - 0.40 * part))
    else:
        ratio = length / radius
        stress = factor_b * pi**2 * modulus / ratio**2 * sqrt(1.0 + 0.078 * torsion * ratio**2)
        moment = v["beta_lt"] * stress * sx
    moment = min(moment, plastic) / 1e6
    out = {
        "design_strength": 0.90 * moment,
        "allowable_strength": moment / 1.67,
        "nominal_strength": moment,
        "plastic_moment": plastic / 1e6,
        "plastic_length": first / 1e3,
        "yield_length": second / 1e3,
        "elastic_length": third / 1e3,
        "torsion_radius": radius,
    }
    if v["moment"] is not None:
        out["use"] = v["moment"] / out["design_strength"]
        if out["use"] > 1.0:
            ctx.warn("strength_exceeded", "The factored moment is above the design strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stainless steel beam: yielding and lateral-torsional buckling (AISC 370-25)",
        version="2.0.0",
        summary="Flexural strength of a compact stainless steel I-shaped beam or channel bent about its major axis, with the limits of the unbraced length, ANSI/AISC 370-25 section F2.",
        keywords=(
            "AISC 370",
            "stainless steel member",
            "不锈钢结构 美标",
            "stainless steel beam",
            "stainless lateral torsional buckling",
            "AISC 370 F2",
            "stainless unbraced length",
            "stainless flexural strength",
            "不锈钢梁 受弯",
            "不锈钢梁 整体稳定",
            "不锈钢 弯扭屈曲",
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
                "i_shape: doubly symmetric I-shape. channel: channel.",
                kind="choice",
                choices=("i_shape", "channel"),
                default="i_shape",
                default_reason="Most common beam.",
            ),
            Param(
                "plastic_modulus", "Plastic section modulus about the major axis.", unit="cm**3", symbol="Z_x", **_POS
            ),
            Param(
                "section_modulus", "Elastic section modulus about the major axis.", unit="cm**3", symbol="S_x", **_POS
            ),
            Param("weak_inertia", "Moment of inertia about the weak axis.", unit="cm**4", symbol="I_y", **_POS),
            Param("warping_constant", "Warping constant.", unit="cm**6", symbol="C_w", **_POS),
            Param("torsion_constant", "Torsion constant.", unit="cm**4", symbol="J", **_POS),
            Param("flange_distance", "Distance between the centres of the flanges.", unit="mm", symbol="h_o", **_POS),
            Param(
                "unbraced_length",
                "Distance between lateral braces of the compression flange.",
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
            Param("beta_p", "Coefficient β_p,LT from the same row.", unit="1", symbol="β_p,LT", hard_max=2.0, **_POS),
            Param("beta_y", "Coefficient β_y,LT from the same row.", unit="1", symbol="β_y,LT", hard_max=1.0, **_POS),
            Param(
                "moment",
                "Largest factored moment in the unbraced length (LRFD).",
                unit="kN*m",
                symbol="M_u",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("design_strength", "Design strength, LRFD.", "kN*m", "φ_b·M_n"),
            Output("allowable_strength", "Allowable strength, ASD.", "kN*m", "M_n/Ω"),
            Output("use", "Moment over design strength.", "1", "U"),
            Output("nominal_strength", "Nominal strength.", "kN*m", "M_n"),
            Output("plastic_moment", "Plastic moment.", "kN*m", "M_p"),
            Output("plastic_length", "Unbraced length up to which the plastic moment is reached.", "m", "L_p"),
            Output("yield_length", "Unbraced length up to which the yield moment is reached.", "m", "L_y"),
            Output("elastic_length", "Unbraced length from which buckling is elastic.", "m", "L_r"),
            Output("torsion_radius", "Effective radius of gyration.", "mm", "r_ts", intermediate=True),
        ),
        formulas=(
            "C_b ≤ 1.67",
            "r_ts² = √(I_y·C_w)/S_x",
            "X = J·c/(S_x·h_o), c = 1 for I-shapes, (h_o/2)·√(I_y/C_w) for channels",
            "L_p = β_p,LT·r_ts·√(E/F_y)",
            "L_y = 1.95·β_y,LT·r_ts·(β_LT·E/F_y)·√(X + √(X² + 6.76·(F_y/(β_LT·E))²))",
            "L_r = 1.95·r_ts·(β_LT·E/(0.3·F_y))·√(X + √(X² + 6.76·(0.3·F_y/(β_LT·E))²))",
            "L_b ≤ L_p: M_n = M_p = F_y·Z_x",
            "L_b ≤ L_y: M_n = C_b·(M_p − (M_p − M_y)·(L_b − L_p)/(L_y − L_p)) ≤ M_p",
            "L_b ≤ L_r: M_n = C_b·(M_y − 0.7·M_y·m^(0.6 − 0.4·m)) ≤ M_p, m = (L_b − L_y)/(L_r − L_y)",
            "L_b > L_r: M_n = β_LT·F_cr·S_x ≤ M_p",
            "F_cr = C_b·π²·E/(L_b/r_ts)²·√(1 + 0.078·X·(L_b/r_ts)²)",
            "φ·M_n = 0.90·M_n, M_n/Ω = M_n/1.67",
        ),
        assumptions=(
            "The available strength uses a resistance factor of 0.90 (LRFD) or a safety factor of 1.67 (ASD).",
            "The three coefficients of Table F2.1 are inputs. They differ between austenitic and duplex steel.",
        ),
        limitations=(
            "Web and flanges must be compact.",
            "Shear, web crippling and deflection need their own checks. Stainless steel deflects more than carbon steel at high stress.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-25, Specification for Structural Stainless Steel Buildings, December 8, 2025",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section F2, equations F2-1 to F2-11; section F1",
                note="Yielding, three ranges of lateral-torsional buckling and the limiting lengths. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7405",
            "mechanical/G-7722",
            "mechanical/G-7404",
        ),
        formula=_formula,
    )
)
