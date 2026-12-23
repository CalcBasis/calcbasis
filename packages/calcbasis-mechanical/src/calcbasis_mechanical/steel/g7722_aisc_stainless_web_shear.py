"""mechanical/G-7722 — shear strength of a stainless steel web, AISC 370-21 section G2.1."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

MODULUS = {"austenitic": 193000.0, "duplex": 200000.0}


CALC_ID = "mechanical/G-7722"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    modulus, fy = MODULUS[v["alloy_family"]], v["yield_strength"]
    slender = v["clear_web_depth"] / v["web_thickness"]
    if v["clear_web_depth"] >= v["depth"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the clear web depth is not below the depth of the member. No result is returned.",
            hint="Enter the clear distance between the flanges.",
        )
    factor = 5.34
    if v["stiffener_spacing"] is not None:
        ratio = v["stiffener_spacing"] / v["clear_web_depth"]
        if ratio <= 3.0:
            factor = 5.0 + 5.0 / ratio**2
        else:
            ctx.warn(
                "stiffeners_too_far",
                f"The stiffener spacing is {ratio:.1f} times the web depth. Above 3 the stiffeners do not help.",
            )
    root = sqrt(factor * modulus / fy)
    coefficient = 1.2 if slender <= 0.59 * root else 1.55 * root / (0.7 * root + slender)
    nominal = 0.6 * fy * v["depth"] * v["web_thickness"] * coefficient / 1e3
    out = {
        "design_strength": 0.90 * nominal,
        "allowable_strength": nominal / 1.67,
        "nominal_strength": nominal,
        "shear_coefficient": coefficient,
        "web_slenderness": slender,
        "full_strength_limit": 0.59 * root,
        "plate_factor": factor,
    }
    if v["shear"] is not None:
        out["use"] = v["shear"] / out["design_strength"]
        if out["use"] > 1.0:
            ctx.warn("strength_exceeded", "The factored shear is above the design strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of a stainless steel web (AISC 370)",
        version="1.0.0",
        summary="Shear strength of the web of a stainless steel I-shaped member or channel, with or without transverse stiffeners and without tension field action, ANSI/AISC 370-21 section G2.1.",
        keywords=(
            "AISC 370",
            "stainless steel member",
            "不锈钢结构 美标",
            "stainless steel shear strength",
            "stainless web shear buckling",
            "AISC 370 G2",
            "stainless beam shear",
            "不锈钢 腹板 受剪",
            "不锈钢梁 剪切",
        ),
        inputs=(
            Param(
                "alloy_family",
                "Family of the stainless steel. It sets the modulus of elasticity: 193,000 MPa for austenitic and 200,000 MPa for duplex steel.",
                kind="choice",
                choices=("austenitic", "duplex"),
            ),
            Param("yield_strength", "Specified minimum yield stress.", unit="MPa", symbol="F_y", **_POS),
            Param("depth", "Overall depth of the member.", unit="mm", symbol="d", **_POS),
            Param(
                "clear_web_depth",
                "Clear distance between the flanges, less the fillets of a rolled shape.",
                unit="mm",
                symbol="h",
                **_POS,
            ),
            Param("web_thickness", "Design thickness of the web.", unit="mm", symbol="t_w", **_POS),
            Param(
                "stiffener_spacing",
                "Clear distance between transverse stiffeners. Leave out without stiffeners.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param("shear", "Factored shear force (LRFD).", unit="kN", symbol="V_u", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("design_strength", "Design strength, LRFD.", "kN", "φ_v·V_n"),
            Output("allowable_strength", "Allowable strength, ASD.", "kN", "V_n/Ω"),
            Output("use", "Shear over design strength.", "1", "U"),
            Output("nominal_strength", "Nominal strength.", "kN", "V_n"),
            Output("shear_coefficient", "Web shear strength coefficient.", "1", "C_v1"),
            Output("web_slenderness", "Web depth over thickness.", "1", "h/t_w", intermediate=True),
            Output("full_strength_limit", "Largest ratio with the full coefficient.", "1", "λ_v", intermediate=True),
            Output("plate_factor", "Plate shear buckling coefficient.", "1", "k_v", intermediate=True),
        ),
        formulas=(
            "k_v = 5.34 without stiffeners or a/h > 3; 5 + 5/(a/h)² with them",
            "λ_v = 0.59·√(k_v·E/F_y)",
            "h/t_w ≤ λ_v: C_v1 = 1.2",
            "h/t_w > λ_v: C_v1 = 1.55·√(k_v·E/F_y)/(0.7·√(k_v·E/F_y) + h/t_w)",
            "V_n = 0.6·F_y·d·t_w·C_v1",
            "φ·V_n = 0.90·V_n, V_n/Ω = V_n/1.67",
        ),
        assumptions=(
            "The available strength uses a resistance factor of 0.90 (LRFD) or a safety factor of 1.67 (ASD).",
        ),
        limitations=(
            "Tension field action is not used.",
            "Stiffeners need their own check.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-21, Specification for Structural Stainless Steel Buildings, June 11, 2021",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/globalassets/aisc/publications/standards/a370-21w.pdf",
                license_status="method_cited",
                section="Section G2.1, equations G2-1 to G2-4; section G1",
                note="Shear coefficient and plate buckling coefficient. Method cited; text not reproduced. Read on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-7721",
            "mechanical/G-7405",
        ),
        formula=_formula,
    )
)
