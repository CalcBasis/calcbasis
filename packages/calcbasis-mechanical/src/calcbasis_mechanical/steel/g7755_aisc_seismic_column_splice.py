"""mechanical/G-7755 — column splice in a seismic frame, AISC 341-22 sections D2.5 and E3.6g."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7755"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    level = 1.5 if v["design_method"] == "ASD" else 1.0
    fy, ry, joint = v["yield_strength"], v["ry"], v["splice"]
    modulus, upper = v["plastic_modulus"], v["plastic_modulus_2"] or v["plastic_modulus"]
    height, clear = v["story_height"], v["clear_height"]
    if clear > height:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the clear height is larger than the storey height. No result is returned.",
            hint="The clear height is between the beam flanges, the storey height between the floors.",
        )
    frame = v["frame"] == "moment_frame"
    out = {
        "shear_major": fy * min(modulus, upper) / 1e3 / (level * height),
        "shear_minor": fy * v["plastic_modulus_minor"] / 1e3 / (level * height),
    }
    if v["overstrength_shear"] is not None:
        out["shear_major"] = max(out["shear_major"], v["overstrength_shear"])
    if frame and joint == "bolted":
        out["splice_moment"] = ry * fy * min(modulus, upper) / 1e3 / level
        out["web_shear"] = fy * (modulus + upper) / 1e3 / (level * clear)
    pull, area = v["flange_tension"], v["flange_width"] * v["flange_thickness"]
    if joint != "bolted" and pull is not None:
        need = 0.5 * ry * fy * area / 1e3 / level
        out["flange_strength"] = max(need, 2.0 * pull) if joint == "pjp_welded" else max(need, pull)
        if joint == "cjp_welded" and pull * 1e3 / area > 0.30 * fy / level:
            ctx.warn(
                "taper_needed",
                "The tension in the flange is above 0.30 F_y. Flanges of unequal width or thickness need a tapered transition.",
            )
    if frame and joint == "pjp_welded":
        out["least_throat"] = 0.85 * v["flange_thickness"]
        if fy > 415.0:
            ctx.warn(
                "pjp_not_allowed",
                "In this frame partial-penetration flange welds are only allowed up to a yield stress of 415 MPa.",
            )
    if joint == "cjp_welded":
        least = v["column_depth"] / 1e3
    else:
        least = 1.2 if clear >= 2.4 else clear / 2.0
        if clear < 2.4:
            ctx.warn("splice_at_middle", "The clear height is below 2.4 m. The splice belongs at half of it.")
    out["least_distance"] = least
    if v["splice_distance"] is not None and v["splice_distance"] < least - 1e-9:
        ctx.warn("splice_too_close", "The splice is too close to the beam-to-column joint.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Column splice in a seismic frame: shear, flange force and location (AISC 341-22)",
        version="1.0.0",
        summary="Required shear of a column splice in both directions, flange strength of welded splices in tension, bending and web shear of bolted splices in moment frames, and the least distance from the beam joint.",
        keywords=(
            "AISC 341",
            "seismic provisions",
            "抗震 美标 AISC 341",
            "column splice seismic",
            "required strength column splice",
            "splice shear Mpc over H",
            "PJP column splice",
            "splice location 4 ft",
            "柱拼接 抗震",
            "柱拼接 剪力 美标",
            "AISC 341 D2.5",
            "柱翼缘 拼接焊缝",
        ),
        inputs=(
            Param(
                "frame",
                "moment_frame: special, intermediate or special truss moment frame. other: any other frame, also columns outside the seismic system.",
                kind="choice",
                choices=("moment_frame", "other"),
            ),
            Param(
                "splice",
                "bolted, cjp_welded: web and flanges with complete-penetration welds, or pjp_welded: partial-penetration welds.",
                kind="choice",
                choices=("bolted", "cjp_welded", "pjp_welded"),
            ),
            Param(
                "plastic_modulus",
                "Plastic modulus of the smaller column about the strong axis.",
                unit="cm^3",
                symbol="Z_x",
                **_POS,
            ),
            Param(
                "plastic_modulus_2",
                "The same for the other column at the splice. Leave out when it is the same section.",
                unit="cm^3",
                symbol="Z_x2",
                required=False,
                **_POS,
            ),
            Param(
                "plastic_modulus_minor",
                "Plastic modulus of the smaller column about the weak axis.",
                unit="cm^3",
                symbol="Z_y",
                **_POS,
            ),
            Param("yield_strength", "Specified minimum yield stress of the columns.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "ry",
                "Expected over specified minimum yield stress, from Table A3.2 of AISC 341.",
                unit="1",
                symbol="R_y",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param("flange_width", "Flange width of the smaller column.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Flange thickness of the smaller column.", unit="mm", symbol="t_f", **_POS),
            Param("column_depth", "Depth of the column.", unit="mm", symbol="d_c", **_POS),
            Param("story_height", "Height of the storey, from floor to floor.", unit="m", symbol="H", **_POS),
            Param(
                "clear_height",
                "Clear height of the column between the beam connections.",
                unit="m",
                symbol="H_c",
                **_POS,
            ),
            Param(
                "flange_tension",
                "Tension in a flange from the load combinations with the overstrength seismic load. Leave out when no part of the column is in tension.",
                unit="kN",
                symbol="T_f",
                required=False,
                **_POS,
            ),
            Param(
                "overstrength_shear",
                "Shear in the strong direction from the frame analysis with the overstrength seismic load. Leave out when it is small.",
                unit="kN",
                symbol="V_o",
                required=False,
                **_POS,
            ),
            Param(
                "splice_distance",
                "Distance of the splice from the beam-to-column joint, to check it.",
                unit="m",
                symbol="a",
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
            Output("shear_major", "Required shear along the web.", "kN", "V_x"),
            Output("shear_minor", "Required shear along the flanges.", "kN", "V_y"),
            Output(
                "flange_strength",
                "Least available strength of each welded flange splice, for columns in tension.",
                "kN",
                "R_f",
            ),
            Output("splice_moment", "Required moment of a bolted splice in a moment frame.", "kN*m", "M_s"),
            Output("web_shear", "Required shear of the bolted web splice in a moment frame.", "kN", "V_w"),
            Output(
                "least_throat", "Least total throat of partial-penetration flange welds in a moment frame.", "mm", "E_f"
            ),
            Output("least_distance", "Least distance of the splice from the beam-to-column joint.", "m", "a_min"),
        ),
        formulas=(
            "V_x = F_y·Z_x/(α_s·H) ≥ V_o, V_y = F_y·Z_y/(α_s·H)",
            "complete penetration: R_f = max(0.5·R_y·F_y·b_f·t_f/α_s, T_f)",
            "partial penetration: R_f = max(0.5·R_y·F_y·b_f·t_f/α_s, 2·T_f)",
            "moment frame, bolted: M_s = R_y·F_y·Z_x/α_s, V_w = F_y·(Z_x + Z_x2)/(α_s·H_c)",
            "moment frame, partial penetration: E_f = 0.85·t_f",
            "a_min = 1.2 m; H_c/2 for H_c < 2.4 m; d_c for complete penetration",
        ),
        assumptions=(
            "The smaller plastic moment at the splice sets the shear. Both columns have the same steel.",
            "The two ends of the column in the clear height have the sections below and above the splice.",
        ),
        limitations=(
            "The splice must also carry the forces of the frame analysis. This page gives only the least values of the seismic rules.",
            "Partial-penetration welds in moment frames have more rules, such as a thicker flange that is at least 5 % thicker.",
            "Encased composite columns have their own rules.",
            "Web plates must sit on both sides of the web in columns of the seismic system.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections D2.5a to D2.5c and E3.6g",
                note="Location, required shear, flange strength and the rules for splices in moment frames. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-6301",
            "mechanical/G-7756",
            "mechanical/G-7723",
        ),
        formula=_formula,
    )
)
