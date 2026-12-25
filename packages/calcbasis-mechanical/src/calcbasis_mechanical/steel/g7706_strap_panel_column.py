"""mechanical/G-7706 — built-up column at the edge of a strap-braced stud wall panel, after TI 809-07."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._strap_panel import E_STEEL, strap_manual, strap_panel, strap_stress

CALC_ID = "mechanical/G-7706"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    area, cosine, sine = strap_panel(v)
    _, _, fy_max, fu_max = strap_stress(v["strap_grade"])
    fy, fu, t = v["column_yield"], v["column_ultimate"], v["column_thickness"]
    gross, inertia, depth = v["column_area"], v["inertia_in_plane"], v["column_depth"]
    height, fibre = v["panel_height"], v["extreme_fibre"]
    flat = v["stud_depth"] - 4.0 * t
    hole = v["hole_diameter"]
    if fibre >= depth or flat <= 0.0 or hole > 0.5 * flat:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the column sizes do not fit together. No result is returned.",
            hint="The extreme fibre lies inside the column depth, and the hole is at most half of the flat stud width.",
        )
    axial = v["gravity_load"] / 2.0 + area * fu_max * sine / 1e3
    # Axial strength, AISI as quoted in Appendix C, paragraph C13
    radius = sqrt(min(inertia, v["inertia_out_of_plane"]) / gross)
    elastic = pi**2 * E_STEEL / (v["effective_length_factor"] * height / radius) ** 2
    slender = fy / elastic
    stress = fy * 0.658**slender if slender <= 2.25 else 0.877 * elastic
    plate = 1.052 / 2.0 * flat / t * sqrt(stress / E_STEEL)
    width = flat - hole if plate <= 0.673 else flat * (1.0 - 0.22 / plate - 0.8 * hole / flat) / plate
    effective = gross - v["stud_count"] * t * (flat - width)
    if effective <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the ineffective widths of the studs are more than the gross area. No result is returned.",
            hint="Check stud_count against the gross area of the column.",
        )
    strength = 0.85 * effective * stress / 1e3
    # Bending together with the axial force
    sway = fy_max / E_STEEL * height / (sine * cosine)
    moment = 6.0 * E_STEEL * inertia * sway / height**2 / 1e6 + axial * sway / 1e3
    resistance = fy * inertia / (depth - fibre) / 1e6
    shear_strength = 0.60 * fy * depth * float(v["strap_faces"]) * t / 1e3
    out = {
        "axial_use": axial / strength,
        "combined_use": axial * 1e3 / (fy * gross) + moment / resistance,
        "axial_load": axial,
        "axial_strength": strength,
        "column_stress": stress,
        "effective_area": effective,
        "applied_moment": moment,
        "moment_strength": resistance,
        "panel_sway": sway,
        "shear_strength": shear_strength,
        "shear_missing": max(0.0, area * fu_max * cosine / 1e3 - shear_strength),
    }
    if v["weld_side_area"] is not None:
        if v["weld_side_centroid"] is None or v["weld_length"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the weld between the studs needs the centroid of the outer part and the weld length. No result is returned.",
                hint="Enter weld_side_centroid and weld_length, or leave weld_side_area out for a tube.",
            )
        out["column_shear"] = 2.0 * fy * inertia / (height * fibre) / 1e3
        flow = out["column_shear"] * v["weld_side_area"] * v["weld_side_centroid"] / inertia  # kN/mm
        out["weld_flow"] = flow
        out["weld_spacing"] = 1.5 * 0.55 * t * fu * v["weld_length"] / (flow * 1e3)
    if flat / t > 70.0:
        ctx.warn(
            "flat_too_slender",
            "The flat stud width is more than 70 times the thickness, outside the rule for webs with holes. The example of the manual goes up to 96 all the same.",
        )
    if 0.96 * sqrt(5.34 * E_STEEL / fy) < v["stud_flange"] / t:
        ctx.warn("shear_buckling", "The stud flange is too slender for the full shear strength of the column.")
    if max(out["axial_use"], out["combined_use"]) > 1.0:
        ctx.warn(
            "column_too_weak",
            "The column fails before the straps reach their greatest strength. Use more or thicker studs, or weaker straps.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Column of a cold-formed steel strap-braced panel: axial force, bending and stitch welds, TI 809-07",
        version="1.0.1",
        summary="Check of the stud pack or tube at the edge of a shear panel with diagonal straps, for the greatest strap force: axial strength with holes, combined bending from the sway, shear strength and the spacing of the welds between the studs.",
        keywords=(
            "strap braced panel chord stud pack",
            "built-up stud column shear panel overstrength",
            "boundary stud welded intermittent groove weld spacing",
            "TI 809-07 column design",
            "斜拉带墙板 边柱 组合立柱",
            "轻钢墙 端立柱 超强 轴力",
            "冷弯立柱 间断焊缝 间距 拼合",
        ),
        inputs=(
            Param("panel_width", "Overall width of the panel.", unit="mm", symbol="W", **_POS),
            Param("panel_height", "Overall height of the panel.", unit="mm", symbol="H", **_POS),
            Param(
                "strap_grade",
                "Strap steel, ASTM A653: yield and tensile strength 228 and 310 MPa, or 345 and 448 MPa.",
                kind="choice",
                choices=("grade_33", "grade_50"),
            ),
            Param("strap_width", "Width of one strap.", unit="mm", symbol="b_s", **_POS),
            Param("strap_thickness", "Thickness of one strap without coating.", unit="mm", symbol="t_s", **_POS),
            Param(
                "strap_faces",
                "Panel faces with a diagonal strap.",
                kind="choice",
                choices=("1", "2"),
                default="2",
                default_reason="Straps on both faces give no eccentricity.",
            ),
            Param(
                "gravity_load",
                "Greatest factored gravity load on the whole panel.",
                unit="kN",
                symbol="G",
                hard_min=0.0,
            ),
            Param("column_yield", "Yield strength of the column.", unit="MPa", symbol="F_cy", **_POS),
            Param("column_ultimate", "Tensile strength of the column.", unit="MPa", symbol="F_cu", **_POS),
            Param("column_thickness", "Thickness of the studs or of the tube wall.", unit="mm", symbol="t_c", **_POS),
            Param(
                "stud_count",
                "Number of studs in one column. Take 2 for a tube.",
                unit="1",
                symbol="n",
                whole=True,
                **_POS,
            ),
            Param("stud_depth", "Depth of a stud, out of the plane of the panel.", unit="mm", symbol="d_s", **_POS),
            Param(
                "stud_flange",
                "Flange width of a stud, or the width of the tube in the plane.",
                unit="mm",
                symbol="b_f",
                **_POS,
            ),
            Param(
                "hole_diameter",
                "Diameter of holes in the stud webs.",
                unit="mm",
                symbol="d_h",
                default=0.0,
                default_reason="No holes.",
                hard_min=0.0,
            ),
            Param("column_area", "Area of the column.", unit="mm^2", symbol="A_c", **_POS),
            Param(
                "inertia_in_plane",
                "Second moment of area for bending in the plane of the panel.",
                unit="mm^4",
                symbol="I_c",
                **_POS,
            ),
            Param(
                "inertia_out_of_plane",
                "Second moment of area for the other direction.",
                unit="mm^4",
                symbol="I_y",
                **_POS,
            ),
            Param("column_depth", "Depth of the column in the plane of the panel.", unit="mm", symbol="h_c", **_POS),
            Param(
                "extreme_fibre",
                "Greatest distance from the centroid to the edge in the plane of the panel.",
                unit="mm",
                symbol="c",
                **_POS,
            ),
            Param(
                "effective_length_factor",
                "Effective length factor.",
                unit="1",
                symbol="K",
                default=1.0,
                default_reason="Manual, column taken as pinned.",
                **_POS,
            ),
            Param(
                "weld_side_area",
                "Area of the column on the outer side of the weld that is nearest to the centroid. Entered: the weld spacing is found.",
                unit="mm^2",
                symbol="A_1",
                required=False,
                **_POS,
            ),
            Param(
                "weld_side_centroid",
                "Distance of the centroid of that area from the centroid of the column.",
                unit="mm",
                symbol="y_1",
                required=False,
                **_POS,
            ),
            Param("weld_length", "Length of one stitch weld.", unit="mm", symbol="L_w", required=False, **_POS),
        ),
        outputs=(
            Output("axial_use", "Axial load over the axial strength. At most 1.", "1", "η_N"),
            Output("combined_use", "Axial force and bending together. At most 1.", "1", "η_M"),
            Output("axial_load", "Greatest axial load of the column.", "kN", "P_u"),
            Output("axial_strength", "Axial design strength.", "kN", "P_d"),
            Output("column_stress", "Buckling stress.", "MPa", "F_n", intermediate=True),
            Output("effective_area", "Effective area.", "mm^2", "A_e", intermediate=True),
            Output("applied_moment", "Moment from the sway of the panel, second-order part included.", "kN*m", "M_a"),
            Output("moment_strength", "Moment strength of the column.", "kN*m", "M_n"),
            Output(
                "panel_sway",
                "Sway at the greatest expected yield stress of the straps.",
                "mm",
                "δ_m",
                intermediate=True,
            ),
            Output("shear_strength", "Shear strength of the column alone.", "kN", "V_c"),
            Output("shear_missing", "Shear that the anchors must carry beside the column.", "kN", "V_a"),
            Output("column_shear", "Column shear when both ends reach the yield moment.", "kN", "V_m"),
            Output("weld_flow", "Shear flow at the weld.", "kN/mm", "q", intermediate=True),
            Output("weld_spacing", "Greatest spacing of the stitch welds, centre to centre.", "mm", "s_w"),
        ),
        formulas=(
            "A_s = n_s·b_s·t_s; cos α = W/√(H² + W²); sin α = H/√(H² + W²)",
            "P_u = G/2 + A_s·F_um·sin α; V_a = A_s·F_um·cos α − V_c ≥ 0",
            "F_e = π²·E/(K·H/r)²; F_n = 0.658^(F_cy/F_e)·F_cy, or 0.877·F_e if F_cy/F_e > 2.25",
            "w = d_s − 4·t_c; λ = 0.526·(w/t_c)·√(F_n/E)",
            "λ ≤ 0.673: b = w − d_h; otherwise b = w·(1 − 0.22/λ − 0.8·d_h/w)/λ",
            "A_e = A_c − n·t_c·(w − b); P_d = 0.85·A_e·F_n; V_c = 0.6·F_cy·h_c·n_s·t_c",
            "δ_m = F_ym/E·(H² + W²)/W; M_a = 6·E·I_c·δ_m/H² + P_u·δ_m",
            "M_n = F_cy·I_c/(h_c − c); η_N = P_u/P_d; η_M = P_u/(F_cy·A_c) + M_a/M_n",
            "V_m = 2·F_cy·I_c/(H·c); q = V_m·A_1·y_1/I_c; s_w = 1.5·0.55·t_c·F_cu·L_w/q",
        ),
        assumptions=(
            "One column takes half of the gravity load and the whole vertical part of the strap force.",
            "The column is fixed at both ends for the moment, and pinned for buckling.",
            "The studs form a closed section and are welded over their full thickness.",
        ),
        limitations=(
            "The moment strength uses h_c − c as the manual has it. With an unequal section this is the near edge, not the far one.",
            "The expected strap stress is an upper limit from the manual: 2 and 1.5 times the yield strength, 1.5 and 1.25 times the tensile strength, for the two grades.",
            "Welds also go at the top and bottom end of the column.",
            "The distance between holes must be at least half of the flat width and three hole diameters.",
            "The document dates from 1998 and is marked as cancelled. It suits the check of an existing building or a comparison. For a new building use the current code, for example AISI S400 in G-7135.",
        ),
        sources=(
            strap_manual(
                "Chapter 3, paragraph 8, equations 3-5 to 3-14, pages 3-6 to 3-9; Appendix C, paragraphs C13 and C14; Tables D-8 to D-11, pages D-10 to D-12"
            ),
        ),
        related=(
            "mechanical/G-7705",
            "mechanical/G-7707",
            "mechanical/G-7708",
        ),
        formula=_formula,
    )
)
