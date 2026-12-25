"""mechanical/G-7745 — panel zone of a stainless steel column, AISC 370-25 section J11.6."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7745"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    fy, depth, web = v["yield_strength"], v["column_depth"], v["web_thickness"]
    lrfd = v["design_method"] == "LRFD"
    axial = (1.0 if lrfd else 1.6) * v["axial_force"] * 1e3 / (fy * v["column_area"] * 1e2)
    if axial >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force yields the column. No result is returned.",
            hint="Use a larger column.",
        )
    included = v["panel_deformation"] == "in_analysis"
    extra = 0.0
    if included:
        if v["beam_depth"] is None or v["flange_width"] is None or v["flange_thickness"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the sizes of the beam and the column flange are missing. No result is returned.",
                hint="Enter beam_depth, flange_width and flange_thickness, or choose not_in_analysis.",
            )
        extra = 3.0 * v["flange_width"] * v["flange_thickness"] ** 2 / v["beam_depth"]
        reduction = 1.0 if axial <= 0.75 else 1.9 - 1.2 * axial
    else:
        reduction = 1.0 if axial <= 0.4 else 1.4 - axial
    use = 0.90 if lrfd else 1.0 / 1.67
    nominal = 0.60 * fy * (depth * web + extra) * reduction / 1e3
    out = {
        "available_strength": use * nominal,
        "nominal_strength": nominal,
        "axial_ratio": axial,
        "axial_factor": reduction,
        "flange_part": 0.60 * fy * extra * reduction / 1e3,
    }
    if v["shear"] is not None:
        out["use"] = v["shear"] / out["available_strength"]
        out["needed_thickness"] = max((v["shear"] * 1e3 / (use * 0.60 * fy * reduction) - extra) / depth, 0.0)
        out["doubler_thickness"] = max(out["needed_thickness"] - web, 0.0)
        if out["use"] > 1.0:
            ctx.warn(
                "doubler_needed",
                "The shear is above the strength of the web. Add doubler plates or diagonal stiffeners.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Panel zone shear in a stainless steel column (AISC 370-25)",
        version="1.0.0",
        summary="Shear strength of the web of a stainless steel column between the beam flanges of a moment joint, with the axial force, and the web or doubler thickness that is needed, ANSI/AISC 370-25 section J11.6.",
        keywords=(
            "AISC 370",
            "stainless steel connection",
            "不锈钢连接 美标",
            "stainless panel zone",
            "stainless column web shear",
            "stainless moment connection column",
            "stainless doubler plate",
            "AISC 370 J11.6",
            "不锈钢柱 节点域",
            "不锈钢 节点域抗剪",
            "不锈钢 腹板补强板",
        ),
        inputs=(
            Param("yield_strength", "Specified minimum yield stress.", unit="MPa", symbol="F_y", **_POS),
            Param("column_depth", "Depth of the column.", unit="mm", symbol="d_c", **_POS),
            Param("web_thickness", "Design thickness of the column web.", unit="mm", symbol="t_w", **_POS),
            Param("column_area", "Area of the column.", unit="cm^2", symbol="A_g", **_POS),
            Param(
                "axial_force",
                "Required axial force in the column.",
                unit="kN",
                symbol="P_r",
                hard_min=0.0,
                default=0.0,
                default_reason="No axial force.",
            ),
            Param(
                "design_method",
                "LRFD or ASD. The forces must be of this method.",
                kind="choice",
                choices=("LRFD", "ASD"),
                default="LRFD",
                default_reason="Common in new designs.",
            ),
            Param(
                "panel_deformation",
                "not_in_analysis: the frame analysis leaves out the plastic deformation of the panel zone. in_analysis: it is included; the column flanges then help.",
                kind="choice",
                choices=("not_in_analysis", "in_analysis"),
                default="not_in_analysis",
                default_reason="Common analysis, safe.",
            ),
            Param("beam_depth", "Depth of the beam.", unit="mm", symbol="d_b", required=False, **_POS),
            Param("flange_width", "Width of the column flange.", unit="mm", symbol="b_cf", required=False, **_POS),
            Param(
                "flange_thickness",
                "Design thickness of the column flange.",
                unit="mm",
                symbol="t_cf",
                required=False,
                **_POS,
            ),
            Param(
                "shear",
                "Required shear force in the panel zone.",
                unit="kN",
                symbol="V_r",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_strength", "Available shear strength by the chosen method.", "kN", "V_c"),
            Output("use", "Shear over strength.", "1", "U"),
            Output("needed_thickness", "Total web thickness that is needed.", "mm", "t_req"),
            Output("doubler_thickness", "Thickness of doubler plates that is needed.", "mm", "t_d"),
            Output("nominal_strength", "Nominal shear strength.", "kN", "R_n"),
            Output("axial_ratio", "Axial force over yield force.", "1", "u_a", intermediate=True),
            Output("axial_factor", "Factor for the axial force.", "1", "k_a", intermediate=True),
            Output(
                "flange_part", "Part of the nominal strength from the column flanges.", "kN", "R_f", intermediate=True
            ),
        ),
        formulas=(
            "u_a = α·P_r/(F_y·A_g), α = 1.0 (LRFD), 1.6 (ASD)",
            "R_n = 0.60·F_y·(d_c·t_w + x)·k_a",
            "not in analysis: x = 0, k_a = 1 (u_a ≤ 0.4), 1.4 − u_a (above)",
            "in analysis: x = 3·b_cf·t_cf²/d_b, k_a = 1 (u_a ≤ 0.75), 1.9 − 1.2·u_a (above)",
            "V_c = 0.90·R_n (LRFD), R_n/1.67 (ASD)",
            "t_req = (V_r·R_n/(V_c·0.60·F_y·k_a) − x)/d_c",
            "t_d = t_req − t_w ≥ 0",
        ),
        assumptions=(
            "The doubler plates have the yield stress of the web and carry shear over the full column depth.",
        ),
        limitations=(
            "Seismic frames need more. AISC 341 does not cover stainless steel frames.",
            "The doubler plate and its welds need their own design.",
            "Flange bending and web crippling at the beam flanges are in mechanical/G-7743.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-25, Specification for Structural Stainless Steel Buildings, December 8, 2025",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section J11.6, equations J11-9 to J11-12",
                note="Panel zone shear. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Needed thickness from the same equations.",
            ),
        ),
        related=(
            "mechanical/G-7743",
            "mechanical/G-7737",
            "mechanical/G-7724",
        ),
        formula=_formula,
    )
)
