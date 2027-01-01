"""mechanical/G-7750 — double-tee moment joint: strength, AISC 358-22 section 13.5."""

from __future__ import annotations

from math import pi, sqrt, tan

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7750"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    d, width, stem, flange = v["beam_depth"], v["tee_width"], v["stem_thickness"], v["tee_flange_thickness"]
    fyt, fut, first = v["tee_yield_strength"], v["tee_tensile_strength"], v["first_bolt_distance"]
    count, heads = v["shear_bolts"], v["tension_bolts"]
    if fut <= fyt:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tensile strength of the tees is not above their yield stress. No result is returned.",
            hint="Exchange the two strengths.",
        )
    if count % 2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the number of shear bolts is odd. No result is returned.",
            hint="The bolts sit in pairs. Enter an even number for one flange.",
        )
    if first <= flange:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the first shear bolts sit in the flange of the tee. No result is returned.",
            hint="first_bolt_distance counts from the column face.",
        )
    group = v["bolt_spacing"] * (count / 2.0 - 1.0)
    force = v["face_moment"] * 1e6 / (d + stem)
    whitmore = 2.0 * group * tan(pi / 6.0) + v["shear_bolt_gauge"]
    wide = min(width, whitmore)
    net = wide - 2.0 * (v["shear_bolt_hole"] + 2.0)
    if net <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: no net width is left in the stem. No result is returned.",
            hint="Check the hole diameter and the gauge in mm.",
        )
    diameter = v["shear_bolt_diameter"]
    single = min(
        0.9 * v["bolt_shear_stress"] * pi * diameter**2 / 4.0,
        2.4 * diameter * v["beam_flange_thickness"] * v["beam_tensile_strength"],
        2.4 * diameter * stem * fut,
    )
    slender = 0.75 * sqrt(12.0) * (first - flange) / stem
    gross = fyt * wide * stem
    if slender <= 25.0:
        buckling = gross
    else:
        elastic = pi**2 * 2e5 / slender**2
        critical = 0.658 ** (fyt / elastic) * fyt if fyt / elastic <= 2.25 else 0.877 * elastic
        buckling = 0.9 * critical * wide * stem
    out = {
        "flange_force": force / 1e3,
        "hinge_distance": first + group,
        "shear_bolt_strength": count * single / 1e3,
        "stem_yield_strength": gross / 1e3,
        "stem_net_strength": 0.9 * fut * net * stem / 1e3,
        "stem_compression_strength": buckling / 1e3,
    }
    bolt = v["tension_bolt_diameter"]
    reach = (v["tension_bolt_gauge"] - v["fillet_distance"] - stem / 2.0) / 2.0
    edge = (v["tee_flange_width"] - v["tension_bolt_gauge"]) / 2.0
    b, a = reach - bolt / 2.0, min(edge, 1.25 * reach) + bolt / 2.0
    if b <= 0.0 or edge <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tension bolts do not fit on the flange of the tee. No result is returned.",
            hint="Check tension_bolt_gauge, tee_flange_width and fillet_distance in mm.",
        )
    pitch = 2.0 * width / heads
    share = 1.0 - v["tension_bolt_hole"] / pitch
    if share <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bolt holes take the whole flange. No result is returned.",
            hint="Check tension_bolt_hole and tee_width in mm.",
        )
    pull = 0.9 * v["bolt_tensile_stress"] * pi * bolt**2 / 4.0
    bend = pitch * fyt * flange**2 / 4.0
    modes = {"plastic_mode": (1.0 + share) * bend / b, "mixed_mode": (pull * a + bend) / (a + b), "bolt_mode": pull}
    out |= {name: value / 1e3 for name, value in modes.items()}
    out["tee_flange_strength"] = heads * min(modes.values()) / 1e3
    out |= {"whitmore_width": whitmore, "stem_slenderness": slender, "lever_arm": b, "edge_arm": a}
    parts = (
        "shear_bolt_strength",
        "stem_yield_strength",
        "stem_net_strength",
        "stem_compression_strength",
        "tee_flange_strength",
    )
    out["design_strength"] = min(out[name] for name in parts)
    out["use"] = force / 1e3 / out["design_strength"]
    column = [
        v[name]
        for name in (
            "column_flange_width",
            "column_flange_thickness",
            "column_yield_strength",
            "interior_gauge",
            "continuity_plate_thickness",
        )
    ]
    if any(x is not None for x in column):
        if any(x is None for x in column):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the column flange check needs all five column inputs. No result is returned.",
                hint="Enter column_flange_width, column_flange_thickness, column_yield_strength, interior_gauge and continuity_plate_thickness, or none of them.",
            )
        bcf, tcf, fyc, inside, plate = column
        if inside >= bcf or plate >= v["tension_bolt_gauge"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the bolts do not fit on the column flange. No result is returned.",
                hint="Check interior_gauge and continuity_plate_thickness in mm.",
            )
        s = sqrt(bcf * inside) / 2.0
        ps = min((v["tension_bolt_gauge"] - plate) / 2.0, s)
        cross = inside / 2.0 * bcf / 2.0
        line = 4.0 / inside * (s + ps + cross / s + cross / ps)
        out["column_flange_required"] = sqrt(1.11 * force / (fyc * line))
        out["column_parameter"] = line
        if out["column_flange_required"] > tcf:
            ctx.warn("column_flange_too_thin", "The column flange is thinner than this check asks for.")
    if out["use"] > 1.0 + 1e-9:
        ctx.warn("strength_exceeded", "The flange force is above the design strength of the tee joint.")
    if v["tension_bolt_gauge"] / flange > 7.0:
        ctx.warn("gauge_too_large", "The gauge of the tension bolts is above 7 times the thickness of the tee flange.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Double-tee moment joint: tee stem, tension bolts and column flange (AISC 358-22)",
        version="1.0.0",
        summary="Strength of the bolted T-stubs at the beam flanges of a special or intermediate moment frame: shear bolts, stem in tension and compression, tension bolts with prying, and the column flange.",
        keywords=(
            "AISC 358",
            "prequalified moment connection",
            "抗震节点 美标 AISC 358",
            "double tee moment connection",
            "T-stub moment connection",
            "bolted T-stub seismic frame",
            "Whitmore width tee stem",
            "double-tee connection AISC 358",
            "T 形件 梁柱节点 抗震",
            "双 T 形连接 撬力",
            "T 形件 撬力 美标",
        ),
        inputs=(
            Param(
                "face_moment",
                "Probable largest moment at the column face, from mechanical/G-7729 with the hinge distance of this joint.",
                unit="kN*m",
                symbol="M_f",
                **_POS,
            ),
            Param("beam_depth", "Depth of the beam.", unit="mm", symbol="d", **_POS),
            Param("beam_flange_thickness", "Thickness of the beam flange.", unit="mm", symbol="t_bf", **_POS),
            Param(
                "beam_tensile_strength",
                "Specified minimum tensile strength of the beam.",
                unit="MPa",
                symbol="F_ub",
                **_POS,
            ),
            Param("tee_width", "Width of the tee along the column flange.", unit="mm", symbol="W_T", **_POS),
            Param("stem_thickness", "Thickness of the stem of the tee.", unit="mm", symbol="t_st", **_POS),
            Param("tee_flange_thickness", "Thickness of the flange of the tee.", unit="mm", symbol="t_ft", **_POS),
            Param(
                "tee_flange_width",
                "Width of the flange of the tee, vertical at the column.",
                unit="mm",
                symbol="b_ft",
                **_POS,
            ),
            Param(
                "fillet_distance",
                "From the middle of the stem to the toe of the fillet of the rolled shape.",
                unit="mm",
                symbol="k_1",
                **_POS,
            ),
            Param(
                "tee_yield_strength", "Specified minimum yield stress of the tees.", unit="MPa", symbol="F_yt", **_POS
            ),
            Param(
                "tee_tensile_strength",
                "Specified minimum tensile strength of the tees.",
                unit="MPa",
                symbol="F_ut",
                **_POS,
            ),
            Param(
                "shear_bolts",
                "Number of bolts between one stem and the beam flange, in two lines.",
                unit="1",
                symbol="n_vb",
                whole=True,
                hard_max=40.0,
                **_POS,
            ),
            Param(
                "shear_bolt_diameter", "Diameter of these bolts.", unit="mm", symbol="d_vb", **_POS, metric_thread=True
            ),
            Param("shear_bolt_hole", "Diameter of their holes in the stem.", unit="mm", symbol="d_vht", **_POS),
            Param("shear_bolt_gauge", "Distance of the two bolt lines.", unit="mm", symbol="g_vb", **_POS),
            Param("bolt_spacing", "Spacing along the beam.", unit="mm", symbol="s_vb", **_POS),
            Param(
                "first_bolt_distance",
                "From the column face to the first of these bolts.",
                unit="mm",
                symbol="S_1",
                **_POS,
            ),
            Param(
                "tension_bolts",
                "Number of bolts between one tee and the column flange, 4 or 8.",
                unit="1",
                symbol="n_tb",
                whole=True,
                hard_min=4.0,
                hard_max=8.0,
            ),
            Param(
                "tension_bolt_diameter",
                "Diameter of these bolts.",
                unit="mm",
                symbol="d_tb",
                **_POS,
                metric_thread=True,
            ),
            Param(
                "tension_bolt_hole", "Diameter or width of their holes in the tee.", unit="mm", symbol="d_tht", **_POS
            ),
            Param(
                "tension_bolt_gauge",
                "Vertical distance of the two bolt rows, above and below the stem.",
                unit="mm",
                symbol="g_tb",
                **_POS,
            ),
            Param(
                "bolt_tensile_stress",
                "Nominal tensile stress of the bolts, from Table J3.2 of AISC 360. For A325 bolts 620 MPa, for A490 bolts 780 MPa.",
                unit="MPa",
                symbol="F_nt",
                **_POS,
            ),
            Param(
                "bolt_shear_stress",
                "Nominal shear stress of the bolts, from Table J3.2 of AISC 360.",
                unit="MPa",
                symbol="F_nv",
                **_POS,
            ),
            Param(
                "column_flange_width",
                "Width of the column flange. Leave out the five column inputs to skip this check.",
                unit="mm",
                symbol="b_fc",
                required=False,
                **_POS,
            ),
            Param(
                "column_flange_thickness",
                "Thickness of the column flange.",
                unit="mm",
                symbol="t_fc",
                required=False,
                **_POS,
            ),
            Param(
                "column_yield_strength",
                "Specified minimum yield stress of the column.",
                unit="MPa",
                symbol="F_yc",
                required=False,
                **_POS,
            ),
            Param(
                "interior_gauge",
                "Horizontal distance of the bolts next to the column web.",
                unit="mm",
                symbol="g_ic",
                required=False,
                **_POS,
            ),
            Param(
                "continuity_plate_thickness",
                "Thickness of the continuity plates, at least that of the beam flange.",
                unit="mm",
                symbol="t_cp",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("design_strength", "Least design strength of one tee joint.", "kN", "φ·R_n"),
            Output("flange_force", "Force of one tee from the face moment.", "kN", "F_f"),
            Output("use", "Force over the least strength.", "1", "U"),
            Output(
                "hinge_distance",
                "Distance of the plastic hinge from the column face. Use it for the face moment.",
                "mm",
                "S_h",
            ),
            Output("shear_bolt_strength", "Shear bolts, with bearing in the beam flange and the stem.", "kN", "R_vb"),
            Output("stem_yield_strength", "Yielding of the stem.", "kN", "R_sy"),
            Output("stem_net_strength", "Rupture of the net stem.", "kN", "R_su"),
            Output("stem_compression_strength", "Stem in compression.", "kN", "R_sc"),
            Output("tee_flange_strength", "Tension bolts and tee flange with prying.", "kN", "R_tf"),
            Output("column_flange_required", "Least thickness of the column flange.", "mm", "t_fc,req"),
            Output(
                "plastic_mode", "Strength per tension bolt, tee flange yields fully.", "kN", "T_1", intermediate=True
            ),
            Output(
                "mixed_mode",
                "Strength per tension bolt, flange yields and bolt breaks.",
                "kN",
                "T_2",
                intermediate=True,
            ),
            Output("bolt_mode", "Strength per tension bolt, no prying.", "kN", "T_3", intermediate=True),
            Output("whitmore_width", "Width of the stem that the bolt group reaches.", "mm", "W_w", intermediate=True),
            Output("stem_slenderness", "Slenderness of the stem in compression.", "1", "λ", intermediate=True),
            Output("lever_arm", "Arm from the bolt to the stem.", "mm", "b'", intermediate=True),
            Output("edge_arm", "Arm from the bolt to the prying force.", "mm", "a'", intermediate=True),
            Output("column_parameter", "Yield line parameter of the column flange.", "1", "Y_C", intermediate=True),
        ),
        formulas=(
            "F_f = M_f/(d + t_st), L_vb = s_vb·(n_vb/2 − 1), S_h = S_1 + L_vb",
            "r_v = min(0.90·F_nv·π·d_vb²/4, 2.4·d_vb·t_bf·F_ub, 2.4·d_vb·t_st·F_ut), R_vb = n_vb·r_v",
            "W_w = 2·L_vb·tan 30° + g_vb, W = min(W_T, W_w)",
            "R_sy = F_yt·W·t_st, R_su = 0.90·F_ut·(W − 2·(d_vht + 2))·t_st",
            "λ = 2.60·(S_1 − t_ft)/t_st; λ ≤ 25: R_sc = R_sy",
            "λ > 25: R_sc = 0.90·F_cr·W·t_st, F_e = π²·E/λ²",
            "F_cr = 0.658^(F_yt/F_e)·F_yt for F_yt/F_e ≤ 2.25, else 0.877·F_e",
            "b = (g_tb − k_1 − t_st/2)/2, a = (b_ft − g_tb)/2 ≤ 1.25·b, b' = b − d_tb/2, a' = a + d_tb/2",
            "p = 2·W_T/n_tb, δ = 1 − d_tht/p, T_3 = 0.90·F_nt·π·d_tb²/4",
            "T_1 = (1 + δ)·p·F_yt·t_ft²/(4·b')",
            "T_2 = (T_3·a' + p·F_yt·t_ft²/4)/(a' + b')",
            "R_tf = n_tb·min(T_1, T_2, T_3)",
            "s = √(b_fc·g_ic)/2, p_s = (g_tb − t_cp)/2 ≤ s, b_c = g_ic/2, a_c = (b_fc − g_ic)/2",
            "Y_C = 2/b_c·(s + p_s + (a_c·b_c + b_c²)·(1/s + 1/p_s))",
            "t_fc,req = √(1.11·F_f/(φ_d·F_yc·Y_C)), φ_d = 1.00",
        ),
        assumptions=(
            "The two tees are the same and are cut from rolled shapes.",
            "Bearing counts as a ductile limit state, as the standard says, with φ_d = 1.00.",
            "Continuity plates are present, as the standard asks. Therefore the column flange adds no prying.",
            "In equation 13.5-54 the length b is the distance from the column web to the bolt, b_c. This follows from the yield lines.",
        ),
        limitations=(
            "The joint must also be inside the tested ranges of the standard for its type, for the beam, the column, the bolts and the span. They are not checked here.",
            "Tearout, block shear, the slip check of the shear bolts and the shear joint of the beam web need their own checks.",
            "The joint must also be stiff enough: check it with mechanical/G-7751.",
            "Lateral bracing, the protected zone, the panel zone, the continuity plate welds and the column-beam moment ratio need their own checks.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 358-22, Prequalified Connections for Special and Intermediate Steel Moment Frames for Seismic Applications, August 18, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section 13.5, steps 3 to 17 and 22, equations 13.5-3 to 13.5-16 and 13.5-36 to 13.5-59",
                note="Limit states of the tees, the bolts and the column flange. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="ANSI/AISC 360-22, Specification for Structural Steel Buildings (August 1, 2022, as revised in January 2025)",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section E3, equations E3-2 to E3-4",
                note="Critical stress of the stem for a slenderness above 25. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="The meaning of b in equation 13.5-54, from the virtual work of the yield lines.",
            ),
        ),
        related=(
            "mechanical/G-7751",
            "mechanical/G-7754",
            "mechanical/G-7729",
            "mechanical/G-7748",
        ),
        formula=_formula,
    )
)
