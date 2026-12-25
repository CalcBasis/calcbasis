"""mechanical/G-7723 — column-beam moment ratio of a special moment frame, AISC 341-22 section E3.4a."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7723"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    fy, fyc = v["yield_strength"], v["column_yield_strength"]
    level = 1.5 if v["design_method"] == "ASD" else 1.0
    peak = v["peak_factor"] or min((fy + v["tensile_strength"]) / (2.0 * fy), 1.2)
    lever = v["hinge_distance"] + v["column_depth"] / 2.0
    columns, highest = 0.0, 0.0
    second = (v["plastic_modulus_2"], v["column_area_2"])
    if (second[0] is None) != (second[1] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the second column needs its plastic modulus and its area. No result is returned.",
            hint="Enter plastic_modulus_2 and column_area_2, or leave out both.",
        )
    if second[0] is None and v["axial_force_2"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: there is an axial force but no second column. No result is returned.",
            hint="Enter plastic_modulus_2 and column_area_2 for the column above the joint.",
        )
    for modulus, area, axial in (
        (v["plastic_modulus_1"], v["column_area_1"], v["axial_force_1"]),
        (*second, v["axial_force_2"] or 0.0),
    ):
        if modulus is None:
            continue
        stress = level * axial * 1e3 / (area * 1e2)
        if stress >= fyc:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the axial force alone yields a column. No result is returned.",
                hint="Check the axial force and the area, or use a heavier column.",
            )
        columns += modulus * (fyc - stress) / 1e3
        highest = max(highest, stress / fyc)
    beams, hinge, shear = 0.0, 0.0, 0.0
    rows = [(v["beam_plastic_modulus"], v["hinge_spacing"], v["gravity_shear"])]
    if v["beam_sides"] == "two":
        rows.append(
            tuple(
                v[name + "_2"] if v[name + "_2"] is not None else v[name]
                for name in ("beam_plastic_modulus", "hinge_spacing", "gravity_shear")
            )
        )
    for modulus, spacing, gravity in rows:
        moment = peak * v["ry"] * fy * modulus / 1e3
        force = 2.0 * moment / spacing + level * gravity
        hinge, shear = max(hinge, moment), max(shear, force)
        beams += moment + force * lever / 1e3
    ratio = columns / beams
    if ratio <= 1.0:
        ctx.warn(
            "weak_column",
            "The ratio is not above 1.0. Use a heavier column, or check whether an exception of the standard applies.",
        )
        if highest < 0.3:
            ctx.warn(
                "exception_possible",
                "The axial stress is below 0.3 F_yc. The standard then exempts one-storey buildings, top storeys and a small share of the columns of a storey.",
            )
    return {
        "moment_ratio": ratio,
        "column_moment": columns,
        "beam_moment": beams,
        "axial_ratio": highest,
        "ratio_for_bracing": ratio / 2.0,
        "hinge_moment": hinge,
        "hinge_shear": shear,
        "peak_factor_used": peak,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Strong column, weak beam: moment ratio of a special moment frame joint (AISC 341-22)",
        version="1.0.0",
        summary="Sum of the column strengths over the sum of the expected beam moments at a joint of a special moment frame, with the axial force of the columns and the plastic hinge away from the column face.",
        keywords=(
            "strong column weak beam AISC",
            "column-beam moment ratio",
            "SCWB ratio",
            "special moment frame joint",
            "AISC 341 E3.4a",
            "Mpc over Mbe",
            "capacity design column",
            "强柱弱梁 美标",
            "AISC 341 强柱弱梁",
            "特殊抗弯框架 柱梁弯矩比",
        ),
        inputs=(
            Param(
                "plastic_modulus_1",
                "Plastic modulus of the column below the joint, in the plane of the frame.",
                unit="cm^3",
                symbol="Z_c1",
                **_POS,
            ),
            Param("column_area_1", "Gross area of this column.", unit="cm^2", symbol="A_g1", **_POS),
            Param(
                "axial_force_1",
                "Required compression of this column, with the overstrength seismic load.",
                unit="kN",
                symbol="P_r1",
                hard_min=0.0,
            ),
            Param(
                "plastic_modulus_2",
                "Plastic modulus of the column above the joint. Leave out at the top of a column.",
                unit="cm^3",
                symbol="Z_c2",
                required=False,
                **_POS,
            ),
            Param(
                "column_area_2", "Gross area of the column above.", unit="cm^2", symbol="A_g2", required=False, **_POS
            ),
            Param(
                "axial_force_2",
                "Required compression of the column above.",
                unit="kN",
                symbol="P_r2",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "column_yield_strength",
                "Specified minimum yield stress of the columns.",
                unit="MPa",
                symbol="F_yc",
                **_POS,
            ),
            Param("column_depth", "Depth of the column.", unit="mm", symbol="d_c", **_POS),
            Param(
                "beam_sides",
                "one or two beams with moment joints at the column, in the plane of the frame.",
                kind="choice",
                choices=("one", "two"),
            ),
            Param(
                "beam_plastic_modulus",
                "Plastic modulus of the beam at the plastic hinge. For a reduced beam section the reduced value.",
                unit="cm^3",
                symbol="Z_e",
                **_POS,
            ),
            Param("hinge_spacing", "Distance between the plastic hinges of the beam.", unit="m", symbol="L_h", **_POS),
            Param(
                "gravity_shear",
                "Shear at the hinge from the gravity load. Positive where it adds to the shear of the hinge moments.",
                unit="kN",
                symbol="V_g",
                default=0.0,
                default_reason="No gravity load.",
            ),
            Param(
                "beam_plastic_modulus_2",
                "The same for the beam on the other side, if it is different.",
                unit="cm^3",
                symbol="Z_e2",
                required=False,
                **_POS,
            ),
            Param(
                "hinge_spacing_2",
                "Distance between the hinges of the other beam, if it is different.",
                unit="m",
                symbol="L_h2",
                required=False,
                **_POS,
            ),
            Param(
                "gravity_shear_2",
                "Gravity shear of the other beam, if it is different. It is often negative.",
                unit="kN",
                symbol="V_g2",
                required=False,
            ),
            Param(
                "hinge_distance",
                "Distance from the column face to the plastic hinge, from AISC 358 for the type of joint.",
                unit="mm",
                symbol="S_h",
                hard_min=0.0,
            ),
            Param("yield_strength", "Specified minimum yield stress of the beam.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "tensile_strength", "Specified minimum tensile strength of the beam.", unit="MPa", symbol="F_u", **_POS
            ),
            Param(
                "ry",
                "Expected over specified minimum yield stress of the beam, from table A3.2 of AISC 341.",
                unit="1",
                symbol="R_y",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "peak_factor",
                "Factor for the peak strength of the joint. Leave out for the general rule of AISC 358; 1.4 for WUF-W joints.",
                unit="1",
                symbol="C_pr",
                required=False,
                hard_min=1.0,
                hard_max=1.6,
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
            Output("moment_ratio", "Column strength over beam moment. It must be above 1.", "1", "R"),
            Output("column_moment", "Sum of the column strengths at the beam centre line.", "kN*m", "ΣM_pc"),
            Output("beam_moment", "Sum of the expected beam moments at the column centre line.", "kN*m", "ΣM_be"),
            Output("axial_ratio", "Largest axial stress of a column over its yield stress.", "1", "η"),
            Output(
                "ratio_for_bracing",
                "Moment ratio over 2. Above 1 the column stays elastic, and braces at the top flange level are enough.",
                "1",
                "R/2",
            ),
            Output("hinge_moment", "Largest probable moment at a plastic hinge.", "kN*m", "M_pr", intermediate=True),
            Output("hinge_shear", "Largest shear at a plastic hinge.", "kN", "V_h", intermediate=True),
            Output("peak_factor_used", "Factor for the peak strength.", "1", "C_pr", intermediate=True),
        ),
        formulas=(
            "C_pr = (F_y + F_u)/(2·F_y) ≤ 1.2",
            "M_pr = C_pr·R_y·F_y·Z_e",
            "V_h = 2·M_pr/L_h + α_s·V_g",
            "ΣM_be = Σ(M_pr + V_h·(S_h + d_c/2))",
            "ΣM_pc = Σ Z_c·(F_yc − α_s·P_r/A_g)",
            "R = ΣM_pc/ΣM_be > 1.0",
            "η = max(α_s·P_r/(A_g·F_yc))",
        ),
        assumptions=(
            "The column strength is taken at the beam centre line without the increase for the beam depth, as the standard permits.",
            "Both columns have the same yield stress, and both beams the same steel, hinge distance and peak factor.",
        ),
        limitations=(
            "The exceptions of the standard need the shear strength of all columns of the storey. They are only pointed out.",
            "A ratio above 1 does not prove that no column yields.",
            "Columns bent about both axes need the check in each direction.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section E3.4a, equations E3-1 to E3-3; section E3.4c",
                note="Moment ratio, permitted sums and the limit of 2.0 for the bracing of columns. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="ANSI/AISC 358-22, Prequalified Connections for Special and Intermediate Steel Moment Frames for Seismic Applications, August 18, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections 2.4.3 and 2.4.4, equations 2.4-1 to 2.4-3",
                note="Probable moment and shear at the plastic hinge. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-8502",
            "mechanical/G-7729",
            "mechanical/G-7725",
            "mechanical/G-7724",
        ),
        formula=_formula,
    )
)
