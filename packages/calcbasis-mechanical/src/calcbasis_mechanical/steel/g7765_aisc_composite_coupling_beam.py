"""mechanical/G-7765 — filled composite coupling beam, AISC 341-22 section H8."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7765"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _strength(v, steel, concrete):
    """Moment in N*mm, shear in N and depth of the web in compression in mm."""
    tf, tw = v["flange_thickness"], v["web_thickness"]
    inner, clear = v["depth"] - 2.0 * tf, v["width"] - 2.0 * tw
    stress = 0.85 * concrete
    depth = 2.0 * tw * steel * inner / (4.0 * tw * steel + stress * clear)
    moment = steel * v["width"] * tf * (v["depth"] - tf) + (2.0 * tw * steel + stress * clear / 2.0) * depth * (
        inner - depth
    )
    shear = 0.6 * 2.0 * tw * inner * steel + 0.06 * sqrt(6.894757 * concrete) * inner * clear
    return moment, shear, depth


def _formula(v, ctx):
    tf, tw, span = v["flange_thickness"], v["web_thickness"], v["clear_span"] * 1e3
    inner, clear = v["depth"] - 2.0 * tf, v["width"] - 2.0 * tw
    if min(inner, clear) <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the plates fill the whole section. No result is returned.",
            hint="Check depth, width and thicknesses in mm.",
        )
    fy, ry = v["yield_strength"], v["ry"]
    nominal, shear, depth = _strength(v, fy, v["concrete_strength"])
    expected, able, _ = _strength(v, ry * fy, 1.3 * v["concrete_strength"])
    root = sqrt(2e5 / (ry * fy))
    demand = 2.4 * expected / span
    steel = 2.0 * (v["width"] * tf + inner * tw)
    out = {
        "design_moment": 0.9 * nominal / 1e6,
        "design_shear": 0.9 * shear / 1e3,
        "expected_moment": expected / 1e6,
        "expected_shear": able / 1e3,
        "connection_moment": 1.2 * expected / 1e6,
        "connection_shear": demand / 1e3,
        "shear_ratio": demand / able,
        "flange_use": clear / tf / (2.37 * root),
        "web_use": inner / tw / (2.66 * root),
        "span_ratio": span / v["depth"],
        "steel_ratio": steel / (steel + inner * clear),
        "compression_depth": depth,
    }
    if v["required_moment"] is not None:
        out["moment_use"] = v["required_moment"] / out["design_moment"]
    if v["required_shear"] is not None:
        out["shear_use"] = v["required_shear"] / out["design_shear"]
    if max(out.get("moment_use", 0.0), out.get("shear_use", 0.0)) > 1.0 + 1e-9:
        ctx.warn("strength_exceeded", "A required strength is above the design strength.")
    if out["shear_ratio"] > 1.0 + 1e-9:
        ctx.warn(
            "not_flexure_critical",
            "The beam would fail in shear before it forms plastic hinges. Use thicker webs or a longer beam.",
        )
    if max(out["flange_use"], out["web_use"]) > 1.0 + 1e-9:
        ctx.warn("plate_too_slender", "A flange or web plate is too slender.")
    if not 3.0 <= out["span_ratio"] <= 5.0:
        ctx.warn("span_ratio", "At 90 % of the storeys the clear span must be 3 to 5 times the depth.")
    if out["steel_ratio"] < 0.01:
        ctx.warn("steel_ratio", "The steel must be at least 1 % of the section.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Composite coupling beam between shear walls: strength and joint forces (AISC 341-22)",
        version="1.0.0",
        summary="Bending and shear strength of a steel box filled with concrete that couples two composite walls, the check that it bends before it shears, and the moment and shear for its joints.",
        keywords=(
            "AISC 341",
            "seismic provisions",
            "抗震 美标 AISC 341",
            "composite coupling beam",
            "filled composite coupling beam",
            "CC-PSW/CF coupling beam",
            "flexure critical coupling beam",
            "2.4Mp,exp/L",
            "coupling beam to wall connection",
            "SpeedCore coupling beam",
            "组合连梁",
            "钢管混凝土 连梁 抗震",
            "联肢 组合墙 连梁 美标",
            "AISC 341 H8.5",
        ),
        inputs=(
            Param("depth", "Overall depth of the beam.", unit="mm", symbol="d", **_POS),
            Param(
                "width", "Overall width of the beam. The flange plates have this width.", unit="mm", symbol="b", **_POS
            ),
            Param("flange_thickness", "Thickness of the flange plates.", unit="mm", symbol="t_f", **_POS),
            Param("web_thickness", "Thickness of the web plates.", unit="mm", symbol="t_w", **_POS),
            Param("clear_span", "Clear span between the walls.", unit="m", symbol="L_cb", **_POS),
            Param("yield_strength", "Specified minimum yield stress of the plates.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "ry",
                "Expected over specified minimum yield stress, from Table A3.2 of AISC 341.",
                unit="1",
                symbol="R_y",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "concrete_strength",
                "Specified compressive strength of the concrete.",
                unit="MPa",
                symbol="f'_c",
                **_POS,
            ),
            Param(
                "required_moment",
                "Required moment from the frame analysis.",
                unit="kN*m",
                symbol="M_u",
                required=False,
                **_POS,
            ),
            Param(
                "required_shear",
                "Required shear from the frame analysis.",
                unit="kN",
                symbol="V_u",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("design_moment", "Design moment strength.", "kN*m", "φ·M_n"),
            Output("moment_use", "Required moment over the design strength.", "1", "U_m"),
            Output("design_shear", "Design shear strength.", "kN", "φ·V_n"),
            Output("shear_use", "Required shear over the design strength.", "1", "U_v"),
            Output(
                "shear_ratio",
                "Shear of the plastic hinges over the expected shear strength. It must not be above 1.",
                "1",
                "R_v",
            ),
            Output("connection_moment", "Moment for the joint of the beam to the wall.", "kN*m", "M_j"),
            Output("connection_shear", "Shear for the same joint.", "kN", "V_j"),
            Output("expected_moment", "Expected moment strength. Use it in mechanical/G-7766.", "kN*m", "M_pe"),
            Output("flange_use", "Slenderness of the flange plate over its limit.", "1", "U_f"),
            Output("web_use", "Slenderness of the web plate over its limit.", "1", "U_w"),
            Output("span_ratio", "Clear span over depth.", "1", "L_cb/d"),
            Output("expected_shear", "Expected shear strength.", "kN", "V_ne", intermediate=True),
            Output("steel_ratio", "Steel area over the area of the section.", "1", "ρ", intermediate=True),
            Output("compression_depth", "Depth of the web plates in compression.", "mm", "C", intermediate=True),
        ),
        formulas=(
            "h_c = d − 2·t_f, b_c = b − 2·t_w, f_d = 0.85·f'_c",
            "C = 2·t_w·F_y·h_c/(4·t_w·F_y + f_d·b_c)",
            "M_n = F_y·b·t_f·(d − t_f) + (2·t_w·F_y + f_d·b_c/2)·C·(h_c − C)",
            "V_n = 0.6·F_y·2·t_w·h_c + 0.1575·h_c·b_c·√f'_c (MPa), φ = 0.90",
            "M_pe, V_ne: F_y → R_y·F_y, f'_c → 1.3·f'_c",
            "M_j = 1.2·M_pe, V_j = 2.4·M_pe/L_cb, R_v = V_j/V_ne ≤ 1",
            "U_f = (b_c/t_f)/(2.37·√(E/(R_y·F_y))), U_w = (h_c/t_w)/(2.66·√(E/(R_y·F_y)))",
        ),
        assumptions=(
            "All steel yields and the concrete in compression has 0.85 of its strength.",
            "The web plates sit between the flange plates, and only their clear depth counts for shear.",
            "The concrete part of the shear strength has its lowest factor, 1. The coefficient 0.1575 is 0.06 of the standard changed from ksi to MPa.",
        ),
        limitations=(
            "The joint to the wall must turn by 0.030 rad. That needs a proven detail or tests.",
            "The beam must be at least as wide as the wall at the joint.",
            "Welds between the beam and the wall need their own design.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections H8.1, H8.5, H8.7 and H8.8, equations H8-4 to H8-7; section A3.2",
                note="Slenderness, flexure-critical check, joint forces and expected strengths. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="ANSI/AISC 360-22, Specification for Structural Steel Buildings (August 1, 2022, as revised in January 2025)",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections I1.2a and I4.2, equation I4-1",
                note="Plastic stress distribution and shear strength of filled members. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Force balance and moment of the plastic stress blocks of the box.",
            ),
        ),
        related=(
            "mechanical/G-7766",
            "mechanical/G-7763",
            "mechanical/G-7601",
        ),
        formula=_formula,
    )
)
