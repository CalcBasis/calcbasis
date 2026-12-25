"""mechanical/G-7760 — bracing and members of a special truss moment frame, AISC 341-22 sections E4.4 to E4.6."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7760"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    level = 1.5 if v["design_method"] == "ASD" else 1.0
    fy, ry, squash = v["chord_yield_strength"], v["chord_ry"], v["chord_compression_strength"]
    axial = ry * squash / level
    out = {
        "flange_brace_force": 0.06 * ry * fy * v["flange_area"] / 10.0 / level,
        "column_brace_force": 0.02 * axial,
        "brace_stiffness": (2.0 if level > 1.0 else 1.0 / 0.75) * 8.0 * axial / v["unbraced_length"] / 1e3,
    }
    if v["chord_axial"] is not None:
        strength = fy * v["chord_area"] / 10.0
        strength = strength / 1.67 if level > 1.0 else 0.9 * strength
        out["chord_axial_use"] = 2.2 * v["chord_axial"] / strength
        if out["chord_axial_use"] > 1.0 + 1e-9:
            ctx.warn(
                "chord_axial_high", "The tensile strength of the chord must be at least 2.2 times its axial force."
            )
    if v["component_radius"] is not None:
        out["stitch_spacing"] = 0.04 * 2e5 * v["component_radius"] / fy
    bar = (v["bar_width"], v["bar_thickness"], v["bar_yield_strength"], v["bar_ry"])
    if any(x is not None for x in bar):
        if None in bar:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the diagonals need width, thickness, yield stress and R_y. No result is returned.",
                hint="Enter all four, or none for open panels.",
            )
        wide, thick = max(bar[0], bar[1]), min(bar[0], bar[1])
        force = wide * thick * bar[2] / 1e3
        out |= {
            "bar_ratio": wide / thick,
            "end_connection_force": bar[3] * force / level,
            "crossing_force": 0.25 * force,
            "gravity_limit": 0.03 * force / level,
        }
        if wide / thick > 2.5 + 1e-9:
            ctx.warn("bar_too_slender", "Width over thickness of the flat bar must not be above 2.5.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Special truss moment frame: braces, chords and flat bar diagonals (AISC 341-22)",
        version="1.0.0",
        summary="Lateral brace forces and stiffness at the special segment and at the columns, axial limit and stitch spacing of the chords, and joint forces of the flat bar diagonals.",
        keywords=(
            "AISC 341",
            "seismic provisions",
            "抗震 美标 AISC 341",
            "special truss moment frame bracing",
            "STMF lateral brace force",
            "stitch spacing built-up chord",
            "flat bar X diagonal",
            "truss to column lateral brace",
            "桁架框架 侧向支撑",
            "特殊桁架 弦杆 支撑力",
            "缀板间距 弦杆 抗震",
            "AISC 341 E4.4",
        ),
        inputs=(
            Param(
                "chord_yield_strength", "Specified minimum yield stress of the chord.", unit="MPa", symbol="F_y", **_POS
            ),
            Param(
                "chord_ry",
                "R_y of the chord steel, from Table A3.2 of AISC 341.",
                unit="1",
                symbol="R_y",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "flange_area",
                "Area of one flange of the chord in the special segment.",
                unit="cm^2",
                symbol="A_f",
                **_POS,
            ),
            Param("chord_area", "Gross area of the chord.", unit="cm^2", symbol="A_g", **_POS),
            Param(
                "chord_compression_strength",
                "Nominal compressive strength of the chord at the ends of the truss.",
                unit="kN",
                symbol="P_nc",
                **_POS,
            ),
            Param("unbraced_length", "Unbraced length next to the brace.", unit="m", symbol="L_br", **_POS),
            Param(
                "chord_axial",
                "Required axial force of the chord in the special segment.",
                unit="kN",
                symbol="P_u",
                required=False,
                **_POS,
            ),
            Param(
                "component_radius",
                "Radius of gyration of one part of a built-up chord about its weak axis.",
                unit="mm",
                symbol="r_y",
                required=False,
                **_POS,
            ),
            Param(
                "bar_width",
                "Width of the flat bar diagonal. Leave out all four values for open panels.",
                unit="mm",
                symbol="b",
                required=False,
                **_POS,
            ),
            Param("bar_thickness", "Thickness of the flat bar.", unit="mm", symbol="t", required=False, **_POS),
            Param(
                "bar_yield_strength",
                "Specified minimum yield stress of the flat bar.",
                unit="MPa",
                symbol="F_yd",
                required=False,
                **_POS,
            ),
            Param(
                "bar_ry", "R_y of the flat bar.", unit="1", symbol="R_yd", required=False, hard_min=1.0, hard_max=2.0
            ),
            Param(
                "design_method",
                "LRFD or ASD. It sets the force level factor α_s, 1.0 or 1.5.",
                kind="choice",
                choices=("LRFD", "ASD"),
                default="LRFD",
                default_reason="Strength design.",
            ),
        ),
        outputs=(
            Output(
                "flange_brace_force",
                "Required strength of the brace of each chord flange at the ends of the special segment.",
                "kN",
                "P_b1",
            ),
            Output(
                "column_brace_force", "Required strength of the braces at the truss-to-column joints.", "kN", "P_b2"
            ),
            Output("brace_stiffness", "Least stiffness of the braces.", "kN/mm", "β_br"),
            Output("chord_axial_use", "2.2 times the axial force over the tensile strength of the chord.", "1", "U_a"),
            Output("stitch_spacing", "Largest spacing of the stitches of a built-up chord.", "mm", "s_max"),
            Output("bar_ratio", "Width over thickness of the flat bar. The limit is 2.5.", "1", "b/t"),
            Output("end_connection_force", "Required strength of the end joint of a diagonal.", "kN", "P_e"),
            Output("crossing_force", "Required strength of the joint where the diagonals cross.", "kN", "P_x"),
            Output("gravity_limit", "Largest force of a diagonal from dead and live load.", "kN", "P_g"),
        ),
        formulas=(
            "P_b1 = 0.06·R_y·F_y·A_f/α_s",
            "P_b2 = 0.02·R_y·P_nc/α_s",
            "LRFD: β_br = 8·R_y·P_nc/(0.75·L_br); ASD: β_br = 2.00·8·R_y·P_nc/(1.5·L_br)",
            "LRFD: U_a = 2.2·P_u/(0.90·F_y·A_g); ASD: U_a = 2.2·P_u·1.67/(F_y·A_g)",
            "s_max = 0.04·E·r_y/F_y",
            "P_e = R_yd·F_yd·b·t/α_s",
            "P_x = 0.25·F_yd·b·t, P_g = 0.03·F_yd·b·t/α_s, b/t ≤ 2.5",
        ),
        assumptions=(
            "The braces are point braces in the sense of Appendix 6 of AISC 360.",
            "The nominal tensile strength of a flat bar is its yield force.",
        ),
        limitations=(
            "Bolted joints are not allowed for the diagonals of the special segment.",
            "Chords and diagonals must also satisfy the width-to-thickness limits for highly ductile members.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections E4.4a to E4.4d, E4.5b, E4.5d, E4.5e and E4.6b, equations E4-1 to E4-4",
                note="Braces, chord axial limit, stitches and diagonals. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="ANSI/AISC 360-22, Specification for Structural Steel Buildings (August 1, 2022, as revised in January 2025)",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Appendix 6, section 6.2.2, equation A-6-4",
                note="Stiffness of a point brace. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7759",
            "mechanical/G-1407",
            "mechanical/G-8508",
        ),
        formula=_formula,
    )
)
