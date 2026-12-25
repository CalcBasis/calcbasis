"""mechanical/G-7761 — cantilever column systems, AISC 341-22 sections E5 and E6."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7761"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    level = 1.5 if v["design_method"] == "ASD" else 1.0
    fy, height, shape = v["yield_strength"], v["height"], v["section"]
    axial = level * v["axial_force"] / (0.15 * fy * v["area"] / 10.0)
    out = {"axial_use": axial, "axial_limit": 0.15 * fy * v["area"] / 10.0 / level}
    if axial > 1.0 + 1e-9:
        ctx.warn("axial_too_high", "The axial force is above 15 % of the yield load of the column.")
    if v["system"] == "ordinary":
        return out
    if v["column_depth"] is not None:
        out["protected_length"] = 2.0 * v["column_depth"]
    if shape == "square_or_round" or v["bending_axis"] == "minor":
        ctx.warn("no_bracing_needed", "This column needs no bracing against lateral-torsional buckling.")
        return out
    if v["radius_of_gyration_y"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the brace spacing needs the radius of gyration about the weak axis. No result is returned.",
            hint="Enter radius_of_gyration_y.",
        )
    base = v["radius_of_gyration_y"] * 2e5 / (v["ry"] * fy) / 1e3
    spaces, top = int(v["spaces"]), v["top_moment_ratio"]

    def longest(ratio):
        return base * (0.12 - 0.076 * ratio if shape == "i_shape" else max(0.17 - 0.10 * ratio, 0.10))

    step, use, least = height / spaces, 0.0, None
    for i in range(spaces):
        lower, upper = (1.0 - (1.0 - top) * k / spaces for k in (i, i + 1))
        limit = longest(upper / lower)
        least = limit if least is None else min(least, limit)
        use = max(use, step / limit)
    out |= {
        "greatest_spacing": least,
        "spacing": step,
        "spacing_use": use,
        "height_without_bracing": 0.5 * longest(top),
    }
    if height <= out["height_without_bracing"]:
        ctx.warn("no_bracing_needed", "The column is short enough to need no bracing.")
    elif use > 1.0 + 1e-9:
        ctx.warn("braces_too_far_apart", "The braces are too far apart. Add bracing levels.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cantilever columns in earthquakes: axial limit and brace spacing (AISC 341-22)",
        version="1.0.0",
        summary="Checks a cantilever column that resists earthquakes: the axial force limit of 15 % of the yield load for ordinary and special systems, and the brace spacing for special systems.",
        keywords=(
            "AISC 341",
            "seismic provisions",
            "抗震 美标 AISC 341",
            "cantilever column system",
            "ordinary cantilever column OCCS",
            "special cantilever column SCCS",
            "inverted pendulum column",
            "canopy column seismic",
            "brace spacing cantilever column",
            "悬臂柱 抗震",
            "倒摆 结构 柱",
            "悬臂柱 支撑间距 美标",
            "AISC 341 E5 E6",
        ),
        inputs=(
            Param(
                "system",
                "ordinary or special cantilever column system.",
                kind="choice",
                choices=("ordinary", "special"),
            ),
            Param(
                "section",
                "i_shape: doubly symmetric I-section. box: rectangular tube or box. square_or_round: square tube, square box or round tube.",
                kind="choice",
                choices=("i_shape", "box", "square_or_round"),
            ),
            Param(
                "bending_axis",
                "major or minor axis of the section.",
                kind="choice",
                choices=("major", "minor"),
                default="major",
                default_reason="Usual case.",
            ),
            Param("area", "Gross area of the column.", unit="cm^2", symbol="A_g", **_POS),
            Param("yield_strength", "Specified minimum yield stress of the column.", unit="MPa", symbol="F_yc", **_POS),
            Param(
                "ry",
                "R_y of the column steel, from Table A3.2 of AISC 341.",
                unit="1",
                symbol="R_y",
                default=1.1,
                default_reason="Common value for ASTM A992 and A572 Grade 50 steel.",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "radius_of_gyration_y",
                "Radius of gyration about the weak axis.",
                unit="mm",
                symbol="r_y",
                required=False,
                **_POS,
            ),
            Param(
                "axial_force",
                "Required compression with the overstrength seismic load.",
                unit="kN",
                symbol="P_rc",
                hard_min=0.0,
            ),
            Param("height", "Height of the column from the base to the top brace.", unit="m", symbol="H", **_POS),
            Param(
                "spaces",
                "Number of equal spaces between braces, from the base to the top.",
                unit="1",
                symbol="n",
                whole=True,
                default=1.0,
                default_reason="A brace at the top only.",
                hard_min=1.0,
                hard_max=20.0,
            ),
            Param(
                "top_moment_ratio",
                "Moment at the top over the moment at the base. Use at least 0.5 for inverted pendulums.",
                unit="1",
                symbol="m",
                default=0.0,
                default_reason="No moment at the top.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "column_depth",
                "Depth of the column, for the protected zone.",
                unit="mm",
                symbol="d",
                required=False,
                **_POS,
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
            Output("axial_use", "Axial force over its limit.", "1", "U_a"),
            Output("axial_limit", "Largest axial force.", "kN", "P_max"),
            Output("spacing_use", "Largest ratio of brace spacing to its limit.", "1", "U_b"),
            Output("greatest_spacing", "Smallest limit of the brace spacing of all spaces.", "m", "L_bc"),
            Output("spacing", "Spacing of the braces.", "m", "s"),
            Output("height_without_bracing", "Height up to which no brace is needed.", "m", "H_0"),
            Output("protected_length", "Length of the protected zone at the base.", "mm", "L_p"),
        ),
        formulas=(
            "P_max = 0.15·F_yc·A_g/α_s, U_a = P_rc/P_max",
            "M(z)/M_base = 1 − (1 − m)·z/H, s = H/n, μ = M_upper/M_lower of a space",
            "I-section: L_bc = (0.12 − 0.076·μ)·r_y·E/(R_y·F_yc)",
            "box: L_bc = (0.17 − 0.10·μ)·r_y·E/(R_y·F_yc) ≥ 0.10·r_y·E/(R_y·F_yc)",
            "U_b = max(s/L_bc)",
            "H_0 = L_bc(μ = m)/2, L_p = 2·d",
        ),
        assumptions=(
            "The moment changes in a straight line over the height.",
            "The braces stop both flanges from moving sideways, or stop the section from twisting.",
        ),
        limitations=(
            "Special systems need highly ductile sections. See mechanical/G-1407.",
            "The strength and stiffness of the braces need their own check.",
            "The stability of the column under its load and the sway limit need their own checks.",
            "The base must carry the expected moment of the column. See mechanical/G-7756.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections E5.4a, E6.4a, E6.4b and E6.5c, equations E6-1 and E6-2; section E3.4a, equation E3-4",
                note="Axial limit, brace spacing and its exceptions, protected zone and yield load. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="ANSI/AISC 360-22, Specification for Structural Steel Buildings (August 1, 2022, as revised in January 2025)",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Appendix 1, section 1.3.2c, equation A-1-6",
                note="Effective moment at the end of an unbraced length. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7756",
            "mechanical/G-1407",
            "mechanical/G-8508",
        ),
        formula=_formula,
    )
)
