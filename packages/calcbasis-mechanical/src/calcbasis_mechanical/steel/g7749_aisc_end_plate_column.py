"""mechanical/G-7749 — extended end-plate moment joint, column side, AISC 358-22 section 6.7.2."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7749"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    moment, d, tbf = v["face_moment"] * 1e6, v["beam_depth"], v["beam_flange_thickness"]
    wide, tcf, web, fy = (
        v["column_flange_width"],
        v["column_flange_thickness"],
        v["column_web_thickness"],
        v["column_yield_strength"],
    )
    gauge, pfi, pfo, row, stiff = (
        v["gauge"],
        v["inner_pitch"],
        v["outer_pitch"],
        v["row_spacing"],
        v["continuity_plate_thickness"],
    )
    if gauge >= wide:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bolt gauge is not below the width of the column flange. No result is returned.",
            hint="Check the gauge. All lengths are in mm.",
        )
    outer, inner, between = d - tbf / 2.0 + pfo, d - 1.5 * tbf - pfi, pfi + tbf + pfo
    if inner - (row or 0.0) <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bolt rows do not fit into the beam depth. No result is returned.",
            hint="Check the beam depth and the pitches. All lengths are in mm.",
        )
    s, half, k = 0.5 * sqrt(wide * gauge), wide / 2.0, 2.0 / gauge
    if row is None:
        plain = (
            half * (inner + outer) / s
            + k * (inner * (s + 0.75 * between) + outer * (s + 0.25 * between) + between**2 / 2.0)
            + gauge / 2.0
        )
    else:
        top, low = outer + row, inner - row
        plain = half * (top + low) / s + gauge / 2.0
        plain += k * (
            top * (row + between / 2.0 + s)
            + outer * (row / 2.0 + between / 4.0)
            + inner * (row / 2.0 + between / 2.0)
            + low * s
        )
    force, arm = moment / (d - tbf), d - tbf
    out = {
        "flange_force": force / 1e3,
        "flange_thickness_required": sqrt(1.11 * moment / (fy * plain)),
        "flange_strength": fy * plain * tcf**2 / arm / 1e3,
        "yield_line_parameter": plain,
    }
    safe = tcf
    if stiff is not None:
        psi, pso = pfi + (tbf - stiff) / 2.0, pfo + (tbf - stiff) / 2.0
        if min(psi, pso) <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the continuity plate covers a bolt row. No result is returned.",
                hint="Check its thickness in mm.",
            )
        psi = min(psi, s)
        if row is None:
            line = half * (inner * (1.0 / s + 1.0 / psi) + outer * (1.0 / s + 1.0 / pso)) + k * (
                inner * (s + psi) + outer * (s + pso)
            )
        else:
            line = half * (top / s + outer / pso + inner / psi + low / s) + gauge
            line += k * (
                top * (s + row / 4.0)
                + outer * (pso + 0.75 * row)
                + inner * (psi + row / 4.0)
                + low * (s + 0.75 * row)
                + row**2
            )
        out["stiffened_thickness_required"] = sqrt(1.11 * moment / (fy * line))
        out["stiffened_parameter"] = line
        safe = out["stiffened_thickness_required"]
        if safe > tcf:
            ctx.warn(
                "column_flange_too_thin",
                "The column flange is too thin even with continuity plates. Use a heavier column.",
            )
    ends, dc = v["end_distance"], v["column_depth"]
    bearing = tbf + 2.0 * v["weld_size"] + 2.0 * v["plate_thickness"]
    near = ends is not None and ends < dc
    out["web_yielding"] = (6.0 * (0.5 if near else 1.0) * v["fillet_distance"] + bearing) * fy * web / 1e3
    ratio, shape = bearing / dc, (web / tcf) ** 1.5
    root = web**2 * sqrt(2e5 * fy * tcf / web)
    if ends is None or ends >= dc / 2.0:
        crippling = 0.80 * (1.0 + 3.0 * ratio * shape) * root
    elif ratio <= 0.2:
        crippling = 0.40 * (1.0 + 3.0 * ratio * shape) * root
    else:
        crippling = 0.40 * (1.0 + (4.0 * ratio - 0.2) * shape) * root
    out["web_crippling"] = 0.75 * crippling / 1e3
    least = min(out["flange_strength"], out["web_yielding"], out["web_crippling"])
    out["continuity_force"] = max(force / 1e3 - least, 0.0)
    out["bearing_length"] = bearing
    if out["continuity_force"] > 0.0 or out["flange_thickness_required"] > tcf:
        ctx.warn(
            "continuity_plates_needed",
            "The column alone cannot take the flange force. Continuity plates are needed, or a heavier column.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Extended end-plate moment joint, column side: flange, web and continuity plates (AISC 358-22)",
        version="1.0.0",
        summary="Column flange thickness by yield lines, web yielding and web crippling at the beam flanges of a seismic end-plate joint, and the force for continuity plates.",
        keywords=(
            "AISC 358",
            "prequalified moment connection",
            "抗震节点 美标 AISC 358",
            "column flange bending end plate",
            "column flange yield line parameter Yc",
            "continuity plate force",
            "end plate column side check",
            "column web yielding end plate",
            "端板节点 柱翼缘 屈服线",
            "连续板 力 端板",
            "柱腹板 局部屈服 端板",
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
            Param("gauge", "Distance between the bolts across the column web.", unit="mm", symbol="g", **_POS),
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
                "Spacing of the inner and outer row, for joints with eight bolts at each flange. Leave out for four bolts.",
                unit="mm",
                symbol="p_b",
                required=False,
                **_POS,
            ),
            Param("plate_thickness", "Thickness of the end plate.", unit="mm", symbol="t_p", **_POS),
            Param(
                "weld_size",
                "Leg of the fillet weld at the beam flange, if there is one.",
                unit="mm",
                symbol="w",
                default=0.0,
                default_reason="No fillet weld counted.",
                hard_min=0.0,
            ),
            Param("column_depth", "Depth of the column.", unit="mm", symbol="d_c", **_POS),
            Param("column_flange_width", "Width of the column flange.", unit="mm", symbol="b_cf", **_POS),
            Param("column_flange_thickness", "Thickness of the column flange.", unit="mm", symbol="t_cf", **_POS),
            Param("column_web_thickness", "Thickness of the column web.", unit="mm", symbol="t_cw", **_POS),
            Param(
                "fillet_distance",
                "From the outer face of the column flange to the web toe of the fillet, the design value.",
                unit="mm",
                symbol="k_c",
                **_POS,
            ),
            Param(
                "column_yield_strength",
                "Specified minimum yield stress of the column.",
                unit="MPa",
                symbol="F_yc",
                **_POS,
            ),
            Param(
                "continuity_plate_thickness",
                "Thickness of the continuity plates. Leave out to check the column without them.",
                unit="mm",
                symbol="t_cp",
                required=False,
                **_POS,
            ),
            Param(
                "end_distance",
                "From the top of the column to the top of the beam flange. Leave out when the column continues.",
                unit="mm",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output(
                "flange_thickness_required",
                "Least thickness of the column flange without continuity plates.",
                "mm",
                "t_cf,req",
            ),
            Output(
                "stiffened_thickness_required",
                "Least thickness of the column flange with continuity plates.",
                "mm",
                "t_cs,req",
            ),
            Output("flange_force", "Force of a beam flange.", "kN", "F_fu"),
            Output("flange_strength", "Design strength of the column flange without continuity plates.", "kN", "R_cf"),
            Output("web_yielding", "Design strength of the column web for local yielding.", "kN", "R_wy"),
            Output("web_crippling", "Design strength of the column web for local crippling.", "kN", "R_wc"),
            Output(
                "continuity_force",
                "Force for the continuity plates. Zero when they are not needed for strength.",
                "kN",
                "F_su",
            ),
            Output(
                "yield_line_parameter",
                "Yield line parameter without continuity plates.",
                "mm",
                "Y_c",
                intermediate=True,
            ),
            Output(
                "stiffened_parameter", "Yield line parameter with continuity plates.", "mm", "Y_cs", intermediate=True
            ),
            Output("bearing_length", "Length of the flange force on the web.", "mm", "l_b", intermediate=True),
        ),
        formulas=(
            "h_o = d − t_bf/2 + p_fo, h_i = d − 1.5·t_bf − p_fi, c = p_fi + t_bf + p_fo, s = √(b_cf·g)/2",
            "four bolts: Y_c = b_cf/2·(h_i + h_o)/s + 2/g·(h_i·(s + 3·c/4) + h_o·(s + c/4) + c²/2) + g/2",
            "with plates: Y_cs = b_cf/2·(h_i·(1/s + 1/p_si) + h_o·(1/s + 1/p_so)) + 2/g·Y_a",
            "Y_a = h_i·(s + p_si) + h_o·(s + p_so)",
            "eight bolts: h_1 = h_o + p_b, h_2 = h_o, h_3 = h_i, h_4 = h_i − p_b",
            "eight bolts: Y_c = b_cf/2·(h_1 + h_4)/s + 2/g·Y_b + g/2",
            "Y_b = h_1·(p_b + c/2 + s) + h_2·(p_b/2 + c/4) + h_3·(p_b/2 + c/2) + h_4·s",
            "with plates: Y_cs = b_cf/2·(h_1/s + h_2/p_so + h_3/p_si + h_4/s) + 2/g·Y_d + g",
            "Y_d = h_1·(s + p_b/4) + h_2·(p_so + 3·p_b/4) + h_3·(p_si + p_b/4) + h_4·(s + 3·p_b/4) + p_b²",
            "p_si = p_fi + (t_bf − t_cp)/2 ≤ s, p_so = p_fo + (t_bf − t_cp)/2",
            "t_cf,req = √(1.11·M_f/(φ_d·F_yc·Y)), φ_d = 1.00",
            "R_cf = F_yc·Y_c·t_cf²/(d − t_bf), F_fu = M_f/(d − t_bf)",
            "l_b = t_bf + 2·w + 2·t_p, R_wy = (6·C_t·k_c + l_b)·F_yc·t_cw, C_t = 0.5 for x < d_c, else 1",
            "c_w = t_cw²·√(E·F_yc·t_cf/t_cw), r = (t_cw/t_cf)^1.5",
            "x ≥ d_c/2: R_wc = 0.75·0.80·(1 + 3·(l_b/d_c)·r)·c_w",
            "x < d_c/2: R_wc = 0.75·0.40·(1 + 3·(l_b/d_c)·r)·c_w; for l_b/d_c > 0.2 with 4·l_b/d_c − 0.2",
            "F_su = F_fu − min(R_cf, R_wy, R_wc) ≥ 0",
        ),
        assumptions=(
            "The continuity plates are centred on the beam flanges.",
            "The column flange and web have the same yield stress.",
            "The column goes on above the top bolt row by more than s.",
        ),
        limitations=(
            "The joint must also be inside the tested ranges of the standard for its type, for the beam, the column, the bolts and the span. They are not checked here.",
            "AISC 341 can ask for continuity plates even when this force is zero.",
            "Lateral bracing, the protected zone, the panel zone, the continuity plate welds and the column-beam moment ratio need their own checks.",
            "The web is not checked for buckling between two flanges in compression.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 358-22, Prequalified Connections for Special and Intermediate Steel Moment Frames for Seismic Applications, August 18, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section 6.7.2, equations 6.7-13 to 6.7-22, Tables 6.5 and 6.6",
                note="Design steps of the column side and the yield line parameters. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7748",
            "mechanical/G-7724",
            "mechanical/G-7723",
            "mechanical/G-7743",
        ),
        formula=_formula,
    )
)
