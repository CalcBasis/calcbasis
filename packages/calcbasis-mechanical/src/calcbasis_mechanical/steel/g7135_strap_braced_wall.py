"""mechanical/G-7135 — cold-formed steel wall with diagonal strap bracing, AISI S400-20 E3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, available, basis_param, s400

CALC_ID = "mechanical/G-7135"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
FRAME = ("track_inertia", "stud_inertia", "stud_area")


def expected_factors(fy):
    """R_y and R_t of sheet and strip steel, AISI S400-20 A3.2."""
    for limit, ry, rt in ((255.0, 1.5, 1.2), (275.0, 1.4, 1.1), (340.0, 1.3, 1.1)):
        if fy < limit:
            return ry, rt
    return 1.1, 1.1


def _frame(v, shear, area):
    """Moments in the end stud (shear in N) when the stud-to-track joints are taken as fixed (commentary to E3.4.1)."""
    h, b = v["wall_height"] * 1e3, v["wall_length"] * 1e3
    ratio = v["track_inertia"] / v["stud_inertia"]
    truss = 1.0 / (h**3 / (b**2 * E_STEEL * v["stud_area"]) + (h * h + b * b) ** 1.5 / (b * b * E_STEEL * area))
    frame = 24.0 * E_STEEL * v["stud_inertia"] / h**3 * (6.0 * ratio + b / h) / (6.0 * ratio + 4.0 * b / h)
    part = shear * frame / (frame + truss)
    base = part * h / 2.0 * (3.0 * ratio * h / b + 1.0) / (6.0 * ratio * h / b + 1.0)
    above = max(0.0, base - 0.5 * part * v["holddown_height"])
    return {"frame_shear": part / 1e3, "base_moment": base / 1e6, "stud_moment": above / 1e6}


def _formula(v, ctx):
    h, w = v["wall_height"], v["wall_length"]
    diagonal = math.hypot(h, w)
    area = v["strap_width"] * v["strap_thickness"] * v["strap_faces"]
    fy = v["strap_yield"]
    ry, rt = expected_factors(fy)
    ry, rt = v["yield_ratio"] or ry, v["tensile_ratio"] or rt
    strap = area * fy / 1e3
    nominal = strap * w / diagonal
    strength = available(nominal, v["design_basis"], (0.90, 1.67, 0.90))
    if v["design_basis"] == "LSD":
        factor = ry
    else:
        factor = min(1.8, ry + max(0.2, (v["finish_strength"] or 0.0) * w / nominal))
    expected = factor * nominal
    out = {
        "available_strength": strength,
        "nominal_strength": nominal,
        "expected_strength": expected,
        "strap_connection_force": ry * strap,
        "chord_force": expected * h / w,
        "strap_strength": strap,
        "expected_factor": factor,
        "yield_ratio_used": ry,
        "tensile_ratio_used": rt,
    }
    if v["shear_force"] is not None:
        out["utilisation"] = v["shear_force"] / strength
    if (v["net_width"] is None) != (v["strap_tensile"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: net_width and strap_tensile go together. No result is returned.",
            hint="Give both for a screwed strap, or leave both out for a welded strap.",
        )
    if v["net_width"] is not None:
        if v["net_width"] > v["strap_width"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: net_width is more than strap_width. No result is returned.",
                hint="Enter the strap width less the holes across it.",
            )
        out["ductility_ratio"] = rt * v["strap_tensile"] / (ry * fy)
        out["net_section_ratio"] = out["ductility_ratio"] * v["net_width"] / v["strap_width"]
        if out["ductility_ratio"] < 1.2 or out["net_section_ratio"] <= 1.0:
            ctx.warn("strap_fracture", "The strap can break at its net section before it yields. Weld it or change it.")
    given = [v[k] is not None for k in FRAME]
    if all(given):
        out.update(_frame(v, ry * nominal * 1e3, area))
    elif any(given):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: track_inertia, stud_inertia and stud_area go together. No result is returned.",
            hint="Give all three for the moments in the end studs, or none.",
        )
    elif h / w > 1.9:
        ctx.warn(
            "frame_analysis",
            "Above h/w = 1.9 the standard asks for the moments in the end studs. Enter track_inertia, stud_inertia and "
            "stud_area.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Strap braced wall of cold-formed steel (AISI S400)",
        version="1.0.0",
        summary=(
            "Shear strength of a stud wall with diagonal flat straps, with the expected strength, the forces in end studs and "
            "strap connections, the net section rule and the stud moments of a narrow wall."
        ),
        keywords=(
            "strap braced wall cold-formed steel",
            "flat strap X-bracing light gauge shear wall",
            "AISI S400 E3 strap bracing expected strength",
            "hold-down force strap braced wall",
            "chord stud moment narrow strap braced wall",
            "冷弯薄壁型钢 扁钢带 交叉支撑 墙体",
            "轻钢龙骨 钢带支撑 抗剪承载力",
            "AISI S400 拉条支撑 抗拔件",
        ),
        inputs=(
            basis_param(),
            Param("wall_height", "Height of the braced panel.", unit="m", symbol="h", **_POS),
            Param("wall_length", "Length of the braced panel.", unit="m", symbol="w", **_POS),
            Param("strap_width", "Width of one strap.", unit="mm", symbol="b_s", **_POS),
            Param("strap_thickness", "Design thickness of the strap.", unit="mm", symbol="t_s", **_POS),
            Param(
                "strap_faces",
                "Faces of the wall with a strap in tension: 1 or 2.",
                unit="1",
                symbol="n_f",
                whole=True,
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param("strap_yield", "Yield stress of the strap.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "strap_tensile",
                "Tensile strength of the strap, for the net section rule.",
                unit="MPa",
                symbol="F_u",
                required=False,
                **_POS,
            ),
            Param(
                "net_width",
                "Strap width less the screw holes across it.",
                unit="mm",
                symbol="b_n",
                required=False,
                **_POS,
            ),
            Param(
                "yield_ratio",
                "Expected over specified yield stress. Left out: from F_y for sheet and strip steel.",
                unit="1",
                symbol="R_y",
                required=False,
                hard_min=1.0,
            ),
            Param(
                "tensile_ratio",
                "Expected over specified tensile strength. Left out: from F_y for sheet and strip steel.",
                unit="1",
                symbol="R_t",
                required=False,
                hard_min=1.0,
            ),
            Param(
                "finish_strength",
                "Mean shear strength of the wall finish, for the expected strength (USA and Mexico).",
                unit="kN/m",
                symbol="v_fin",
                required=False,
                hard_min=0.0,
            ),
            Param("shear_force", "Shear force on the wall.", unit="kN", symbol="V", required=False, hard_min=0.0),
            Param(
                "track_inertia",
                "Second moment of area of the track, for bending in the wall plane.",
                unit="mm^4",
                symbol="I_b",
                required=False,
                **_POS,
            ),
            Param(
                "stud_inertia",
                "Second moment of area of the end stud, for bending in the wall plane.",
                unit="mm^4",
                symbol="I_c",
                required=False,
                **_POS,
            ),
            Param("stud_area", "Area of the end stud.", unit="mm^2", symbol="A_c", required=False, **_POS),
            Param(
                "holddown_height",
                "Height of the top of the hold-down above the base.",
                unit="mm",
                symbol="h_0",
                default=0.0,
                default_reason="Without a stiffening hold-down the moment at the base counts.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_strength", "Available shear strength of the wall.", "kN", "V_a"),
            Output("utilisation", "Shear force over available strength.", "1", "U"),
            Output("nominal_strength", "Nominal shear strength of the wall.", "kN", "V_n"),
            Output("expected_strength", "Expected shear strength of the wall.", "kN", "V_E"),
            Output("strap_connection_force", "Force for the strap connections (all faces).", "kN", "T_E"),
            Output("chord_force", "Force in the end stud and hold-down at the expected strength.", "kN", "C_E"),
            Output("stud_moment", "Moment in the end stud above the hold-down.", "kN*m", "M_h"),
            Output("ductility_ratio", "Expected tensile over expected yield stress, at least 1.2.", "1", "r_1"),
            Output("net_section_ratio", "Expected net section over gross yield strength, above 1.", "1", "r_2"),
            Output("strap_strength", "Yield strength of the straps in tension.", "kN", "T_n", intermediate=True),
            Output("expected_factor", "Expected strength factor.", "1", "Ω_E", intermediate=True),
            Output("yield_ratio_used", "R_y used.", "1", "R_y", intermediate=True),
            Output("tensile_ratio_used", "R_t used.", "1", "R_t", intermediate=True),
            Output("frame_shear", "Shear carried by frame action.", "kN", "V_F", intermediate=True),
            Output("base_moment", "Moment at the base of the end stud.", "kN*m", "M_b", intermediate=True),
        ),
        formulas=(
            "V_n = T_n·w/√(h² + w²), T_n = A_g·F_y, A_g = n_f·b_s·t_s",
            "V_a = 0.90·V_n (LRFD, LSD) or V_n/1.67 (ASD)",
            "Ω_E = R_y + v_fin·w/V_n ≤ 1.8, v_fin ≥ 0.2·V_n/w; Canada: Ω_E = R_y",
            "V_E = Ω_E·V_n, T_E = R_y·T_n, C_E = V_E·h/w",
            "r_1 = R_t·F_u/(R_y·F_y) ≥ 1.2, r_2 = R_t·A_n·F_u/(R_y·A_g·F_y) > 1",
            "k_T = 1/(h³/(w²·E·A_c) + (h² + w²)^1.5/(w²·E·A_g))",
            "k_F = 24·E·I_c/h³·(6·I_b/I_c + w/h)/(6·I_b/I_c + 4·w/h)",
            "V_F = R_y·V_n·k_F/(k_F + k_T)",
            "M_b = V_F·h/2·(3·i + 1)/(6·i + 1), i = I_b·h/(I_c·w)",
            "M_h = M_b − 0.5·V_F·h_0",
        ),
        assumptions=(
            "Only the straps in tension work, and the joints are pinned for the strength.",
            "R_y and R_t for sheet and strip steel: 1.5 and 1.2 below 255 MPa, 1.4 and 1.1 below 275 MPa, 1.3 and 1.1 below "
            "340 MPa, 1.1 and 1.1 from 340 MPa.",
            "The stud moments come from a frame with fixed joints beside the strap truss, E = 203 000 MPa.",
            "The chord force is the overturning moment over the wall length, without gravity load.",
        ),
        limitations=(
            "The end studs, connections, hold-downs and anchors need their own check at the expected strength.",
            "The straps need pretension or another way to keep them taut.",
            "The deflection of the wall is not given; the frame model is only for the stud moments.",
        ),
        sources=(s400("A3.2, E3.3, E3.4.1 and commentary to E3.4.1"),),
        related=(
            "mechanical/G-7133",
            "mechanical/G-7134",
            "mechanical/G-7118",
            "mechanical/G-7120",
            "mechanical/G-7128",
        ),
        formula=_formula,
    )
)
