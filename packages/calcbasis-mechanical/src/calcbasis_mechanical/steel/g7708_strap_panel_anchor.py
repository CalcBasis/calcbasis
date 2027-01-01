"""mechanical/G-7708 — angle and bolt anchor of a strap-braced stud wall panel, after TI 809-07."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._strap_panel import strap_manual, strap_panel, strap_stress

CALC_ID = "mechanical/G-7708"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

PSI = 0.006894757293168361  # MPa


def _formula(v, ctx):
    area, cosine, sine = strap_panel(v)
    _, _, fy_max, fu_max = strap_stress(v["strap_grade"])
    ta, tp, tc, leg = v["angle_thickness"], v["plate_thickness"], v["column_thickness"], v["angle_leg"]
    wide, k, far = v["column_width"], v["angle_fillet"], v["bolt_distance"]
    arm = far - k - v["nut_width"] / 2.0
    if arm <= 0.0 or far >= leg:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bolt does not fit on the angle leg. No result is returned.",
            hint="The bolt lies inside the leg, and the nut stays clear of the fillet: bolt_distance > angle_fillet + nut_width/2.",
        )
    strap = area * fy_max / 1e3
    uplift = strap * sine - v["gravity_load"] / 2.0
    moment = 0.90 * v["angle_yield"] * wide / 4.0 * (ta**2 + tp**2) / 1e6
    spare = moment * 1e3 / (arm / 2.0) - uplift / 2.0
    lever = v["column_depth"] + ta + k
    ecc = strap * v["strap_eccentricity"] / lever
    bending = spare - ecc
    # Column to angle welds, one angle
    across = 0.60 * tc * wide * v["column_ultimate"] / 1e3
    share = 1.5 if v["weld_thickness"] >= 2.0 * tc else 0.75
    down = share * 0.55 * tc * v["vertical_weld"] * v["column_ultimate"] / 1e3
    count = float(v["bolt_count"])
    section = pi / 4.0 * v["bolt_diameter"] ** 2
    shear = area * fu_max * cosine / 1e3
    bolt_shear, bolt_shear_strength = shear / count, 0.75 * v["bolt_shear_stress"] * section / 1e3
    pull = max(0.0, (max(bending, 0.0) + ecc + uplift / 2.0) * (leg - ta / 2.0) / ((leg - far) * count / 2.0))
    bolt_strength = 0.75 * v["bolt_tension_stress"] * section / 1e3
    out = {
        "uplift": uplift,
        "angle_moment": moment,
        "spare_uplift": spare,
        "bending_uplift": bending,
        "weld_use": max(0.0, uplift / 2.0 + spare) / (across + down),
        "weld_strength": across + down,
        "shear_use": shear / (v["column_shear"] + 1.2 * v["angle_yield"] * wide * ta / 1e3),
        "bolt_shear_use": bolt_shear / bolt_shear_strength,
        "bolt_tension": pull,
        "bolt_tension_use": pull / bolt_strength,
    }
    if v["embedment"] is not None:
        root, deep = sqrt(v["concrete_strength"] / PSI), v["embedment"]
        cone = sqrt(2.0) * pi * deep**2
        if count == 4.0:
            if v["bolt_spacing"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: two bolts on one side need their spacing for the concrete cone. No result is returned.",
                    hint="Enter bolt_spacing, the distance between the two bolts on one side of the column.",
                )
            cone = min(cone, deep * (pi * deep + 2.0 * v["bolt_spacing"]) / sqrt(2.0))
        out["cone_area"] = cone
        out["cone_strength"] = 4.0 * 0.85 * root * PSI * cone / 1e3
        out["cone_use"] = pull / out["cone_strength"]
        out["edge_distance"] = v["bolt_diameter"] * sqrt(v["bolt_tension_stress"] / PSI / (73.0 * root))
    if bending < 0.0:
        ctx.warn(
            "eccentric_strap",
            "The angle and plate cannot carry the eccentric pull of the strap. Use a thicker plate, or move the strap closer to the anchor.",
        )
    if max(value for key, value in out.items() if key.endswith("_use")) > 1.0:
        ctx.warn(
            "anchor_too_weak",
            "Part of the anchor is weaker than the greatest strap force. Look at the use of each part.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Anchor of a cold-formed steel strap-braced panel: angles, plate, welds and bolts, TI 809-07",
        version="1.0.0",
        summary="Check of the two angles with loose plates that tie the column of a shear panel to the concrete, for the greatest strap force: bending of angle and plate, welds to the column, shear, anchor bolts and the concrete cone.",
        keywords=(
            "shear panel hold-down angle anchor",
            "strap braced wall anchor bolts uplift",
            "column to anchor weld flare bevel cold-formed",
            "concrete cone anchor bolt shear panel",
            "斜拉带墙板 抗拔 锚固 角钢",
            "轻钢剪力墙 锚栓 抗拔件",
            "墙板 柱脚 角钢 垫板 锚栓",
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
                "Smallest factored gravity load on the whole panel.",
                unit="kN",
                symbol="G",
                default=0.0,
                default_reason="No load that holds the panel down.",
                hard_min=0.0,
            ),
            Param(
                "strap_eccentricity",
                "Distance from the centre of the strap connection to the centre of the anchor weld, at right angles to the strap.",
                unit="mm",
                symbol="e",
                hard_min=0.0,
            ),
            Param("column_depth", "Depth of the column in the plane of the panel.", unit="mm", symbol="h_c", **_POS),
            Param(
                "column_width",
                "Width of the column out of the plane, also the length of the angles.",
                unit="mm",
                symbol="b_c",
                **_POS,
            ),
            Param("column_thickness", "Thickness of the column wall.", unit="mm", symbol="t_c", **_POS),
            Param("column_ultimate", "Tensile strength of the column.", unit="MPa", symbol="F_cu", **_POS),
            Param(
                "column_shear",
                "Shear strength of the column, from G-7706.",
                unit="kN",
                symbol="V_c",
                default=0.0,
                default_reason="Angles alone.",
                hard_min=0.0,
            ),
            Param("angle_leg", "Length of the angle leg on the floor.", unit="mm", symbol="l_a", **_POS),
            Param("angle_thickness", "Thickness of the angle.", unit="mm", symbol="t_a", **_POS),
            Param(
                "angle_fillet",
                "Distance from the heel of the angle to the end of its fillet.",
                unit="mm",
                symbol="k",
                **_POS,
            ),
            Param("angle_yield", "Yield strength of angle and plate.", unit="MPa", symbol="F_ay", **_POS),
            Param(
                "plate_thickness",
                "Thickness of the loose plate on the angle leg.",
                unit="mm",
                symbol="t_p",
                default=0.0,
                default_reason="No plate.",
                hard_min=0.0,
            ),
            Param(
                "weld_thickness", "Thickness of the welds between column and angle.", unit="mm", symbol="t_w", **_POS
            ),
            Param(
                "vertical_weld",
                "Length of the vertical welds at both column corners together, for one angle.",
                unit="mm",
                symbol="L_v",
                **_POS,
            ),
            Param(
                "bolt_count",
                "Anchor bolts at one column, both sides together.",
                kind="choice",
                choices=("2", "4"),
                default="4",
                default_reason="Two bolts on each side.",
            ),
            Param(
                "bolt_diameter", "Diameter of the anchor bolts.", unit="mm", symbol="d_b", **_POS, metric_thread=True
            ),
            Param("bolt_distance", "Distance of the bolts from the column face.", unit="mm", symbol="d_c", **_POS),
            Param("nut_width", "Width of the nut across the flats.", unit="mm", symbol="s_n", **_POS),
            Param("bolt_shear_stress", "Nominal shear strength of the bolts.", unit="MPa", symbol="F_v", **_POS),
            Param(
                "bolt_tension_stress",
                "Nominal tensile strength of the bolts, reduced for the shear stress where the code asks for it.",
                unit="MPa",
                symbol="F_t",
                **_POS,
            ),
            Param(
                "embedment",
                "Depth of the bolts in the concrete. Entered: the concrete cone is checked.",
                unit="mm",
                symbol="l_b",
                required=False,
                **_POS,
            ),
            Param(
                "bolt_spacing",
                "Distance between the two bolts on one side.",
                unit="mm",
                symbol="s_b",
                required=False,
                **_POS,
            ),
            Param(
                "concrete_strength",
                "Cylinder strength of the concrete.",
                unit="MPa",
                symbol="f_c",
                default=27.579,
                default_reason="4000 psi, as in the example.",
                **_POS,
            ),
        ),
        outputs=(
            Output("weld_use", "Uplift of one angle over the strength of its welds. At most 1.", "1", "η_w"),
            Output("shear_use", "Greatest shear over the strength of column and angles. At most 1.", "1", "η_V"),
            Output("bolt_shear_use", "Shear use of the bolts. At most 1.", "1", "η_v"),
            Output("bolt_tension_use", "Tension use of the bolts. At most 1.", "1", "η_t"),
            Output("cone_use", "Bolt tension over the strength of the concrete cone. At most 1.", "1", "η_c"),
            Output("uplift", "Net uplift of the column at the greatest yield stress of the straps.", "kN", "P_v"),
            Output("angle_moment", "Plastic moment of angle and plate.", "kN*m", "M_A", intermediate=True),
            Output("spare_uplift", "Uplift that one angle can take beside half of the net uplift.", "kN", "P_M"),
            Output("bending_uplift", "Part of it that is left for bending of the column. Not below zero.", "kN", "P_c"),
            Output("weld_strength", "Design strength of the welds of one angle.", "kN", "P_A"),
            Output("bolt_tension", "Tension in one bolt, prying included.", "kN", "T_b"),
            Output("cone_area", "Surface of the concrete cone for one bolt.", "mm^2", "A_n", intermediate=True),
            Output("cone_strength", "Design strength of the concrete cone for one bolt.", "kN", "N_c"),
            Output("edge_distance", "Smallest distance of the bolts from the edge of the concrete.", "mm", "m"),
        ),
        formulas=(
            "A_s = n_s·b_s·t_s; cos α = W/√(H² + W²); sin α = H/√(H² + W²)",
            "P_y = A_s·F_ym; V_u = A_s·F_um·cos α",
            "P_v = P_y·sin α − G/2; a = d_c − k − s_n/2",
            "M_A = 0.9·F_ay·b_c·(t_a² + t_p²)/4; P_M = 2·M_A/a − P_v/2",
            "P_e = P_y·e/(h_c + t_a + k); P_c = P_M − P_e",
            "P_A = 0.6·t_c·b_c·F_cu + β·0.55·t_c·L_v·F_cu; β = 1.5 if t_w ≥ 2·t_c, otherwise 0.75",
            "η_w = (P_v/2 + P_M)/P_A; η_V = V_u/(V_c + 1.2·F_ay·b_c·t_a)",
            "T_b = (max(P_c; 0) + P_e + P_v/2)·(l_a − t_a/2)/((l_a − d_c)·n/2)",
            "η_v = V_u/(n·0.75·F_v·A_b); η_t = T_b/(0.75·F_t·A_b); A_b = π·d_b²/4",
            "A_n = √2·π·l_b²; n = 4: also at most l_b·(π·l_b + 2·s_b)/√2",
            "N_c = 4·0.85·√f_c·A_n; m = d_b·√(F_t/(73·√f_c)), both in psi and inches",
            "η_c = T_b/N_c",
        ),
        assumptions=(
            "Angles stand on both sides of the column, with the same bolts.",
            "Angle and plate yield in bending between the bolt and the fillet.",
            "The concrete is not cracked, and the cone opens at 45 degrees.",
        ),
        limitations=(
            "The cone rule comes from a report of 1991. New anchors in concrete need the current rules of ACI 318, which give lower values for cracked concrete and near edges.",
            "Where the bending uplift is below zero, it counts as zero in the bolt tension. The example of the manual subtracts it.",
            "The bolt tension takes the full plastic moment of the angle as acting, so a thicker plate also loads the bolts more.",
            "The weld must not be thicker than the column wall, or 1.5 mm less from 6 mm on.",
            "The expected strap stress is an upper limit from the manual: 2 and 1.5 times the yield strength, 1.5 and 1.25 times the tensile strength, for the two grades.",
            "The document dates from 1998 and is marked as cancelled. It suits the check of an existing building or a comparison. For a new building use the current code, for example AISI S400 in G-7135.",
        ),
        sources=(
            strap_manual(
                "Chapter 3, paragraph 10, equations 3-22 to 3-37, pages 3-12 to 3-16; Appendix C, paragraphs C16 to C18; Tables D-14 to D-17, pages D-15 to D-17"
            ),
        ),
        related=(
            "mechanical/G-7705",
            "mechanical/G-7706",
            "mechanical/G-7707",
        ),
        formula=_formula,
    )
)
