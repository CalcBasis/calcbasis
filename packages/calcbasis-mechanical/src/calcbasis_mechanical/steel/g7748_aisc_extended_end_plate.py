"""mechanical/G-7748 — extended end-plate moment joint, beam side, AISC 358-22 section 6.7.1."""

from __future__ import annotations

from math import pi, sqrt, tan

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7748"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    kind, moment = v["joint"], v["face_moment"] * 1e6
    d, tbf, bbf = v["beam_depth"], v["beam_flange_thickness"], v["beam_flange_width"]
    gauge, pfi, pfo, edge = v["gauge"], v["inner_pitch"], v["outer_pitch"], v["end_distance"]
    fyp, fup, plate, bolt = (
        v["plate_yield_strength"],
        v["plate_tensile_strength"],
        v["plate_thickness"],
        v["bolt_diameter"],
    )
    row = v["row_spacing"]
    if fup <= fyp:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tensile strength of the end plate is not above its yield stress. No result is returned.",
            hint="Exchange the two strengths.",
        )
    if kind == "8ES" and row is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: an 8ES joint needs the spacing of its two bolt rows. No result is returned.",
            hint="Enter row_spacing.",
        )
    if kind != "8ES" and row is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: only an 8ES joint has a row spacing. No result is returned.",
            hint="Choose joint 8ES, or leave out row_spacing.",
        )
    if v["plate_width"] < bbf:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the end plate is narrower than the beam flange. No result is returned.",
            hint="Make the plate at least as wide as the flange.",
        )
    if gauge > bbf:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bolt gauge is larger than the width of the beam flange. No result is returned.",
            hint="Move the bolts closer together.",
        )
    wide = min(v["plate_width"], bbf + 25.0)
    s = 0.5 * sqrt(wide * gauge)
    near = min(pfi, s)
    outer, inner = d - tbf / 2.0 + pfo, d - 1.5 * tbf - pfi
    lowest = inner - (row or 0.0)
    if lowest <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bolt rows do not fit into the beam depth. No result is returned.",
            hint="Check the beam depth and the pitches. All lengths are in mm.",
        )
    first, half = edge <= s, wide / 2.0
    if kind == "8ES":
        top, low = outer + row, inner - row
        arms = top + outer + inner + low
        a, b = (0.75, 0.25) if first else (0.25, 0.75)
        ends = edge if first else s
        line = half * (top / (2.0 * edge if first else s) + outer / pfo + inner / near + low / s)
        line += (
            2.0
            / gauge
            * (top * (ends + a * row) + outer * (pfo + b * row) + inner * (near + a * row) + low * (s + b * row))
            + gauge
        )
    else:
        arms = outer + inner
        line = half * inner * (1.0 / near + 1.0 / s) + 2.0 / gauge * inner * (near + s)
        if kind == "4E":
            line += half * (outer / pfo - 0.5)
        elif first:
            line += half * outer * (1.0 / pfo + 1.0 / (2.0 * edge)) + 2.0 / gauge * outer * (edge + pfo)
        else:
            line += half * outer * (1.0 / s + 1.0 / pfo) + 2.0 / gauge * outer * (s + pfo)
    need_bolt = sqrt(2.0 * moment / (pi * 0.9 * v["bolt_tensile_stress"] * arms))
    need_plate = sqrt(1.11 * moment / (fyp * line))
    force = moment / (d - tbf)
    out = {
        "bolt_diameter_required": need_bolt,
        "plate_thickness_required": need_plate,
        "bolt_use": (need_bolt / bolt) ** 2,
        "plate_use": (need_plate / plate) ** 2,
        "flange_force": force / 1e3,
        "yield_line_parameter": line,
        "lever_arm_sum": arms,
    }
    if kind == "4E":
        gross = 0.6 * fyp * wide * plate
        net = 0.9 * 0.6 * fup * plate * (wide - 2.0 * (bolt + 3.0))
        out["extension_shear_use"] = force / 2.0 / min(gross, net)
        out["hinge_distance"] = min(d / 2.0, 3.0 * bbf)
    else:
        height = pfo + edge + (row or 0.0)
        fys = v["stiffener_yield_strength"] or v["beam_yield_strength"]
        out["stiffener_thickness"] = max(
            v["beam_web_thickness"] * v["beam_yield_strength"] / fys, height / (0.56 * sqrt(2e5 / fys))
        )
        out["stiffener_length"] = height / tan(pi / 6.0)
        out["hinge_distance"] = out["stiffener_length"] + plate
    if v["shear"] is not None:
        count = 8 if kind == "8ES" else 4
        out["bolt_shear_use"] = v["shear"] * 1e3 / (0.9 * count * v["bolt_shear_stress"] * pi * bolt**2 / 4.0)
    if (
        max(out[name] for name in ("bolt_use", "plate_use", "extension_shear_use", "bolt_shear_use") if name in out)
        > 1.0 + 1e-9
    ):
        ctx.warn("strength_exceeded", "A bolt or plate check is above 1.")
    least = bolt + (13.0 if bolt <= 25.0 else 19.0)
    if min(pfi, pfo) < least:
        ctx.warn("pitch_too_small", f"The bolts are closer to the beam flange than the least pitch of {least:.0f} mm.")
    if row is not None and row < 8.0 / 3.0 * bolt:
        ctx.warn("rows_too_close", "The bolt rows are closer than 2 2/3 bolt diameters.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Extended end-plate moment joint, beam side: bolts, end plate and stiffener (AISC 358-22)",
        version="1.0.0",
        summary="Bolt diameter, end-plate thickness, shear of the plate extension and stiffener of the bolted end-plate joints 4E, 4ES and 8ES of special and intermediate moment frames.",
        keywords=(
            "AISC 358",
            "prequalified moment connection",
            "抗震节点 美标 AISC 358",
            "extended end plate moment connection",
            "4E 4ES 8ES end plate",
            "BUEEP BSEEP",
            "end plate yield line parameter Yp",
            "end plate thickness seismic",
            "外伸端板节点 抗震",
            "端板厚度 屈服线",
            "端板连接 美标 AISC 358",
        ),
        inputs=(
            Param(
                "joint",
                "4E: four bolts at each flange, no stiffener. 4ES: four bolts with a stiffener. 8ES: eight bolts with a stiffener.",
                kind="choice",
                choices=("4E", "4ES", "8ES"),
            ),
            Param(
                "face_moment",
                "Probable largest moment at the column face, from mechanical/G-7729 with the hinge distance of this joint.",
                unit="kN*m",
                symbol="M_f",
                **_POS,
            ),
            Param("beam_depth", "Depth of the beam.", unit="mm", symbol="d", **_POS),
            Param("beam_flange_width", "Width of the beam flange.", unit="mm", symbol="b_bf", **_POS),
            Param("beam_flange_thickness", "Thickness of the beam flange.", unit="mm", symbol="t_bf", **_POS),
            Param("beam_web_thickness", "Thickness of the beam web.", unit="mm", symbol="t_bw", **_POS),
            Param(
                "beam_yield_strength", "Specified minimum yield stress of the beam.", unit="MPa", symbol="F_yb", **_POS
            ),
            Param(
                "plate_width",
                "Width of the end plate. At most the flange width plus 25 mm counts.",
                unit="mm",
                symbol="b_p",
                **_POS,
            ),
            Param("plate_thickness", "Thickness of the end plate.", unit="mm", symbol="t_p", **_POS),
            Param(
                "plate_yield_strength",
                "Specified minimum yield stress of the end plate.",
                unit="MPa",
                symbol="F_yp",
                **_POS,
            ),
            Param(
                "plate_tensile_strength",
                "Specified minimum tensile strength of the end plate.",
                unit="MPa",
                symbol="F_up",
                **_POS,
            ),
            Param("gauge", "Distance between the bolts across the web.", unit="mm", symbol="g", **_POS),
            Param(
                "inner_pitch",
                "From the inside of the beam flange to the nearest bolt row.",
                unit="mm",
                symbol="p_fi",
                **_POS,
            ),
            Param(
                "outer_pitch",
                "From the outside of the beam flange to the nearest bolt row.",
                unit="mm",
                symbol="p_fo",
                **_POS,
            ),
            Param(
                "row_spacing",
                "Spacing of the inner and outer row on each side of the flange, only for 8ES.",
                unit="mm",
                symbol="p_b",
                required=False,
                **_POS,
            ),
            Param(
                "end_distance", "From the outermost bolt row to the end of the plate.", unit="mm", symbol="d_e", **_POS
            ),
            Param("bolt_diameter", "Diameter of the bolts.", unit="mm", symbol="d_b", **_POS, metric_thread=True),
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
                "stiffener_yield_strength",
                "Yield stress of the end-plate stiffener. Leave out when it is the steel of the beam.",
                unit="MPa",
                symbol="F_ys",
                required=False,
                **_POS,
            ),
            Param(
                "shear",
                "Shear at the column face. Leave out to skip the bolt shear.",
                unit="kN",
                symbol="V_u",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("bolt_diameter_required", "Least bolt diameter for the tension.", "mm", "d_b,req"),
            Output("plate_thickness_required", "Least thickness of the end plate for bending.", "mm", "t_p,req"),
            Output("bolt_use", "Bolt tension over its design strength.", "1", "U_b"),
            Output("plate_use", "Moment over the bending strength of the plate.", "1", "U_p"),
            Output("flange_force", "Force of a beam flange. It loads the column in mechanical/G-7749.", "kN", "F_fu"),
            Output(
                "extension_shear_use",
                "Shear of the unstiffened plate extension over its strength, only for 4E.",
                "1",
                "U_v",
            ),
            Output("stiffener_thickness", "Least thickness of the stiffener.", "mm", "t_s,req"),
            Output("stiffener_length", "Least length of the stiffener along the beam.", "mm", "L_st"),
            Output(
                "hinge_distance",
                "Distance of the plastic hinge from the column face. Use it for the face moment.",
                "mm",
                "S_h",
            ),
            Output("bolt_shear_use", "Shear over the strength of the bolts at one flange.", "1", "U_s"),
            Output("yield_line_parameter", "Yield line parameter of the end plate.", "mm", "Y_p", intermediate=True),
            Output("lever_arm_sum", "Sum of the lever arms of the bolt rows.", "mm", "Σh", intermediate=True),
        ),
        formulas=(
            "h_o = d − t_bf/2 + p_fo, h_i = d − 1.5·t_bf − p_fi; 8ES: also h_o + p_b, h_i − p_b",
            "d_b,req = √(2·M_f/(π·φ_n·F_nt·Σh)), φ_n = 0.90",
            "t_p,req = √(1.11·M_f/(φ_d·F_yp·Y_p)), φ_d = 1.00",
            "s = √(b_p·g)/2, p = min(p_fi, s), Y_i = h_i·(b_p/2·(1/p + 1/s) + 2/g·(p + s))",
            "4E: Y_p = Y_i + b_p/2·(h_o/p_fo − 1/2)",
            "4ES, d_e ≤ s: Y_p = Y_i + h_o·(b_p/2·(1/p_fo + 1/(2·d_e)) + 2/g·(d_e + p_fo))",
            "4ES, d_e > s: Y_p = Y_i + h_o·(b_p/2·(1/s + 1/p_fo) + 2/g·(s + p_fo))",
            "8ES: Y_p = b_p/2·(h_1/x + h_2/p_fo + h_3/p + h_4/s) + 2/g·Y_e + g",
            "Y_e = h_1·(e + α·p_b) + h_2·(p_fo + β·p_b) + h_3·(p + α·p_b) + h_4·(s + β·p_b)",
            "d_e ≤ s: x = 2·d_e, e = d_e, α = 3/4, β = 1/4; else: x = s, e = s, α = 1/4, β = 3/4",
            "F_fu = M_f/(d − t_bf)",
            "4E: F_fu/2 ≤ min(0.6·F_yp·b_p·t_p, 0.90·0.6·F_up·t_p·(b_p − 2·(d_b + 3)))",
            "h_st = p_fo + d_e (+ p_b), L_st = h_st/tan 30°",
            "t_s ≥ max(t_bw·F_yb/F_ys, h_st/(0.56·√(E/F_ys)))",
            "4E: S_h = min(d/2, 3·b_bf); stiffened: S_h = L_st + t_p",
            "U_s = V_u/(0.90·n_b·F_nv·A_b), n_b = 4 or 8",
        ),
        assumptions=(
            "The bolts at the compression flange carry all the shear.",
            "Bolt holes are standard holes, 3 mm larger than the bolt in the net area.",
            "The rows are numbered from the outside: h_1 is the outermost row. Both flanges have the same joint.",
        ),
        limitations=(
            "The joint must also be inside the tested ranges of the standard for its type, for the beam, the column, the bolts and the span. They are not checked here.",
            "Bolt bearing and tearout in the end plate and the column flange, and the beam welds need their own checks.",
            "Lateral bracing, the protected zone, the panel zone, the continuity plate welds and the column-beam moment ratio need their own checks.",
            "The yield line parameters are for plates with the rows shown in the standard. Other patterns are not covered.",
            "A concrete slab is only allowed under the conditions of section 6.2.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 358-22, Prequalified Connections for Special and Intermediate Steel Moment Frames for Seismic Applications, August 18, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections 6.6 and 6.7.1, equations 6.6-1 and 6.7-1 to 6.7-11, Tables 6.2 to 6.4; section 2.4.1",
                note="Design steps of the beam side and the yield line parameters. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7729",
            "mechanical/G-7749",
            "mechanical/G-7725",
            "mechanical/G-7723",
        ),
        formula=_formula,
    )
)
