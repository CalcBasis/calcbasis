"""mechanical/G-7180 — top flange lateral truss of a tub girder, FHWA handbook volume 13, 3.1."""

from __future__ import annotations

from math import atan2, degrees, hypot

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7180"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    layout, s, w, e = v["layout"], v["panel_length"] * 1e3, v["top_width"], v["elastic_modulus"]
    bottom, depth, tw = v["bottom_width"], v["depth"], v["web_thickness"]
    if bottom > w:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bottom_width is above top_width. No result is returned.",
            hint="Webs of tub girders are vertical or lean outward toward the top.",
        )
    bf, tf, ad, strut = v["flange_width"], v["flange_thickness"], v["diagonal_area"], v["strut_area"]
    lean = (w - bottom) / 2.0
    web = hypot(depth, lean)
    at = bf * tf + web * tw / 4.0
    ld = hypot(s, w)
    sine, cosine = w / ld, s / ld
    if layout == "warren":
        denominator = ld**3 / ad + s**3 / 3.0 * 2.0 / at
    elif layout == "pratt":
        denominator = ld**3 / ad + w**3 / strut + s**3 / 12.0 * 2.0 / at
    else:
        denominator = ld**3 / (2.0 * ad) + s**3 / 12.0 * 2.0 / at
    t_eq = 2.60 * s * w / denominator
    area = (w + bottom) / 2.0 * depth
    walls = 2.0 * web / tw + bottom / v["bottom_thickness"]
    j_closed = 4.0 * area**2 / (w / t_eq + walls)
    j_open = (2.0 * bf * tf**3 + 2.0 * web * tw**3 + bottom * v["bottom_thickness"] ** 3) / 3.0
    # torsion
    torque = abs(v["torque"]) * 1e6
    neighbour = torque if v["neighbour_torque"] is None else abs(v["neighbour_torque"]) * 1e6
    share = 2.0 if layout == "x_type" else 1.0
    d_torsion = torque / (2.0 * area) * w / sine / share
    d_neighbour = neighbour / (2.0 * area) * w / sine / share
    s_torsion = {
        "warren": abs(d_torsion - d_neighbour) * sine,
        "pratt": max(d_torsion, d_neighbour) * sine,
        "x_type": 0.0,
    }[layout]
    # vertical bending of the girder
    stress = abs(v["flange_stress"])
    if layout == "x_type":
        d_bending = stress * s * cosine / (ld / ad + 2.0 * w * sine**2 / strut)
        s_bending = 2.0 * d_bending * sine
        f_bending = 0.0
    else:
        d_bending = stress * s * cosine / (ld / ad + w * sine**2 / strut + s**3 * sine**2 / (2.0 * bf**3 * tf))
        s_bending = d_bending * sine
        f_bending = 1.5 * s * s_bending / (bf**2 * tf)
        if layout == "pratt" and stress:
            ctx.warn(
                "pratt_bending_estimate",
                "For the Pratt layout the bending forces hold where two diagonals meet at one point. Elsewhere they are smaller.",
            )
    # sloping webs
    side = v["top_load"] / 2.0 * lean / depth  # N/mm
    s_slope = side * s
    f_slope = side * s**2 / 12.0 * 6.0 / (bf**2 * tf)
    angle = degrees(atan2(w, s))
    if not 35.0 <= angle <= 50.0:
        ctx.warn("diagonal_angle", "The handbook advises 35 to 50 degrees between the diagonals and the flange.")
    out = {
        "equivalent_thickness": t_eq,
        "torsion_constant": j_closed / 1e4,
        "diagonal_force": (d_torsion + d_bending) / 1e3,
        "strut_force": (s_torsion + s_bending + s_slope) / 1e3,
        "lateral_flange_stress": f_bending + f_slope,
        "twist_rate": degrees(torque / (e / 2.6 * j_closed)) * 1e3,
        "diagonal_torsion_force": d_torsion / 1e3,
        "diagonal_bending_force": d_bending / 1e3,
        "strut_torsion_force": s_torsion / 1e3,
        "strut_bending_force": s_bending / 1e3,
        "strut_slope_force": s_slope / 1e3,
        "open_torsion_constant": j_open / 1e4,
        "enclosed_area": area / 1e6,
        "diagonal_angle": angle,
    }
    if layout == "x_type":
        least = 0.03 * 25.4 * w
        out["guideline_area"] = least
        if ad < least:
            ctx.warn("small_diagonals", "The diagonals are smaller than the AASHTO guideline for curved tub girders.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Top lateral truss of a steel tub girder: stiffness and member forces",
        version="1.0.0",
        summary=(
            "Turns the lateral truss between the top flanges of a tub girder into an equivalent plate, gives the torsion "
            "constant before the deck hardens, and the diagonal and strut forces from torsion, bending and sloping webs."
        ),
        keywords=(
            "tub girder top lateral bracing",
            "equivalent plate thickness lateral truss",
            "quasi-closed box girder torsion constant",
            "Warren Pratt X-type top flange truss",
            "U-shaped steel girder construction torsion",
            "槽形钢梁 上平联 等效板厚",
            "开口钢箱梁 施工阶段 抗扭 上翼缘 平联",
            "U 形钢梁 顶部水平桁架 斜杆 内力",
        ),
        inputs=(
            Param(
                "layout",
                "Warren (diagonals alternate), Pratt (diagonals in one direction) or X (two diagonals per panel). "
                "Use Pratt for an X with diagonals in tension only.",
                kind="choice",
                choices=("warren", "pratt", "x_type"),
            ),
            Param("panel_length", "Distance between struts.", unit="m", symbol="s", **_POS),
            Param("top_width", "Width between the webs at the truss.", unit="mm", symbol="w", **_POS),
            Param("bottom_width", "Width between the webs at the bottom flange.", unit="mm", symbol="b_b", **_POS),
            Param("depth", "Vertical distance from the truss to the bottom flange.", unit="mm", symbol="h", **_POS),
            Param("web_thickness", "Thickness of each web.", unit="mm", symbol="t_w", **_POS),
            Param("bottom_thickness", "Thickness of the bottom flange.", unit="mm", symbol="t_b", **_POS),
            Param("flange_width", "Width of one top flange.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Thickness of one top flange.", unit="mm", symbol="t_f", **_POS),
            Param("diagonal_area", "Area of one diagonal.", unit="mm^2", symbol="A_d", **_POS),
            Param("strut_area", "Area of one strut.", unit="mm^2", symbol="A_s", **_POS),
            Param("torque", "Factored torque in the panel.", unit="kN*m", symbol="T"),
            Param(
                "neighbour_torque",
                "Torque in the next panel, for the strut between them. Left out: the same.",
                unit="kN*m",
                symbol="T_2",
                required=False,
            ),
            Param(
                "flange_stress",
                "Bending stress of the girder at the top flange in the panel.",
                unit="MPa",
                symbol="f_x",
                default=0.0,
                default_reason="No bending in the panel.",
            ),
            Param(
                "top_load",
                "Vertical load on the two top flanges together.",
                unit="kN/m",
                symbol="p",
                default=0.0,
                default_reason="No load on the flanges.",
                hard_min=0.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
        ),
        outputs=(
            Output("equivalent_thickness", "Thickness of the plate that replaces the truss.", "mm", "t_eq"),
            Output("torsion_constant", "Torsion constant with the truss.", "cm^4", "J"),
            Output("diagonal_force", "Largest force in a diagonal, all parts added.", "kN", "F_d"),
            Output("strut_force", "Largest force in a strut, all parts added.", "kN", "F_s"),
            Output("lateral_flange_stress", "Lateral bending stress in the top flange.", "MPa", "f_L"),
            Output("twist_rate", "Twist per metre.", "deg/m", "θ'"),
            Output("diagonal_torsion_force", "Diagonal force from torsion.", "kN", "F_dT", intermediate=True),
            Output("diagonal_bending_force", "Diagonal force from bending.", "kN", "D_b", intermediate=True),
            Output("strut_torsion_force", "Strut force from torsion.", "kN", "F_sT", intermediate=True),
            Output("strut_bending_force", "Strut force from bending.", "kN", "S_b", intermediate=True),
            Output("strut_slope_force", "Strut force from the sloping webs.", "kN", "F_p", intermediate=True),
            Output("open_torsion_constant", "Torsion constant without the truss.", "cm^4", "J_o", intermediate=True),
            Output("enclosed_area", "Enclosed area.", "m^2", "A_o", intermediate=True),
            Output("diagonal_angle", "Angle between a diagonal and the flange.", "deg", "α", intermediate=True),
            Output("guideline_area", "Diagonal area of the AASHTO guideline.", "mm^2", "A_g", intermediate=True),
        ),
        formulas=(
            "t_eq = 2.60·s·w/N, L_d = √(s² + w²), A_t = b_f·t_f + h_w·t_w/4, h_w = √(h² + ((w − b_b)/2)²)",
            "Warren: N = L_d³/A_d + (s³/3)·(2/A_t)",
            "Pratt: N = L_d³/A_d + w³/A_s + (s³/12)·(2/A_t)",
            "X: N = L_d³/(2·A_d) + (s³/12)·(2/A_t)",
            "J = 4·A_o²/(w/t_eq + 2·h_w/t_w + b_b/t_b), A_o = h·(w + b_b)/2",
            "J_o = Σ b·t³/3, θ' = T/(G·J), G = E/2.6",
            "Torsion: F_dT = q·w/sinα (X: half), q = T/(2·A_o)",
            "Strut: F_sT = |F_1 − F_2|·sinα (Warren), F_1·sinα (Pratt), 0 (X)",
            "Bending, Warren: D_b = f_x·s·cosα/[L_d/A_d + w·sin²α/A_s + s³·sin²α/(2·b_f³·t_f)]",
            "Warren: S_b = D_b·sinα, f_L = 1.5·s·S_b/(b_f²·t_f)",
            "Bending, X: D_b = f_x·s·cosα/(L_d/A_d + 2·w·sin²α/A_s), S_b = 2·D_b·sinα",
            "Sloping webs: f = (p/2)·(w − b_b)/(2·h), F_p = f·s, f_L = f·s²/(2·b_f²·t_f)",
            "X: A_g = 0.03·w (inches)",
        ),
        assumptions=(
            "The deck is still wet, so the truss alone closes the box.",
            "The parts from torsion, bending and sloping webs are added with their sizes, on the safe side.",
            "For the Warren layout, inner cross-frames stand at every second strut.",
        ),
        limitations=(
            "Add the stability brace force, wind and the forces of inner cross-frames when the struts belong to them.",
            "Buckling of the compressed diagonals is a separate check.",
            "With cross-frames at every strut the bending forces of a Warren truss are larger than given here.",
        ),
        sources=(fhwa("bracing", "2.1 and 3.1, equations 3, 4 and 9, figures 32 and 35 to 39"),),
        related=("mechanical/G-5405", "mechanical/G-3509"),
        formula=_formula,
    )
)
