"""mechanical/G-7763 — bending strength of concrete-filled composite plate shear walls, AISC 341-22 sections H7 and H8."""

from __future__ import annotations

from math import asin, pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

RC = 1.3


def _strength(v, steel, ends, concrete):
    """Neutral axis depth in the web plates and moment about mid-length, in mm and N*mm."""
    t, b = v["plate_thickness"], v["web_length"]
    core = v["wall_thickness"] - 2.0 * t
    area, out_s, fill, out_c, lost, in_l = _end(v, core)
    stress = 0.85 * concrete
    depth = (v["axial_force"] * 1e3 + 2.0 * t * steel * b - stress * (fill - lost)) / (4.0 * t * steel + stress * core)
    moment = 2.0 * area * ends * (b / 2.0 + out_s) + 2.0 * t * steel * depth * (b - depth)
    moment += stress * (fill * (b / 2.0 + out_c) + core * depth * (b - depth) / 2.0 - lost * (b / 2.0 - in_l))
    return depth, moment


def _end(v, core):
    """Steel area and centroid of one wall end, its concrete, and the concrete that a round tube takes from the web part."""
    if v["ends"] == "flange_plates":
        plate = v["end_thickness"]
        return v["wall_thickness"] * plate, plate / 2.0, 0.0, 0.0, 0.0, 0.0
    big = v["end_diameter"]
    small = big - 2.0 * v["end_thickness"]
    if v["ends"] == "half_round":
        area = pi / 8.0 * (big**2 - small**2)
        return area, (big**3 - small**3) / 12.0 / area, pi * small**2 / 8.0, 2.0 * small / (3.0 * pi), 0.0, 0.0
    away, half = sqrt(big**2 - core**2) / 2.0, big / 2.0
    lost = half**2 * asin(core / big) - away * core / 2.0
    return pi / 4.0 * (big**2 - small**2), away, pi * small**2 / 4.0, away, lost, core**3 / (12.0 * lost) - away


CALC_ID = "mechanical/G-7763"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    t, b, wall = v["plate_thickness"], v["web_length"], v["wall_thickness"]
    if wall <= 2.0 * t:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall is not thicker than its two plates. No result is returned.",
            hint="Check the thicknesses in mm.",
        )
    if v["ends"] == "flange_plates":
        if v["end_diameter"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: flange plates have no diameter. No result is returned.",
                hint="Leave out end_diameter, or choose round ends.",
            )
    elif v["end_diameter"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: round ends need their outside diameter. No result is returned.",
            hint="Enter end_diameter.",
        )
    elif v["end_diameter"] < wall or v["end_diameter"] <= 2.0 * v["end_thickness"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the round end does not fit the wall. No result is returned.",
            hint="Its diameter must be at least the wall thickness, and more than twice its own thickness.",
        )
    core = wall - 2.0 * t
    area, _, fill, _, lost, _ = _end(v, core)
    steel = 2.0 * area + 2.0 * t * b
    gross = steel + core * b + 2.0 * (fill - lost)
    fy, fye, ry = v["yield_strength"], v["end_yield_strength"] or v["yield_strength"], v["ry"]
    depth, nominal = _strength(v, fy, fye, v["concrete_strength"])
    far, expected = _strength(v, ry * fy, ry * fye, RC * v["concrete_strength"])
    cover = 0.0 if v["ends"] != "full_round" else (v["end_diameter"] - sqrt(v["end_diameter"] ** 2 - core**2)) / 2.0
    if not (cover <= depth <= b and cover <= far <= b):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the neutral axis is not in the web plates. No result is returned.",
            hint="The axial force is too large for this page, or the ends are very heavy.",
        )
    factor = 1.2 if v["system"] == "coupled" else 1.1
    out = {
        "design_moment": 0.9 * nominal / 1e6,
        "nominal_moment": nominal / 1e6,
        "expected_moment": expected / 1e6,
        "foundation_moment": factor * expected / 1e6,
        "compression_depth": depth,
        "steel_ratio": steel / gross,
    }
    if v["required_moment"] is not None:
        out["moment_use"] = v["required_moment"] * 1e6 / (0.9 * nominal)
        if out["moment_use"] > 1.0 + 1e-9:
            ctx.warn("strength_exceeded", "The required moment is above the design strength.")
    if not 0.01 <= steel / gross <= 0.10:
        ctx.warn("steel_ratio", "The steel must be 1 % to 10 % of the wall area.")
    if not 21.0 <= v["concrete_strength"] <= 69.0:
        ctx.warn("concrete_strength", "AISC 360 covers normal weight concrete from 21 to 69 MPa.")
    if v["wall_height"] is not None:
        length = b + (
            2.0 * v["end_thickness"]
            if v["ends"] == "flange_plates"
            else v["end_diameter"]
            if v["ends"] == "half_round"
            else v["end_diameter"] + sqrt(v["end_diameter"] ** 2 - core**2)
        )
        out["height_ratio"] = v["wall_height"] * 1e3 / length
        if out["height_ratio"] < (4.0 if v["system"] == "coupled" else 3.0):
            ctx.warn("wall_too_squat", "Height over length must be at least 3, or 4 for coupled walls.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Composite plate shear wall filled with concrete: bending strength with axial force (AISC 341-22)",
        version="1.0.0",
        summary="Plastic moment of a steel plate wall filled with concrete, with flange plates or round ends and an axial force: design strength, expected strength and the moment for the foundation joint.",
        keywords=(
            "AISC 341",
            "seismic provisions",
            "抗震 美标 AISC 341",
            "composite plate shear wall flexural strength",
            "C-PSW/CF plastic moment",
            "SpeedCore flexural strength",
            "plastic stress distribution wall",
            "expected flexural capacity wall",
            "wall to foundation connection moment",
            "双钢板混凝土剪力墙 受弯",
            "组合剪力墙 抗弯承载力 美标",
            "钢板组合墙 压弯",
            "AISC 341 H7.6",
        ),
        inputs=(
            Param(
                "system",
                "single: wall alone, section H7. coupled: walls joined by coupling beams, section H8.",
                kind="choice",
                choices=("single", "coupled"),
            ),
            Param(
                "ends",
                "flange_plates: flat plates across the wall thickness. half_round: half tubes. full_round: whole tubes, filled.",
                kind="choice",
                choices=("flange_plates", "half_round", "full_round"),
            ),
            Param("web_length", "Length of the two web plates, between the end pieces.", unit="mm", symbol="b", **_POS),
            Param("plate_thickness", "Thickness of one web plate.", unit="mm", symbol="t", **_POS),
            Param("wall_thickness", "Total thickness of the wall.", unit="mm", symbol="t_sc", **_POS),
            Param("end_thickness", "Thickness of the flange plate or of the tube.", unit="mm", symbol="t_e", **_POS),
            Param(
                "end_diameter",
                "Outside diameter of the round end. Leave out for flange plates.",
                unit="mm",
                symbol="D",
                required=False,
                **_POS,
            ),
            Param(
                "yield_strength", "Specified minimum yield stress of the web plates.", unit="MPa", symbol="F_y", **_POS
            ),
            Param(
                "end_yield_strength",
                "Yield stress of the end pieces, if it is different.",
                unit="MPa",
                symbol="F_ye",
                required=False,
                **_POS,
            ),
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
                "axial_force",
                "Axial force of the wall. Compression is positive, tension negative.",
                unit="kN",
                symbol="N",
                default=0.0,
                default_reason="No axial force.",
            ),
            Param("required_moment", "Required moment of the wall.", unit="kN*m", symbol="M_u", required=False, **_POS),
            Param(
                "wall_height", "Height of the wall, to check its shape.", unit="m", symbol="h_w", required=False, **_POS
            ),
        ),
        outputs=(
            Output("design_moment", "Design moment strength with the axial force.", "kN*m", "φ·M_n"),
            Output("moment_use", "Required moment over the design strength.", "1", "U_m"),
            Output(
                "expected_moment",
                "Expected moment strength, with expected steel and concrete strengths.",
                "kN*m",
                "M_pe",
            ),
            Output("foundation_moment", "Moment for the joint to the foundation.", "kN*m", "M_f"),
            Output("steel_ratio", "Steel area over the area of the wall.", "1", "ρ"),
            Output("height_ratio", "Height of the wall over its length.", "1", "h_w/L_w"),
            Output("nominal_moment", "Nominal moment strength.", "kN*m", "M_n", intermediate=True),
            Output("compression_depth", "Depth of the web plates in compression.", "mm", "C", intermediate=True),
        ),
        formulas=(
            "f_d = 0.85·f'_c, t_c = t_sc − 2·t",
            "C = (N + 2·t·F_y·b − f_d·(A_ce − A_x))/(4·t·F_y + f_d·t_c)",
            "M_n = 2·A_e·F_ye·(b/2 + x_s) + 2·t·F_y·C·(b − C) + M_c",
            "M_c = f_d·(A_ce·(b/2 + x_c) + t_c·C·(b − C)/2 − A_x·(b/2 − x_x))",
            "flange plates: A_e = t_sc·t_e, x_s = t_e/2, A_ce = A_x = 0",
            "half round: A_e = π·(D² − d_i²)/8, x_s = (D³ − d_i³)/(12·A_e), d_i = D − 2·t_e",
            "half round: A_ce = π·d_i²/8, x_c = 2·d_i/(3·π), A_x = 0",
            "full round: A_e = π·(D² − d_i²)/4, A_ce = π·d_i²/4, x_s = x_c = √(D² − t_c²)/2",
            "full round: A_x = D²/4·asin(t_c/D) − x_s·t_c/2, x_x = t_c³/(12·A_x) − x_s",
            "φ = 0.90; M_pe: F_y → R_y·F_y, f'_c → 1.3·f'_c",
            "M_f = 1.1·M_pe, coupled walls 1.2·M_pe",
        ),
        assumptions=(
            "All steel yields and the concrete in compression has 0.85 of its strength. Concrete in tension is left out.",
            "The section is symmetric, and the moment is about its middle.",
            "Ends of whole tubes: the web plates start where their inner faces meet the outside of the tube.",
        ),
        limitations=(
            "The plates must meet the slenderness limits of mechanical/G-7762.",
            "Walls with C, I or L shape are not covered.",
            "Buckling of the wall out of its plane is not checked here, see mechanical/G-7764.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections H7.1, H7.6a, H7.7c, H8.1, H8.4a, H8.6c, H8.6d and H8.9a; section A3.2; commentary H7.6a",
                note="Strength method, expected strengths, moment at the foundation and shape limits. The commentary equations were used as a cross-check. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="ANSI/AISC 360-22, Specification for Structural Steel Buildings (August 1, 2022, as revised in January 2025)",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections I1.2a, I1.3, I3.5 and I5",
                note="Plastic stress distribution and resistance factor. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Force balance and moment of the plastic stress blocks for the three kinds of wall ends.",
            ),
        ),
        related=(
            "mechanical/G-7762",
            "mechanical/G-7764",
            "mechanical/G-7766",
        ),
        formula=_formula,
    )
)
